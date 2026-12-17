from django.db.models import Count
from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from organizations.models import Clinic
from .models import Service, Appointment
from .serializers import (
    ServiceSerializer,
    AppointmentSerializer,
    AppointmentStatusSerializer,
    UserRegistrationSerializer,
)


# Public: View available clinic services
class ServiceListAPIView(generics.ListAPIView):
    serializer_class = ServiceSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get_queryset(self):
        services = Service.objects.filter(is_available=True)
        clinic_id = self.request.query_params.get('clinic')

        if clinic_id is not None:
            clinic_id = serializers.IntegerField(min_value=1).run_validation(
                clinic_id
            )
            services = services.filter(
                clinic_id=clinic_id,
                clinic__status=Clinic.Status.ACTIVE,
            )

        return services


# Public: Submit an appointment request
class AppointmentCreateAPIView(generics.CreateAPIView):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []


# Staff only: View all appointments
class StaffAppointmentListAPIView(generics.ListAPIView):
    queryset = Appointment.objects.select_related('service').all()
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAdminUser]


# Staff only: Update appointment status
class StaffAppointmentStatusAPIView(generics.UpdateAPIView):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentStatusSerializer
    permission_classes = [permissions.IsAdminUser]
    http_method_names = ['patch', 'options', 'head']


# Staff only: Dashboard statistics
class StaffDashboardAPIView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        statistics = Appointment.objects.aggregate(
            total=Count('id'),
        )

        statistics['pending'] = Appointment.objects.filter(
            status='PENDING'
        ).count()

        statistics['confirmed'] = Appointment.objects.filter(
            status='CONFIRMED'
        ).count()

        statistics['rejected'] = Appointment.objects.filter(
            status='REJECTED'
        ).count()

        statistics['cancelled'] = Appointment.objects.filter(
            status='CANCELLED'
        ).count()

        return Response(statistics)


class UserRegistrationAPIView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response(
            {
                'message': 'Account created successfully. You can now sign in.',
                'username': user.username,
            },
            status=status.HTTP_201_CREATED,
        )
