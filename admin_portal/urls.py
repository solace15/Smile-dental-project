from django.urls import path
from . import views

app_name = 'admin_portal'

urlpatterns = [
    path('', views.overview, name='overview'),
    path('clinics/', views.clinics, name='clinics'),
    path('users/', views.users, name='users'),
    path('analytics/', views.analytics, name='analytics'),
    path('system/', views.system, name='system'),
    path('logs/', views.logs, name='logs'),
    path('settings/', views.settings_view, name='settings'),
]
