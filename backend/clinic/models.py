from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from organizations.models import Clinic

# import uuid
class Service(models.Model):
    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.PROTECT,
        related_name='services',
        null=True,
        blank=True,
    )

    name = models.CharField(max_length=150, unique=True)
    description = models.TextField()
    duration_minutes = models.PositiveIntegerField(default=30)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('REJECTED', 'Rejected'),
        ('CANCELLED', 'Cancelled'),
    ]

    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.PROTECT,
        related_name='appointments',
        null=True,
        blank=True,
    )

    # # Private capability used by the patient for booking-related actions.
    # booking_token = models.UUIDField(
    #     default=uuid.uuid4,
    #     unique=True,
    #     editable=False,
    # )

    patient_name = models.CharField(max_length=150)
    patient_email = models.EmailField()
    patient_phone = models.CharField(max_length=20)

    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name='appointments',
    )

    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    reason = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['appointment_date', 'appointment_time']
        indexes = [
            models.Index(
                fields=['clinic', 'appointment_date'],
                name='appt_clinic_date_idx',
            ),
            models.Index(
                fields=['clinic', 'status'],
                name='appt_clinic_status_idx',
            ),
        ]

    def __str__(self):
        return f"{self.patient_name} - {self.appointment_date}"

    def clean(self):
        super().clean()

        if self.service_id and self.clinic_id != self.service.clinic_id:
            raise ValidationError({
                'clinic': 'The appointment and service must belong to the same clinic.'
            })

        if (
            self.appointment_date
            and self.appointment_date < timezone.localdate()
        ):
            raise ValidationError({
                'appointment_date': 'Appointment date cannot be in the past.'
            })

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
