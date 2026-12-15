from rest_framework.permissions import BasePermission

from .access import get_active_clinic_membership

class IsPlatformAdmin(BasePermission):
    """
    Only Django superusers can access platform-wide administration.
    """

    message = "Platform administrator privileges are required."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )


class HasActiveClinicMembership(BasePermission):
    """
    Require an active membership in the active clinic specified by URL.
    """

    message = "You do not have active membership in this clinic."

    def has_permission(self, request, view):
        membership = get_active_clinic_membership(request, view)

        if membership is None:
            return False

        return True


class HasClinicRole(BasePermission):
    """
    Require an active clinic membership with one of the roles declared
    by the view's required_clinic_roles attribute.

    Example:
        required_clinic_roles = [
            ClinicMembership.Role.CLINIC_ADMIN,
        ]
    """

    message = "Your clinic role does not permit this operation."

    def has_permission(self, request, view):
        membership = get_active_clinic_membership(request, view)

        if membership is None:
            return False

        allowed_roles = getattr(
            view,
            "required_clinic_roles",
            [],
        )

        if not allowed_roles:
            return False

        return membership.role in allowed_roles