from django.contrib import admin
from .models import Doctor, Service, Review, ContactMessage

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display=['name','specialization','clinic','status']
    list_filter=['clinic','status']
    search_fields=['name','specialization']

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display=['name','price','duration','is_active']
    list_filter=['is_active']
    search_fields=['name']

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display=['patient_name','rating','clinic','created_at']
    list_filter=['rating','clinic']

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display=['name','email','subject','phone','is_read','created_at']
    list_filter=['is_read','created_at']
