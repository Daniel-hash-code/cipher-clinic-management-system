from rest_framework import serializers
from .models import Clinic, ClinicApplication, ClinicMembership


class ClinicDirectorySerializer(serializers.ModelSerializer):
    """Return public details needed to choose a clinic for booking."""

    class Meta:
        model = Clinic
        fields = ["id", "name"]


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

class MyClinicMembershipSerializer(serializers.ModelSerializer):
    """Return clinic details alongside the user's membership."""

    clinic_id = serializers.IntegerField(source="clinic.id", read_only=True)
    clinic_name = serializers.CharField(source="clinic.name", read_only=True)
    clinic_slug = serializers.SlugField(source="clinic.slug", read_only=True)
    clinic_county = serializers.CharField(source="clinic.county", read_only=True)
    clinic_phone = serializers.CharField(source="clinic.phone", read_only=True)
    clinic_email = serializers.EmailField(source="clinic.email", read_only=True)

    class Meta:
        model = ClinicMembership
        fields = [
            "id",
            "clinic_id",
            "clinic_name",
            "clinic_slug",
            "clinic_county",
            "clinic_phone",
            "clinic_email",
            "role",
            "designation",
            "joined_at",
        ]
class ClinicContextSerializer(serializers.ModelSerializer):
    """Return the selected clinic and the current user's membership."""

    clinic_id = serializers.IntegerField(source="clinic.id", read_only=True)
    clinic_name = serializers.CharField(source="clinic.name", read_only=True)
    clinic_slug = serializers.SlugField(source="clinic.slug", read_only=True)
    clinic_email = serializers.EmailField(source="clinic.email", read_only=True)
    clinic_phone = serializers.CharField(source="clinic.phone", read_only=True)
    clinic_address = serializers.CharField(source="clinic.address", read_only=True)
    clinic_county = serializers.CharField(source="clinic.county", read_only=True)
    clinic_website = serializers.URLField(source="clinic.website", read_only=True)

    class Meta:
        model = ClinicMembership
        fields = [
            "clinic_id",
            "clinic_name",
            "clinic_slug",
            "clinic_email",
            "clinic_phone",
            "clinic_address",
            "clinic_county",
            "clinic_website",
            "role",
            "designation",
            "status",
            "joined_at",
        ]