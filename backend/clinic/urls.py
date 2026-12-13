from django.urls import path

from .views import (
    ServiceListAPIView,
    AppointmentCreateAPIView,
    StaffAppointmentListAPIView,
    StaffAppointmentStatusAPIView,
    StaffDashboardAPIView,
)

urlpatterns = [
    path('services/', ServiceListAPIView.as_view(), name='service-list'),

    path(
        'appointments/',
        AppointmentCreateAPIView.as_view(),
        name='appointment-create'
    ),

    path(
        'staff/appointments/',
        StaffAppointmentListAPIView.as_view(),
        name='staff-appointment-list'
    ),

    path(
        'staff/appointments/<int:pk>/',
        StaffAppointmentStatusAPIView.as_view(),
        name='staff-appointment-status'
    ),

    path(
        'staff/dashboard/',
        StaffDashboardAPIView.as_view(),
        name='staff-dashboard'
    ),
]
