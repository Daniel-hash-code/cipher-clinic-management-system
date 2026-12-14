from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'public_id',
        'appointment',
        'method',
        'amount',
        'status',
        'mpesa_receipt_number',
        'created_at',
    )

    list_filter = ('method', 'status', 'created_at')

    search_fields = (
        'appointment__patient_name',
        'appointment__patient_phone',
        'mpesa_receipt_number',
        'checkout_request_id',
    )

    readonly_fields = (
        'public_id',
        'created_at',
        'updated_at',
        'callback_data',
    )