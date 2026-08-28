from django.contrib.auth import logout
from django.shortcuts import redirect

def login_view(request):
    from patient_portal.views import patient_login
    return patient_login(request)

def admin_login_view(request):
    from patient_portal.views import admin_login
    return admin_login(request)

def logout_view(request):
    logout(request)
    return redirect('home')
