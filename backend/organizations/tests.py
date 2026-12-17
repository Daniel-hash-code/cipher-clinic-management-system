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

    def test_anonymous_users_can_list_active_clinics_only(self):
        active_clinic = Clinic.objects.create(
            name="Nyeri Community Clinic",
            slug="nyeri-community-clinic",
            email="nyeri@example.com",
            phone="+254700000001",
            address="Nyeri, Kenya",
        )
        Clinic.objects.create(
            name="Suspended Clinic",
            slug="suspended-clinic",
            email="suspended@example.com",
            phone="+254700000002",
            address="Nakuru, Kenya",
            status=Clinic.Status.SUSPENDED,
        )

        response = self.client.get(reverse("clinic-directory"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            [{"id": active_clinic.id, "name": active_clinic.name}],
        )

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

    def create_clinic_with_membership(
        self,
        user,
        name="Nyeri Community Clinic",
        slug="nyeri-community-clinic",
        role=ClinicMembership.Role.DOCTOR,
        membership_status=ClinicMembership.Status.ACTIVE,
        clinic_status=Clinic.Status.ACTIVE,
    ):
        clinic = Clinic.objects.create(
            name=name,
            slug=slug,
            email=f"{slug}@example.com",
            phone="+254700000001",
            address="Nyeri, Kenya",
            county="Nyeri",
            status=clinic_status,
        )

        membership = ClinicMembership.objects.create(
            user=user,
            clinic=clinic,
            role=role,
            designation="Healthcare Professional",
            status=membership_status,
        )

        return clinic, membership

    def test_authenticated_user_can_list_active_clinics(self):
        clinic, membership = self.create_clinic_with_membership(
            self.applicant
        )

        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(reverse("my-clinics"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["clinic_id"], clinic.id)
        self.assertEqual(response.data[0]["clinic_slug"], clinic.slug)
        self.assertEqual(response.data[0]["role"], membership.role)

    def test_user_only_sees_their_own_active_clinics(self):
        self.create_clinic_with_membership(
            self.applicant,
            name="Applicant Clinic",
            slug="applicant-clinic",
        )

        self.create_clinic_with_membership(
            self.other_user,
            name="Other Clinic",
            slug="other-clinic",
        )

        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(reverse("my-clinics"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["clinic_slug"],
            "applicant-clinic",
        )

    def test_clinic_list_excludes_inactive_memberships(self):
        self.create_clinic_with_membership(
            self.applicant,
            membership_status=ClinicMembership.Status.SUSPENDED,
        )

        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(reverse("my-clinics"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_clinic_list_excludes_suspended_clinics(self):
        self.create_clinic_with_membership(
            self.applicant,
            clinic_status=Clinic.Status.SUSPENDED,
        )

        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(reverse("my-clinics"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_anonymous_user_cannot_list_clinics(self):
        response = self.client.get(reverse("my-clinics"))

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_member_can_access_their_clinic_context(self):
        clinic, membership = self.create_clinic_with_membership(
            self.applicant,
            role=ClinicMembership.Role.CLINIC_ADMIN,
        )

        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(
            reverse(
                "clinic-context",
                kwargs={"clinic_slug": clinic.slug},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["clinic_id"], clinic.id)
        self.assertEqual(response.data["clinic_name"], clinic.name)
        self.assertEqual(response.data["role"], membership.role)

    def test_user_cannot_access_another_users_clinic_context(self):
        clinic, _ = self.create_clinic_with_membership(self.other_user)

        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(
            reverse(
                "clinic-context",
                kwargs={"clinic_slug": clinic.slug},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_suspended_membership_cannot_access_clinic_context(self):
        clinic, _ = self.create_clinic_with_membership(
            self.applicant,
            membership_status=ClinicMembership.Status.SUSPENDED,
        )

        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(
            reverse(
                "clinic-context",
                kwargs={"clinic_slug": clinic.slug},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_suspended_clinic_cannot_be_accessed(self):
        clinic, _ = self.create_clinic_with_membership(
            self.applicant,
            clinic_status=Clinic.Status.SUSPENDED,
        )

        self.client.force_authenticate(user=self.applicant)

        response = self.client.get(
            reverse(
                "clinic-context",
                kwargs={"clinic_slug": clinic.slug},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)