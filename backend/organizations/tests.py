from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Clinic, ClinicApplication, ClinicMembership


User = get_user_model()


class ClinicOnboardingAPITests(APITestCase):

    def setUp(self):
        self.applicant = User.objects.create_user(
            username="clinic_applicant",
            email="applicant@example.com",
            password="TestPassword123!",
        )

        self.other_user = User.objects.create_user(
            username="other_applicant",
            email="other@example.com",
            password="TestPassword123!",
        )

        self.platform_admin = User.objects.create_superuser(
            username="platform_admin",
            email="platform@example.com",
            password="TestPassword123!",
        )

        self.application_payload = {
            "organization_name": "Nyeri Community Clinic",
            "registration_number": "NCC-001",
            "contact_person": "John Kamau",
            "email": "clinic@example.com",
            "phone": "+254700000001",
            "address": "Nyeri Town, Kenya",
            "county": "Nyeri",
            "website": "https://example.com",
            "description": "A community healthcare facility.",
        }

    def create_application(self, applicant=None, **overrides):
        data = {
            "organization_name": "Nyeri Community Clinic",
            "registration_number": "NCC-001",
            "contact_person": "John Kamau",
            "email": "clinic@example.com",
            "phone": "+254700000001",
            "address": "Nyeri Town, Kenya",
            "county": "Nyeri",
            "website": "https://example.com",
            "description": "A community healthcare facility.",
        }
        data.update(overrides)

        return ClinicApplication.objects.create(
            applicant=applicant or self.applicant,
            **data,
        )

    def test_authenticated_user_can_submit_application(self):
        self.client.force_authenticate(user=self.applicant)

        response = self.client.post(
            reverse("clinic-application-create"),
            self.application_payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ClinicApplication.objects.count(), 1)

        application = ClinicApplication.objects.get()

        self.assertEqual(application.applicant, self.applicant)
        self.assertEqual(
            application.status,
            ClinicApplication.Status.PENDING,
        )

    def test_anonymous_user_cannot_submit_application(self):
        response = self.client.post(
            reverse("clinic-application-create"),
            self.application_payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_applicant_only_sees_own_applications(self):
        self.create_application()
        self.create_application(
            applicant=self.other_user,
            organization_name="Other Clinic",
            registration_number="OTHER-001",
            email="otherclinic@example.com",
        )

        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(
            reverse("my-clinic-applications")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["organization_name"],
            "Nyeri Community Clinic",
        )

    def test_platform_admin_can_view_all_applications(self):
        self.create_application()
        self.create_application(
            applicant=self.other_user,
            organization_name="Other Clinic",
            registration_number="OTHER-001",
            email="otherclinic@example.com",
        )

        self.client.force_authenticate(user=self.platform_admin)

        response = self.client.get(
            reverse("platform-clinic-application-list")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_normal_user_cannot_view_platform_applications(self):
        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(
            reverse("platform-clinic-application-list")
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_approval_creates_clinic_and_clinic_admin_membership(self):
        application = self.create_application()

        self.client.force_authenticate(user=self.platform_admin)

        response = self.client.post(
            reverse(
                "platform-clinic-application-review",
                kwargs={"pk": application.pk},
            ),
            {
                "action": "APPROVE",
                "review_notes": "Application verified.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            ClinicApplication.Status.APPROVED,
        )
        self.assertIsNotNone(application.resulting_clinic)
        self.assertEqual(Clinic.objects.count(), 1)

        membership = ClinicMembership.objects.get(
            user=self.applicant,
            clinic=application.resulting_clinic,
        )

        self.assertEqual(
            membership.role,
            ClinicMembership.Role.CLINIC_ADMIN,
        )
        self.assertEqual(
            membership.status,
            ClinicMembership.Status.ACTIVE,
        )

    def test_rejection_does_not_create_clinic(self):
        application = self.create_application()

        self.client.force_authenticate(user=self.platform_admin)

        response = self.client.post(
            reverse(
                "platform-clinic-application-review",
                kwargs={"pk": application.pk},
            ),
            {
                "action": "REJECT",
                "review_notes": "Registration details need verification.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            ClinicApplication.Status.REJECTED,
        )
        self.assertIsNone(application.resulting_clinic)
        self.assertEqual(Clinic.objects.count(), 0)
        self.assertEqual(ClinicMembership.objects.count(), 0)

    def test_non_platform_admin_cannot_review_application(self):
        application = self.create_application()

        self.client.force_authenticate(user=self.applicant)

        response = self.client.post(
            reverse(
                "platform-clinic-application-review",
                kwargs={"pk": application.pk},
            ),
            {"action": "APPROVE"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Clinic.objects.count(), 0)

    def test_already_reviewed_application_cannot_be_approved_again(self):
        application = self.create_application()

        self.client.force_authenticate(user=self.platform_admin)

        url = reverse(
            "platform-clinic-application-review",
            kwargs={"pk": application.pk},
        )

        first_response = self.client.post(
            url,
            {"action": "APPROVE"},
            format="json",
        )

        second_response = self.client.post(
            url,
            {"action": "APPROVE"},
            format="json",
        )

        self.assertEqual(first_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            second_response.status_code,
            status.HTTP_409_CONFLICT,
        )
        self.assertEqual(Clinic.objects.count(), 1)
        self.assertEqual(ClinicMembership.objects.count(), 1)

    def test_applicant_cannot_submit_second_pending_application(self):
        self.create_application()

        self.client.force_authenticate(user=self.applicant)

        response = self.client.post(
            reverse("clinic-application-create"),
            {
                **self.application_payload,
                "organization_name": "Another Clinic",
                "registration_number": "NCC-002",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(ClinicApplication.objects.count(), 1)