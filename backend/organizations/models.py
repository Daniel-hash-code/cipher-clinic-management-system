from django.conf import settings
from django.db import models
from django.db.models import Q


class Clinic(models.Model):
    """An approved healthcare facility registered on CipherCare."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        CLOSED = "CLOSED", "Closed"

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=160, unique=True)
    registration_number = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True,
    )
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    address = models.TextField()
    county = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["status"], name="org_clinic_status_idx"),
            models.Index(fields=["county"], name="org_clinic_county_idx"),
        ]

    def __str__(self):
        return self.name


class ClinicApplication(models.Model):
    """An application submitted by a healthcare facility for onboarding."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clinic_applications",
    )

    organization_name = models.CharField(max_length=200)
    registration_number = models.CharField(max_length=100, blank=True)
    contact_person = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    address = models.TextField()
    county = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    review_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_clinic_applications",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    resulting_clinic = models.OneToOneField(
        Clinic,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="source_application",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["status", "created_at"],
                name="org_app_status_created_idx",
            ),
        ]

    def __str__(self):
        return f"{self.organization_name} - {self.status}"


class ClinicMembership(models.Model):
    """A user's membership and permissions within one specific clinic."""

    class Role(models.TextChoices):
        CLINIC_ADMIN = "CLINIC_ADMIN", "Clinic Administrator"
        DOCTOR = "DOCTOR", "Doctor"
        NURSE = "NURSE", "Nurse"
        RECEPTIONIST = "RECEPTIONIST", "Receptionist"
        PHARMACIST = "PHARMACIST", "Pharmacist"
        LAB_TECH = "LAB_TECH", "Laboratory Technician"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        REMOVED = "REMOVED", "Removed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="clinic_memberships",
    )
    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.PROTECT,
        related_name="memberships",
    )

    role = models.CharField(max_length=30, choices=Role.choices)
    designation = models.CharField(max_length=120, blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    joined_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["clinic__name", "user__username"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "clinic"],
                name="uniq_user_clinic_membership",
            ),
        ]
        indexes = [
            models.Index(
                fields=["clinic", "role", "status"],
                name="org_member_access_idx",
            ),
            models.Index(
                fields=["user", "status"],
                name="org_member_user_status_idx",
            ),
        ]

    def __str__(self):
        return f"{self.user} - {self.clinic} ({self.role})"


class StaffInvitation(models.Model):
    """A secure invitation for a user to join a particular clinic."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACCEPTED = "ACCEPTED", "Accepted"
        REVOKED = "REVOKED", "Revoked"
        EXPIRED = "EXPIRED", "Expired"

    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.PROTECT,
        related_name="staff_invitations",
    )

    email = models.EmailField()
    role = models.CharField(
        max_length=30,
        choices=ClinicMembership.Role.choices,
    )
    designation = models.CharField(max_length=120, blank=True)

    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sent_clinic_invitations",
    )

    token_hash = models.CharField(max_length=64, unique=True)

    expires_at = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    accepted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="accepted_clinic_invitations",
    )
    accepted_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["clinic", "email", "status"],
                name="org_invite_lookup_idx",
            ),
            models.Index(
                fields=["expires_at", "status"],
                name="org_invite_expiry_idx",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(accepted_by__isnull=True, accepted_at__isnull=True)
                    | Q(accepted_by__isnull=False, accepted_at__isnull=False)
                ),
                name="org_invite_acceptance_consistent",
            ),
        ]

    def __str__(self):
        return f"{self.email} - {self.clinic} ({self.status})"
