import logging
from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from clinic.models import Appointment
from .models import Payment
from .services import (
    DarajaError,
    initiate_stk_push,
    normalize_phone_number,
)


logger = logging.getLogger(__name__)


def payment_response(payment):
    return {
        "payment_id": str(payment.public_id),
        "appointment_id": payment.appointment_id,
        "method": payment.method,
        "amount": str(payment.amount),
        "currency": "KES",
        "status": payment.status,
        "receipt_number": payment.mpesa_receipt_number or None,
    }


class MpesaSTKPushAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        appointment_id = request.data.get("appointment_id")
        phone_number = request.data.get("phone_number")

        if not appointment_id or not phone_number:
            return Response(
                {
                    "error": "appointment_id and phone_number are required."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        appointment = get_object_or_404(
            Appointment.objects.select_related("service"),
            pk=appointment_id,
        )

        if appointment.status in ("REJECTED", "CANCELLED"):
            return Response(
                {"error": "This appointment cannot be paid for."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            normalized_phone = normalize_phone_number(phone_number)
        except DarajaError as exc:
            return Response(
                {"error": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        amount = Decimal(appointment.service.price).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP,
        )

        if amount < 1:
            return Response(
                {"error": "The appointment has an invalid service price."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Avoid creating multiple active payment requests for one appointment.
        existing_payment = Payment.objects.filter(
            appointment=appointment,
            method="MPESA",
            status="PENDING",
            checkout_request_id__isnull=False,
        ).first()

        if existing_payment:
            return Response(
                {
                    "message": "A payment request is already pending.",
                    **payment_response(existing_payment),
                },
                status=status.HTTP_200_OK,
            )

        payment = Payment.objects.create(
            appointment=appointment,
            method="MPESA",
            amount=amount,
            phone_number=normalized_phone,
            status="PENDING",
        )

        try:
            result = initiate_stk_push(payment)

            payment.merchant_request_id = result.get(
                "MerchantRequestID", ""
            )
            payment.checkout_request_id = result.get(
                "CheckoutRequestID"
            )
            payment.result_description = result.get(
                "CustomerMessage",
                result.get("ResponseDescription", ""),
            )
            payment.save()

            return Response(
                {
                    "message": (
                        "STK Push sent. Check your phone "
                        "and enter your M-Pesa PIN."
                    ),
                    **payment_response(payment),
                },
                status=status.HTTP_202_ACCEPTED,
            )

        except DarajaError as exc:
            payment.status = "FAILED"
            payment.result_description = str(exc)
            payment.save(
                update_fields=[
                    "status",
                    "result_description",
                    "updated_at",
                ]
            )

            return Response(
                {"error": str(exc)},
                status=status.HTTP_502_BAD_GATEWAY,
            )


class MpesaCallbackAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        try:
            body = request.data.get("Body", {})
            callback = body.get("stkCallback", {})

            checkout_id = callback.get("CheckoutRequestID")
            result_code = callback.get("ResultCode")
            result_description = callback.get("ResultDesc", "")

            if not checkout_id or result_code is None:
                return Response(
                    {"ResultCode": 1, "ResultDesc": "Invalid callback"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            with transaction.atomic():
                payment = Payment.objects.select_for_update().filter(
                    checkout_request_id=checkout_id
                ).first()

                if not payment:
                    logger.warning(
                        "Callback received for unknown checkout ID."
                    )
                    return Response(
                        {
                            "ResultCode": 0,
                            "ResultDesc": "Callback received",
                        }
                    )

                # Never allow a repeated callback to downgrade a payment.
                if payment.status == "SUCCESS":
                    return Response(
                        {
                            "ResultCode": 0,
                            "ResultDesc": "Callback already processed",
                        }
                    )

                metadata = (
                    callback.get("CallbackMetadata", {}).get("Item", [])
                )

                items = {
                    item.get("Name"): item.get("Value")
                    for item in metadata
                }

                payment.callback_data = request.data
                payment.result_code = str(result_code)
                payment.result_description = result_description

                if str(result_code) == "0":
                    received_amount = items.get("Amount")
                    receipt = items.get("MpesaReceiptNumber")
                    received_phone = items.get("PhoneNumber")

                    expected_amount = int(
                        Decimal(payment.amount).quantize(
                            Decimal("1"),
                            rounding=ROUND_HALF_UP,
                        )
                    )

                    if (
                        received_amount is None
                        or int(received_amount) != expected_amount
                        or not receipt
                        or (
                            received_phone is not None
                            and str(received_phone) != payment.phone_number
                        )
                    ):
                        payment.result_description = (
                            "Callback details failed payment validation."
                        )
                        payment.save()
                        return Response(
                            {
                                "ResultCode": 0,
                                "ResultDesc": "Callback received",
                            }
                        )

                    payment.status = "SUCCESS"
                    payment.mpesa_receipt_number = str(receipt)

                else:
                    payment.status = "FAILED"

                payment.save()

            return Response(
                {
                    "ResultCode": 0,
                    "ResultDesc": "Callback processed",
                }
            )

        except Exception:
            logger.exception("M-Pesa callback processing failed.")

            return Response(
                {
                    "ResultCode": 1,
                    "ResultDesc": "Callback processing failed",
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class PaymentStatusAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, public_id):
        payment = get_object_or_404(
            Payment.objects.select_related("appointment"),
            public_id=public_id,
        )

        return Response(payment_response(payment))
