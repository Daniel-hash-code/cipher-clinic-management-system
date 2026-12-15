from .models import Clinic, ClinicMembership


def get_active_clinic_membership(request, view):
    """
    Resolve the authenticated user's active membership in the clinic
    identified by the URL.

    The clinic slug must come from URL kwargs, never from request data.
    """

    user = request.user

    if not user or not user.is_authenticated:
        return None

    # Support either URL convention.
    clinic_slug = (
        view.kwargs.get("clinic_slug")
        or view.kwargs.get("slug")
    )

    if not clinic_slug:
        return None

    try:
        clinic = Clinic.objects.get(
            slug=clinic_slug,
            status=Clinic.Status.ACTIVE,
        )
    except Clinic.DoesNotExist:
        return None

    try:
        membership = ClinicMembership.objects.select_related(
            "clinic",
            "user",
        ).get(
            user=user,
            clinic=clinic,
            status=ClinicMembership.Status.ACTIVE,
        )
    except ClinicMembership.DoesNotExist:
        return None

    # Make the resolved objects available to the view.
    request.clinic = clinic
    request.clinic_membership = membership

    return membership