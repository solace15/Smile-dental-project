from django.contrib import admin
from .models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'user', 'action', 'target', 'status']
    list_filter = ['status', 'timestamp']
    search_fields = ['action', 'target', 'details']
    date_hierarchy = 'timestamp'
