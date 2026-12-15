from rest_framework import serializers
from .models import Clinic, ClinicApplication

class ClinicApplicationCreateSerializer(serializers.ModelSerializer):
    """Accept a clinic onboarding application from an authenticated user."""

    class Meta:
        model = ClinicApplication
        fields = [
            "id",
            "organization_name",
            "registration_number",
            "contact_person",
            "email",
            "phone",
            "address",
            "county",
            "website",
            "description",
            "status",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "created_at",
        ]

    def validate_organization_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Organization name is required."
            )

        return value

    def validate_registration_number(self, value):
        value = value.strip()

        if not value:
            return ""

        if Clinic.objects.filter(
            registration_number=value
        ).exists():
            raise serializers.ValidationError(
                "A clinic with this registration number already exists."
            )

        if ClinicApplication.objects.filter(
            registration_number=value,
            status__in=[
                ClinicApplication.Status.PENDING,
                ClinicApplication.Status.APPROVED,
            ],
        ).exists():
            raise serializers.ValidationError(
                "An application with this registration number already exists."
            )

        return value

    def validate(self, attrs):
        request = self.context["request"]

        if ClinicApplication.objects.filter(
            applicant=request.user,
            status=ClinicApplication.Status.PENDING,
        ).exists():
            raise serializers.ValidationError(
                "You already have a pending clinic application."
            )

        return attrs


class ClinicApplicationReadSerializer(serializers.ModelSerializer):
    """Return application information without exposing internal user data."""

    resulting_clinic_id = serializers.IntegerField(
        read_only=True,
    )

    class Meta:
        model = ClinicApplication
        fields = [
            "id",
            "organization_name",
            "registration_number",
            "contact_person",
            "email",
            "phone",
            "address",
            "county",
            "website",
            "description",
            "status",
            "review_notes",
            "reviewed_at",
            "resulting_clinic_id",
            "created_at",
            "updated_at",
        ]


class ClinicApplicationReviewSerializer(serializers.Serializer):
    """Validate a platform administrator's application decision."""

    action = serializers.ChoiceField(
        choices=["APPROVE", "REJECT"],
    )
    review_notes = serializers.CharField(
        required=False,
        allow_blank=True,
    )