from django.urls import path
from .views import (
    ClinicApplicationCreateAPIView,
    MyClinicApplicationsAPIView,
    PlatformClinicApplicationListAPIView,
    PlatformClinicApplicationReviewAPIView,
    MyClinicsAPIView,
    ClinicContextAPIView,
    ClinicDirectoryAPIView,
)


urlpatterns = [
    path(
        "clinics/",
        ClinicDirectoryAPIView.as_view(),
        name="clinic-directory",
    ),
    path(
        "applications/",
        ClinicApplicationCreateAPIView.as_view(),
        name="clinic-application-create",
    ),
    path(
        "applications/mine/",
        MyClinicApplicationsAPIView.as_view(),
        name="my-clinic-applications",
    ),
    path(
        "platform/applications/",
        PlatformClinicApplicationListAPIView.as_view(),
        name="platform-clinic-application-list",
    ),
    path(
        "platform/applications/<int:pk>/review/",
        PlatformClinicApplicationReviewAPIView.as_view(),
        name="platform-clinic-application-review",
    ),
    path(
        "my-clinics/",
        MyClinicsAPIView.as_view(),
        name="my-clinics",
    ),
    path(
        "clinics/<slug:clinic_slug>/context/",
        ClinicContextAPIView.as_view(),
        name="clinic-context",
    ),
]