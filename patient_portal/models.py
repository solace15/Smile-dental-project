from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from clinic.models import Clinic

class Doctor(models.Model):
    name = models.CharField(max_length=120)
    specialization = models.CharField(max_length=120)
    clinic = models.ForeignKey(Clinic, on_delete=models.CASCADE, related_name='doctors')
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    image_url = models.URLField(blank=True)
    status = models.CharField(max_length=20, default='active')
    def __str__(self): return self.name

class Service(models.Model):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    price = models.PositiveIntegerField(default=0)
    duration = models.CharField(max_length=50, blank=True)
    image_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name
    @property
    def formatted_price(self): return f'UGX {self.price:,.0f}'

class Review(models.Model):
    patient_name = models.CharField(max_length=120)
    rating = models.PositiveSmallIntegerField(default=5)
    comment = models.TextField()
    clinic = models.ForeignKey(Clinic, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviews')
    created_at = models.DateTimeField(auto_now_add=True)

class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    subject = models.CharField(max_length=180, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
