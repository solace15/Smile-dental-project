from django.contrib import admin
from .models import Clinic, Patient, Treatment, Appointment, Invoice, ActivityLog

@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'address', 'status', 'created_at']
    list_filter = ['status']
    exclude = ['access_password']

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'status', 'clinic', 'last_visit']
    list_filter = ['status', 'clinic']
    search_fields = ['name', 'email']

@admin.register(Treatment)
class TreatmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'duration', 'is_active']
    list_filter = ['is_active']

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'service', 'date', 'time', 'status', 'clinic']
    list_filter = ['status', 'date', 'clinic']
    date_hierarchy = 'date'

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_id', 'patient', 'amount', 'status', 'date']
    list_filter = ['status', 'date']

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['action_type', 'title', 'clinic', 'timestamp']
    list_filter = ['action_type', 'clinic']
