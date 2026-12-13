from django.contrib import admin
from .models import Service, Appointment


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'price',
        'duration_minutes',
        'is_available',
    )

    list_filter = ('is_available',)
    search_fields = ('name',)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        'patient_name',
        'patient_phone',
        'service',
        'appointment_date',
        'appointment_time',
        'status',
    )

    list_filter = ('status', 'appointment_date', 'service')

    search_fields = (
        'patient_name',
        'patient_email',
        'patient_phone',
    )

    list_editable = ('status',)
