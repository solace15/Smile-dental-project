from django.contrib.auth.models import AbstractUser
from django.db import models
from clinic.models import Clinic

class User(AbstractUser):
    ROLE_CHOICES = [
        ('dentist', 'Dentist'),
        ('hygienist', 'Hygienist'),
        ('receptionist', 'Receptionist'),
        ('patient', 'Patient'),
        ('admin', 'System Administrator'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='receptionist')
    clinic = models.ForeignKey(Clinic, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff')
    phone = models.CharField(max_length=20, blank=True)
    avatar_initials = models.CharField(max_length=2, blank=True)
    license_number = models.CharField(max_length=50, blank=True)
    email_notifications = models.BooleanField(default=True)
    sms_alerts = models.BooleanField(default=True)
    appointment_reminders = models.BooleanField(default=True)
    dark_mode = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.avatar_initials and self.first_name and self.last_name:
            self.avatar_initials = (self.first_name[0] + self.last_name[0]).upper()
        elif not self.avatar_initials and self.username:
            self.avatar_initials = self.username[:2].upper()
        super().save(*args, **kwargs)

    def is_clinic_staff(self):
        return self.role in ['dentist', 'hygienist', 'receptionist']

    def is_admin_user(self):
        return self.role == 'admin'

    def get_redirect_url(self):
        if self.is_admin_user():
            return '/manage/'
        return '/'
