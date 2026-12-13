from rest_framework import serializers
from django.utils import timezone

from .models import Service, Appointment


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = [
            'id',
            'name',
            'description',
            'duration_minutes',
            'price',
            'is_available',
        ]


class AppointmentSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(
        source='service.name',
        read_only=True
    )

    class Meta:
        model = Appointment
        fields = [
            'id',
            'patient_name',
            'patient_email',
            'patient_phone',
            'service',
            'service_name',
            'appointment_date',
            'appointment_time',
            'reason',
            'status',
            'created_at',
        ]

        read_only_fields = ['id', 'status', 'created_at']

    def validate_appointment_date(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError(
                "Appointment date cannot be in the past."
            )
        return value

    def validate_service(self, value):
        if not value.is_available:
            raise serializers.ValidationError(
                "This service is currently unavailable."
            )
        return value


class AppointmentStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ['status']

    def validate_status(self, value):
        if value not in ['CONFIRMED', 'REJECTED', 'CANCELLED']:
            raise serializers.ValidationError(
                "Invalid appointment status."
            )
        return value
