import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
from clinic.models import Clinic, Patient, Treatment, Appointment, Invoice
from accounts.models import User
from .models import AuditLog
from patient_portal.models import Review, ContactMessage

def check_admin(user):
    if not user.is_authenticated or not user.is_admin_user():
        raise PermissionDenied

@login_required(login_url='/manage/login/')
def overview(request):
    check_admin(request.user)

    clinics = Clinic.objects.all()
    total_patients = Patient.objects.filter(status='active').count()
    total_staff = User.objects.filter(is_active=True, role__in=['dentist', 'hygienist', 'receptionist']).count()

    # Monthly revenue
    today = timezone.now().date()
    month_start = today.replace(day=1)
    monthly_revenue = Invoice.objects.filter(date__gte=month_start, status='paid').aggregate(Sum('amount'))['amount__sum'] or 0

    # Network performance data (last 4 weeks)
    network_labels = ['Week 1', 'Week 2', 'Week 3', 'Week 4']
    network_data = {}
    for clinic in clinics:
        clinic_data = []
        for i in range(4):
            week_start = month_start + timedelta(weeks=i)
            week_end = week_start + timedelta(weeks=1)
            revenue = Invoice.objects.filter(clinic=clinic, date__gte=week_start, date__lt=week_end, status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
            clinic_data.append(float(revenue))
        network_data[clinic.name] = clinic_data

    # Activity feed
    activities = AuditLog.objects.all()[:5]
    recent_appointments = Appointment.objects.select_related('patient','clinic').order_by('-created_at')[:6]
    recent_reviews = Review.objects.select_related('clinic').order_by('-created_at')[:5]
    recent_messages = ContactMessage.objects.order_by('-created_at')[:5]
    pending_appointments = Appointment.objects.filter(status='pending').count()
    unread_messages = ContactMessage.objects.filter(is_read=False).count()

    context = {
        'clinics': clinics,
        'total_patients': total_patients,
        'total_staff': total_staff,
        'monthly_revenue': monthly_revenue,
        'network_labels': json.dumps(network_labels),
        'network_data': json.dumps(network_data),
        'activities': activities,
        'recent_appointments': recent_appointments,
        'recent_reviews': recent_reviews,
        'recent_messages': recent_messages,
        'pending_appointments': pending_appointments,
        'unread_messages': unread_messages,
        'user': request.user,
    }
    return render(request, 'admin_portal/overview.html', context)

@login_required(login_url='/manage/login/')
def clinics(request):
    check_admin(request.user)
    clinics_list = Clinic.objects.all()
    context = {'clinics': clinics_list, 'user': request.user}
    return render(request, 'admin_portal/clinics.html', context)

@login_required(login_url='/manage/login/')
def users(request):
    check_admin(request.user)
    users_list = User.objects.all().order_by('-date_joined')
    context = {'users': users_list, 'user': request.user}
    return render(request, 'admin_portal/users.html', context)

@login_required(login_url='/manage/login/')
def analytics(request):
    check_admin(request.user)

    # Patient growth (last 8 months)
    growth_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug']
    growth_data = [180, 220, 195, 240, 280, 310, 295, 340]

    # Revenue by clinic
    revenue_labels = []
    revenue_data = []
    for clinic in Clinic.objects.filter(status='active'):
        revenue = Invoice.objects.filter(clinic=clinic, status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
        if revenue > 0:
            revenue_labels.append(clinic.name.replace('Smile Dental ', ''))
            revenue_data.append(float(revenue))

    # Treatment volume
    treatment_labels = ['Cleaning', 'Whitening', 'Root Canal', 'Implants', 'Ortho', 'Crown']
    treatment_data = [145, 89, 34, 12, 28, 56]

    context = {
        'growth_labels': json.dumps(growth_labels),
        'growth_data': json.dumps(growth_data),
        'revenue_labels': json.dumps(revenue_labels),
        'revenue_data': json.dumps(revenue_data),
        'treatment_labels': json.dumps(treatment_labels),
        'treatment_data': json.dumps(treatment_data),
        'user': request.user,
    }
    return render(request, 'admin_portal/analytics.html', context)

@login_required(login_url='/manage/login/')
def system(request):
    check_admin(request.user)
    context = {'user': request.user}
    return render(request, 'admin_portal/system.html', context)

@login_required(login_url='/manage/login/')
def logs(request):
    check_admin(request.user)
    logs_list = AuditLog.objects.all()[:50]
    context = {'logs': logs_list, 'user': request.user}
    return render(request, 'admin_portal/logs.html', context)

@login_required(login_url='/manage/login/')
def settings_view(request):
    check_admin(request.user)
    context = {'user': request.user}
    return render(request, 'admin_portal/settings.html', context)
