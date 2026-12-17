from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from organizations.models import Clinic
from .models import Appointment, Service


class AppointmentBookingAPITests(APITestCase):
    def setUp(self):
        self.clinic = Clinic.objects.create(
            name="Nyeri Community Clinic",
            slug="nyeri-community-clinic",
            email="nyeri@example.com",
            phone="+254700000001",
            address="Nyeri, Kenya",
        )
        self.other_clinic = Clinic.objects.create(
            name="Nakuru Health Centre",
            slug="nakuru-health-centre",
            email="nakuru@example.com",
            phone="+254700000002",
            address="Nakuru, Kenya",
        )
        self.inactive_clinic = Clinic.objects.create(
            name="Closed Health Centre",
            slug="closed-health-centre",
            email="closed@example.com",
            phone="+254700000003",
            address="Nakuru, Kenya",
            status=Clinic.Status.SUSPENDED,
        )

        self.service = Service.objects.create(
            clinic=self.clinic,
            name="General Consultation",
            description="General medical consultation.",
            price="1000.00",
        )
        self.other_service = Service.objects.create(
            clinic=self.other_clinic,
            name="Dental Consultation",
            description="Dental consultation.",
            price="1500.00",
        )
        self.unavailable_service = Service.objects.create(
            clinic=self.clinic,
            name="Unavailable Service",
            description="Not currently bookable.",
            price="500.00",
            is_available=False,
        )
        self.unassigned_service = Service.objects.create(
            name="Unassigned Legacy Service",
            description="A legacy service without a clinic.",
            price="750.00",
        )

    def appointment_payload(self, clinic=None, service=None):
        return {
            "clinic": clinic or self.clinic.id,
            "patient_name": "Amina Patient",
            "patient_email": "amina@example.com",
            "patient_phone": "+254711000000",
            "service": service or self.service.id,
            "appointment_date": (
                timezone.localdate() + timedelta(days=1)
            ).isoformat(),
            "appointment_time": "10:00",
            "reason": "Routine check-up.",
        }

    def test_services_are_filtered_to_selected_active_clinic(self):
        response = self.client.get(
            reverse("service-list"),
            {"clinic": self.clinic.id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [service["id"] for service in response.data],
            [self.service.id],
        )
        self.assertEqual(response.data[0]["clinic"], self.clinic.id)

    def test_service_catalog_still_includes_unassigned_available_services(self):
        response = self.client.get(reverse("service-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        service_ids = [service["id"] for service in response.data]
        self.assertIn(self.unassigned_service.id, service_ids)
        self.assertNotIn(self.unavailable_service.id, service_ids)

    def test_invalid_clinic_filter_is_rejected(self):
        response = self.client.get(
            reverse("service-list"),
            {"clinic": "not-an-id"},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_appointment_is_saved_under_submitted_clinic(self):
        response = self.client.post(
            reverse("appointment-create"),
            self.appointment_payload(),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.clinic, self.clinic)
        self.assertEqual(appointment.service, self.service)
        self.assertEqual(response.data["clinic"], self.clinic.id)

    def test_appointment_submission_ignores_expired_access_token(self):
        token = AccessToken()
        token.set_exp(lifetime=timedelta(seconds=-1))
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        response = self.client.post(
            reverse("appointment-create"),
            self.appointment_payload(),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_appointment_rejects_service_from_another_clinic(self):
        response = self.client.post(
            reverse("appointment-create"),
            self.appointment_payload(service=self.other_service.id),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("service", response.data)
        self.assertEqual(Appointment.objects.count(), 0)

    def test_appointment_requires_an_active_clinic(self):
        response = self.client.post(
            reverse("appointment-create"),
            self.appointment_payload(clinic=self.inactive_clinic.id),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("clinic", response.data)
        self.assertEqual(Appointment.objects.count(), 0)

    def test_appointment_requires_a_clinic(self):
        payload = self.appointment_payload()
        del payload["clinic"]

        response = self.client.post(
            reverse("appointment-create"),
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("clinic", response.data)
        self.assertEqual(Appointment.objects.count(), 0)
