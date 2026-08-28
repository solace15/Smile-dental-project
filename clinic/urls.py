from django.urls import path
from . import views

app_name = 'clinic'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('appointments/', views.appointments, name='appointments'),
    path('patients/', views.patients, name='patients'),
    path('treatments/', views.treatments, name='treatments'),
    path('billing/', views.billing, name='billing'),
    path('settings/', views.settings_view, name='settings'),
]
