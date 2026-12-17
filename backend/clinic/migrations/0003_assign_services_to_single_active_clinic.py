from django.db import migrations


def assign_services_to_single_active_clinic(apps, schema_editor):
    Clinic = apps.get_model("organizations", "Clinic")
    Service = apps.get_model("clinic", "Service")
    database = schema_editor.connection.alias

    active_clinics = Clinic.objects.using(database).filter(status="ACTIVE")
    if active_clinics.count() != 1:
        return

    clinic = active_clinics.get()
    Service.objects.using(database).filter(clinic__isnull=True).update(
        clinic_id=clinic.pk,
    )


class Migration(migrations.Migration):

    dependencies = [
        ("clinic", "0002_appointment_clinic_service_clinic_and_more"),
    ]

    operations = [
        migrations.RunPython(assign_services_to_single_active_clinic),
    ]
