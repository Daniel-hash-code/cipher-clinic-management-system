from datetime import timedelta
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from clinic.models import Appointment, Service
from organizations.models import Clinic
from .models import Payment


class MpesaPublicEndpointAuthenticationTests(APITestCase):
    def setUp(self):
        clinic = Clinic.objects.create(
            name="Nyeri Community Clinic",
            slug="nyeri-community-clinic",
            email="nyeri@example.com",
            phone="+254700000001",
            address="Nyeri, Kenya",
        )
        service = Service.objects.create(
            clinic=clinic,
            name="General Consultation",
            description="General medical consultation.",
            price="1000.00",
        )
        self.appointment = Appointment.objects.create(
            clinic=clinic,
            patient_name="Amina Patient",
            patient_email="amina@example.com",
            patient_phone="+254711000000",
            service=service,
            appointment_date=timezone.localdate() + timedelta(days=1),
            appointment_time="10:00",
        )

    def authenticate_with_expired_token(self):
        token = AccessToken()
        token.set_exp(lifetime=timedelta(seconds=-1))
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    @patch(
        "payments.views.initiate_stk_push",
        return_value={
            "MerchantRequestID": "merchant-request",
            "CheckoutRequestID": "checkout-request",
            "CustomerMessage": "Prompt sent.",
        },
    )
    def test_stk_push_ignores_expired_access_token(self, _initiate_push):
        self.authenticate_with_expired_token()

        response = self.client.post(
            reverse("mpesa-stk-push"),
            {
                "appointment_id": self.appointment.id,
                "phone_number": "0712345678",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_202_ACCEPTED)
        self.assertEqual(Payment.objects.get().status, "PENDING")

    def test_payment_status_ignores_expired_access_token(self):
        payment = Payment.objects.create(
            appointment=self.appointment,
            method="MPESA",
            amount="1000.00",
        )
        self.authenticate_with_expired_token()

        response = self.client.get(
            reverse(
                "payment-status",
                kwargs={"public_id": payment.public_id},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "PENDING")

# Create your tests here.
