import uuid
from django.db import models
from clinic.models import Appointment

class Payment(models.Model):

    METHOD_CHOICES = [
        ('MPESA', 'M-Pesa'),
        ('CARD', 'Card'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Successful'),
        ('FAILED', 'Failed'),
    ]

    public_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.PROTECT,
        related_name='payments'
    )

    method = models.CharField(
        max_length=10,
        choices=METHOD_CHOICES
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    phone_number = models.CharField(
        max_length=15,
        blank=True
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    merchant_request_id = models.CharField(
        max_length=100,
        blank=True
    )

    checkout_request_id = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    mpesa_receipt_number = models.CharField(
        max_length=50,
        blank=True
    )

    result_code = models.CharField(
        max_length=20,
        blank=True
    )

    result_description = models.TextField(blank=True)

    callback_data = models.JSONField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"{self.method} - "
            f"{self.appointment.patient_name} - "
            f"{self.status}"
        )
