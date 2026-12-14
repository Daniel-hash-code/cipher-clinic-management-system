from django.urls import path

from .views import (
    MpesaSTKPushAPIView,
    MpesaCallbackAPIView,
    PaymentStatusAPIView,
)

urlpatterns = [
    path(
        "mpesa/stk-push/",
        MpesaSTKPushAPIView.as_view(),
        name="mpesa-stk-push",
    ),
    path(
        "mpesa/callback/",
        MpesaCallbackAPIView.as_view(),
        name="mpesa-callback",
    ),
    path(
        "<uuid:public_id>/",
        PaymentStatusAPIView.as_view(),
        name="payment-status",
    ),
]
