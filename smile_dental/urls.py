from django.urls import path, include
from django.views.generic import TemplateView
from patient_portal import views as public_views

urlpatterns = [
    # Public Smile Dental website
    path('', public_views.home, name='home'),
    path('index.html', public_views.home, name='home_html'),
    path('clinics.html', TemplateView.as_view(template_name='patient_portal/clinics.html')),
    path('services.html', TemplateView.as_view(template_name='patient_portal/services.html')),
    path('doctors.html', TemplateView.as_view(template_name='patient_portal/doctors.html')),
    path('about.html', TemplateView.as_view(template_name='patient_portal/about.html')),
    path('contact.html', TemplateView.as_view(template_name='patient_portal/contact.html')),
    path('book.html', TemplateView.as_view(template_name='patient_portal/book.html')),

    # Patient-facing private area
    path('account/sign-in/', public_views.patient_login, name='patient_sign_in'),
    path('account/create/', public_views.patient_register, name='patient_create'),
    path('account/', public_views.dashboard, name='patient_account'),

    # Separate clinic entry points
    path('clinic/', include('clinic.urls')),
    path('clinic/logout/', public_views.clinic_logout, name='clinic_logout'),
   # path('clinic/<slug:slug>/', public_views.clinic_login, name='clinic_login'),

    # Separate administration entry point
    path('manage/login/', public_views.admin_login, name='admin_sign_in'),
    path('manage/', include('admin_portal.urls')),

    path('accounts/', include('accounts.urls')),
    path('api/clinics', public_views.api_clinics, name='api_clinics'),
    path('api/doctors', public_views.api_doctors, name='api_doctors'),
    path('api/services', public_views.api_services, name='api_services'),
    path('api/reviews', public_views.api_reviews, name='api_reviews'),
    path('api/appointments', public_views.api_appointment, name='api_appointments'),
    path('api/reviews/submit', public_views.api_review, name='api_review'),
    path('api/contact', public_views.api_contact, name='api_contact'),
]
