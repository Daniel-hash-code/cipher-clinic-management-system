from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.text import slugify

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Clinic, ClinicApplication, ClinicMembership
from .permissions import IsPlatformAdmin, HasActiveClinicMembership
from .serializers import (
    ClinicApplicationCreateSerializer,
    ClinicApplicationReadSerializer,
    ClinicApplicationReviewSerializer,
    MyClinicMembershipSerializer,
    ClinicContextSerializer,
    ClinicDirectorySerializer,
)


class ClinicDirectoryAPIView(generics.ListAPIView):
    """List active clinics available for patient appointment booking."""

    serializer_class = ClinicDirectorySerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get_queryset(self):
        return Clinic.objects.filter(status=Clinic.Status.ACTIVE)


class ClinicApplicationCreateAPIView(generics.CreateAPIView):
    """Allow authenticated users to submit clinic applications."""

    serializer_class = ClinicApplicationCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(applicant=self.request.user)


class MyClinicApplicationsAPIView(generics.ListAPIView):
    """Return only the authenticated user's clinic applications."""

    serializer_class = ClinicApplicationReadSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ClinicApplication.objects.filter(
            applicant=self.request.user
        ).select_related("resulting_clinic")


class PlatformClinicApplicationListAPIView(generics.ListAPIView):
    """Allow platform administrators to review all applications."""

    serializer_class = ClinicApplicationReadSerializer
    permission_classes = [IsPlatformAdmin]

    queryset = ClinicApplication.objects.select_related(
        "applicant",
        "reviewed_by",
        "resulting_clinic",
    ).all()


class PlatformClinicApplicationReviewAPIView(APIView):
    """Approve or reject pending clinic applications."""

    permission_classes = [IsPlatformAdmin]

    @staticmethod
    def generate_unique_slug(organization_name):
        base_slug = slugify(organization_name)[:150] or "clinic"
        candidate = base_slug
        suffix = 2

        while Clinic.objects.filter(slug=candidate).exists():
            candidate = f"{base_slug[:145]}-{suffix}"
            suffix += 1

        return candidate

    def post(self, request, pk):
        serializer = ClinicApplicationReviewSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data["action"]
        review_notes = serializer.validated_data.get(
            "review_notes", ""
        )

        with transaction.atomic():
            application = get_object_or_404(
                ClinicApplication.objects.select_for_update(),
                pk=pk,
            )

            if application.status != ClinicApplication.Status.PENDING:
                return Response(
                    {
                        "detail": (
                            "Only pending applications can be reviewed."
                        )
                    },
                    status=status.HTTP_409_CONFLICT,
                )

            if action == "REJECT":
                application.status = ClinicApplication.Status.REJECTED
                application.review_notes = review_notes
                application.reviewed_by = request.user
                application.reviewed_at = timezone.now()

                application.save(
                    update_fields=[
                        "status",
                        "review_notes",
                        "reviewed_by",
                        "reviewed_at",
                        "updated_at",
                    ]
                )

                return Response(
                    {
                        "detail": "Clinic application rejected.",
                        "application": (
                            ClinicApplicationReadSerializer(
                                application
                            ).data
                        ),
                    },
                    status=status.HTTP_200_OK,
                )

            if application.applicant is None:
                return Response(
                    {
                        "detail": (
                            "This application has no associated applicant."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            clinic = Clinic.objects.create(
                name=application.organization_name,
                slug=self.generate_unique_slug(
                    application.organization_name
                ),
                registration_number=(
                    application.registration_number.strip() or None
                ),
                email=application.email,
                phone=application.phone,
                address=application.address,
                county=application.county,
                website=application.website,
                status=Clinic.Status.ACTIVE,
            )

            ClinicMembership.objects.create(
                user=application.applicant,
                clinic=clinic,
                role=ClinicMembership.Role.CLINIC_ADMIN,
                status=ClinicMembership.Status.ACTIVE,
            )

            application.status = ClinicApplication.Status.APPROVED
            application.review_notes = review_notes
            application.reviewed_by = request.user
            application.reviewed_at = timezone.now()
            application.resulting_clinic = clinic

            application.save(
                update_fields=[
                    "status",
                    "review_notes",
                    "reviewed_by",
                    "reviewed_at",
                    "resulting_clinic",
                    "updated_at",
                ]
            )

        return Response(
            {
                "detail": "Clinic application approved successfully.",
                "application": (
                    ClinicApplicationReadSerializer(application).data
                ),
            },
            status=status.HTTP_200_OK,
        )

class MyClinicsAPIView(generics.ListAPIView):
    """List all active clinics the authenticated user belongs to."""

    serializer_class = MyClinicMembershipSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            ClinicMembership.objects
            .filter(
                user=self.request.user,
                status=ClinicMembership.Status.ACTIVE,
                clinic__status=Clinic.Status.ACTIVE,
            )
            .select_related("clinic")
            .order_by("clinic__name")
        )


class ClinicContextAPIView(APIView):
    """Return the selected clinic and the user's active membership."""

    permission_classes = [permissions.IsAuthenticated, HasActiveClinicMembership]

    def get(self, request, clinic_slug):
        membership = request.clinic_membership

        serializer = ClinicContextSerializer(membership)

        return Response(serializer.data, status=status.HTTP_200_OK)