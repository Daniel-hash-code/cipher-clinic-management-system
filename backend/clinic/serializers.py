from rest_framework import serializers
from django.utils import timezone

from organizations.models import Clinic
from .models import Service, Appointment

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password',
        ]

    def validate_email(self, value):
        value = value.strip().lower()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        return User.objects.create_user(
            password=password,
            is_staff=False,
            is_superuser=False,
            **validated_data,
        )


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = [
            'id',
            'clinic',
            'name',
            'description',
            'duration_minutes',
            'price',
            'is_available',
        ]
        read_only_fields = ['clinic']


class AppointmentSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(
        source='service.name',
        read_only=True
    )

    class Meta:
        model = Appointment
        fields = [
            'id',
            'clinic',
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

    clinic = serializers.PrimaryKeyRelatedField(
        queryset=Clinic.objects.filter(status=Clinic.Status.ACTIVE),
    )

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

    def validate(self, attrs):
        clinic = attrs.get('clinic')
        service = attrs.get('service')

        if clinic and service and service.clinic_id != clinic.id:
            raise serializers.ValidationError(
                {
                    'service': (
                        "This service does not belong to the selected clinic."
                    )
                }
            )
        return attrs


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
