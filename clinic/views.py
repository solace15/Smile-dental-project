import json
from datetime import timedelta
from django.shortcuts import render, redirect
from django.core.exceptions import PermissionDenied
from django.db.models import Sum
from django.utils import timezone
from .models import Clinic, Patient, Treatment, Appointment, Invoice, ActivityLog

def check_clinic_access(user):
    """Verifies that the user is authenticated and is superuser/staff or clinic staff."""
    if not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    if hasattr(user, 'is_clinic_staff'):
        return user.is_clinic_staff()
    return False

def get_current_clinic(request):
    """Retrieves clinic from session, user relation, active status, or first fallback."""
    clinic_id = request.session.get('clinic_id')
    if clinic_id:
        clinic = Clinic.objects.filter(id=clinic_id).first()
        if clinic:
            return clinic

    if request.user.is_authenticated and hasattr(request.user, 'clinic') and request.user.clinic:
        return request.user.clinic

    return Clinic.objects.filter(status='active').first() or Clinic.objects.first()

def dashboard(request):
    if not check_clinic_access(request.user):
        return redirect('home')

    clinic = get_current_clinic(request)
    if not clinic:
        raise PermissionDenied("No clinic records found.")

    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())

    stats = {
        'total_patients': Patient.objects.filter(clinic=clinic, status='active').count(),
        'appointments_today': Appointment.objects.filter(clinic=clinic, date=today).count(),
        'revenue_today': Invoice.objects.filter(clinic=clinic, date=today, status='paid').aggregate(Sum('amount'))['amount__sum'] or 0,
        'pending_approvals': Appointment.objects.filter(clinic=clinic, status='pending').count(),
    }

    today_appointments = Appointment.objects.filter(clinic=clinic, date=today).select_related('patient')[:5]
    activities = ActivityLog.objects.filter(clinic=clinic)[:4]

    # Revenue data for chart (last 7 days)
    revenue_labels = []
    revenue_data = []
    for i in range(7):
        day = week_start + timedelta(days=i)
        revenue_labels.append(day.strftime('%a'))
        day_revenue = Invoice.objects.filter(clinic=clinic, date=day, status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
        revenue_data.append(float(day_revenue))

    context = {
        'clinic': clinic,
        'stats': stats,
        'appointments': today_appointments,
        'activities': activities,
        'revenue_labels': json.dumps(revenue_labels),
        'revenue_data': json.dumps(revenue_data),
        'user': request.user,
    }
    return render(request, 'clinic/dashboard.html', context)

def appointments(request):
    if not check_clinic_access(request.user):
        return redirect('home')
    
    clinic = get_current_clinic(request)
    if not clinic:
        raise PermissionDenied("No clinic records found.")

    appointments_list = Appointment.objects.filter(clinic=clinic).select_related('patient').order_by('-date', '-time')
    context = {'appointments': appointments_list, 'clinic': clinic, 'user': request.user}
    return render(request, 'clinic/appointments.html', context)

def patients(request):
    if not check_clinic_access(request.user):
        return redirect('home')

    clinic = get_current_clinic(request)
    if not clinic:
        raise PermissionDenied("No clinic records found.")

    patients_list = Patient.objects.filter(clinic=clinic).order_by('-created_at')
    context = {'patients': patients_list, 'clinic': clinic, 'user': request.user}
    return render(request, 'clinic/patients.html', context)

def treatments(request):
    if not check_clinic_access(request.user):
        return redirect('home')

    clinic = get_current_clinic(request)
    if not clinic:
        raise PermissionDenied("No clinic records found.")

    treatments_list = Treatment.objects.filter(is_active=True)
    context = {'treatments': treatments_list, 'clinic': clinic, 'user': request.user}
    return render(request, 'clinic/treatments.html', context)

def billing(request):
    if not check_clinic_access(request.user):
        return redirect('home')

    clinic = get_current_clinic(request)
    if not clinic:
        raise PermissionDenied("No clinic records found.")

    invoices_list = Invoice.objects.filter(clinic=clinic).select_related('patient')[:10]

    total_revenue = Invoice.objects.filter(clinic=clinic, status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
    outstanding = Invoice.objects.filter(clinic=clinic, status='pending').aggregate(Sum('amount'))['amount__sum'] or 0
    overdue = Invoice.objects.filter(clinic=clinic, status='overdue').aggregate(Sum('amount'))['amount__sum'] or 0

    # Payment status breakdown for chart
    paid_count = Invoice.objects.filter(clinic=clinic, status='paid').count()
    pending_count = Invoice.objects.filter(clinic=clinic, status='pending').count()
    overdue_count = Invoice.objects.filter(clinic=clinic, status='overdue').count()
    
    total = paid_count + pending_count + overdue_count
    if total > 0:
        payment_data = [
            round((paid_count / total) * 100),
            round((pending_count / total) * 100),
            round((overdue_count / total) * 100),
        ]
    else:
        payment_data = [0, 0, 0]

    context = {
        'invoices': invoices_list,
        'clinic': clinic,
        'user': request.user,
        'total_revenue': total_revenue,
        'outstanding': outstanding,
        'overdue': overdue,
        'payment_data': json.dumps(payment_data),
    }
    return render(request, 'clinic/billing.html', context)

def settings_view(request):
    if not check_clinic_access(request.user):
        return redirect('home')

    clinic = get_current_clinic(request)
    if not clinic:
        raise PermissionDenied("No clinic records found.")

    context = {'clinic': clinic, 'user': request.user}
    return render(request, 'clinic/settings.html', context)