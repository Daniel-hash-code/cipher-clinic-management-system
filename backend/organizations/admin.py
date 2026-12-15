from django.contrib import admin

from .models import (
    Clinic,
    ClinicApplication,
    ClinicMembership,
    StaffInvitation,
)


@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "county",
        "phone",
        "status",
        "created_at",
    )
    list_filter = ("status", "county")
    search_fields = ("name", "registration_number", "email")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ClinicApplication)
class ClinicApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "organization_name",
        "contact_person",
        "county",
        "status",
        "created_at",
        "reviewed_at",
    )
    list_filter = ("status", "county", "created_at")
    search_fields = (
        "organization_name",
        "registration_number",
        "contact_person",
        "email",
    )
    readonly_fields = (
        "applicant",
        "reviewed_by",
        "reviewed_at",
        "resulting_clinic",
        "created_at",
        "updated_at",
    )


@admin.register(ClinicMembership)
class ClinicMembershipAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "clinic",
        "role",
        "designation",
        "status",
        "joined_at",
    )
    list_filter = ("role", "status", "clinic")
    search_fields = (
        "user__username",
        "user__email",
        "clinic__name",
    )


@admin.register(StaffInvitation)
class StaffInvitationAdmin(admin.ModelAdmin):
    list_display = (
        "email",
        "clinic",
        "role",
        "status",
        "expires_at",
        "created_at",
    )
    list_filter = ("status", "role", "clinic")
    search_fields = ("email", "clinic__name")
    readonly_fields = (
        "token_hash",
        "accepted_by",
        "accepted_at",
        "created_at",
        "updated_at",
    )