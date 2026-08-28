from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_active']
    list_filter = ['role', 'is_active', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Professional Info', {'fields': ('role', 'phone', 'license_number', 'avatar_initials')}),
        ('Preferences', {'fields': ('email_notifications', 'sms_alerts', 'appointment_reminders', 'dark_mode')}),
    )
