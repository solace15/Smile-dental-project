from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.http import JsonResponse
from django.utils.dateparse import parse_date, parse_time
from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from clinic.models import Clinic, Patient, Appointment, Treatment
from .models import Doctor, Service, Review, ContactMessage


def home(request):
    return render(request, 'patient_portal/index.html')

def patient_login(request):
    if request.user.is_authenticated and request.user.role == 'patient':
        return redirect('patient_account')
    if request.method == 'POST':
        email = request.POST.get('email','').strip().lower()
        password = request.POST.get('password','')
        user = authenticate(request, username=email, password=password)
        if user and user.role == 'patient':
            login(request, user)
            return redirect('patient_account')
        messages.error(request, 'Invalid email or password.')
    return render(request, 'patient_portal/login.html')

def patient_register(request):
    if request.method == 'POST':
        from accounts.models import User
        first=request.POST.get('first_name','').strip(); last=request.POST.get('last_name','').strip()
        email=request.POST.get('email','').strip().lower(); phone=request.POST.get('phone','').strip(); password=request.POST.get('password','')
        name=(first+' '+last).strip()
        if not first or not last or not email or not phone or len(password) < 8:
            messages.error(request,'Please complete all fields. Password must be at least 8 characters.')
        elif User.objects.filter(username=email).exists():
            messages.error(request,'An account with that email already exists.')
        else:
            user=User.objects.create_user(username=email,email=email,first_name=first,last_name=last,role='patient',phone=phone,password=password)
            clinic=Clinic.objects.filter(status='active').first()
            if clinic: Patient.objects.create(name=name,email=email,phone=phone,clinic=clinic)
            login(request,user)
            return redirect('patient_account')
    return render(request,'patient_portal/register.html')

@login_required
def dashboard(request):
    if request.user.role != 'patient':
        return redirect('home')
    view = request.GET.get('view', 'appointments')
    if view not in {'appointments', 'profile', 'review'}:
        view = 'appointments'
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'profile':
            name = request.POST.get('name', '').strip()
            phone = request.POST.get('phone', '').strip()
            if not name or not phone:
                messages.error(request, 'Name and phone are required.')
            else:
                parts = name.split()
                request.user.first_name = parts[0]
                request.user.last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
                request.user.phone = phone
                request.user.save()
                Patient.objects.filter(email=request.user.email).update(name=name, phone=phone)
                messages.success(request, 'Profile updated successfully.')
                return redirect('/account/?view=profile')
        elif action == 'review':
            comment = request.POST.get('comment', '').strip()
            rating = int(request.POST.get('rating', '5'))
            if not comment:
                messages.error(request, 'Please write a review.')
            else:
                rating = max(1, min(5, rating))
                patient = Patient.objects.filter(email=request.user.email).first()
                Review.objects.create(patient_name=request.user.get_full_name() or 'Patient', rating=rating, comment=comment, clinic=patient.clinic if patient else None)
                messages.success(request, 'Thank you for your review.')
                return redirect('/account/?view=review')
    appts = Appointment.objects.filter(patient__email=request.user.email).select_related('clinic').order_by('-date', 'time')[:20]
    return render(request, 'patient_portal/dashboard.html', {'appointments': appts, 'view': view})

def clinic_login(request, slug):
    clinic=get_object_or_404(Clinic,slug=slug,status='active')
    if request.method=='POST':
        entered_name=request.POST.get('clinic_name','').strip()
        password=request.POST.get('password','')
        if entered_name.lower()==clinic.name.lower() and clinic.check_access_password(password):
            from accounts.models import User
            staff = User.objects.filter(clinic=clinic, role__in=['dentist','hygienist','receptionist'], is_active=True).first()
            if staff:
                login(request, staff)
                request.session['clinic_id']=clinic.id
                return redirect('clinic:dashboard')
            messages.error(request,'This clinic has no staff account set up yet. Please contact the administrator.')
        else:
            messages.error(request,'Invalid clinic credentials.')
    return render(request,'patient_portal/clinic_login.html',{'clinic':clinic})

def clinic_logout(request):
    request.session.pop('clinic_id', None)
    logout(request)
    return redirect('home')

def admin_login(request):
    from accounts.models import User
    if request.method=='POST':
        name=request.POST.get('name','').strip()
        password=request.POST.get('password','')
        user=User.objects.filter(role='admin').filter(username__iexact=name).first() or User.objects.filter(role='admin', first_name__iexact=name).first() or next((u for u in User.objects.filter(role='admin') if u.get_full_name().strip().lower()==name.lower()), None)
        if user and user.check_password(password):
            login(request,user)
            return redirect('admin_portal:overview')
        messages.error(request,'Invalid administrator credentials.')
    return render(request,'patient_portal/admin_login.html')

def api_clinics(request):
    return JsonResponse([{'id':c.id,'name':c.name,'slug':c.slug,'address':c.address,'location':c.address,'phone':c.phone,'email':c.email} for c in Clinic.objects.filter(status='active')],safe=False)

def api_doctors(request):
    qs=Doctor.objects.filter(status='active').select_related('clinic')
    if request.GET.get('clinic_id'): qs=qs.filter(clinic_id=request.GET['clinic_id'])
    return JsonResponse([{'id':d.id,'name':d.name,'specialization':d.specialization,'clinic_id':d.clinic_id,'clinic_name':d.clinic.name,'phone':d.phone,'email':d.email,'image_url':d.image_url} for d in qs],safe=False)

def api_services(request):
    qs=Service.objects.filter(is_active=True)
    return JsonResponse([{'id':s.id,'name':s.name,'description':s.description,'price':s.price,'formatted_price':s.formatted_price,'duration':s.duration,'image_url':s.image_url} for s in qs],safe=False)

def api_reviews(request):
    qs=Review.objects.select_related('clinic').order_by('-created_at')[:30]
    return JsonResponse([{'id':r.id,'patient_name':r.patient_name,'rating':r.rating,'comment':r.comment,'clinic_name':r.clinic.name if r.clinic else ''} for r in qs],safe=False)

@csrf_exempt
@require_http_methods(['POST'])
def api_appointment(request):
    import json
    try:
        data=json.loads(request.body or '{}')
    except (TypeError,ValueError,json.JSONDecodeError):
        return JsonResponse({'error':'Invalid request data.'},status=400)
    required=['patient_name','patient_phone','clinic_id','appointment_date','appointment_time']
    if any(not str(data.get(k,'')).strip() for k in required):
        return JsonResponse({'error':'Please complete the required appointment fields.'},status=400)
    appointment_date=parse_date(str(data['appointment_date']))
    appointment_time=parse_time(str(data['appointment_time']))
    if not appointment_date or not appointment_time:
        return JsonResponse({'error':'Please provide a valid appointment date and time.'},status=400)
    if appointment_date < timezone.now().date():
        return JsonResponse({'error':'Appointment date cannot be in the past.'},status=400)
    try: clinic_id=int(data['clinic_id'])
    except (TypeError,ValueError): return JsonResponse({'error':'Invalid clinic.'},status=400)
    clinic=get_object_or_404(Clinic,id=clinic_id,status='active')
    name=str(data['patient_name']).strip(); phone=str(data['patient_phone']).strip(); email=str(data.get('email','')).strip().lower()
    patient=Patient.objects.filter(phone=phone,clinic=clinic).first()
    if not patient:
        patient=Patient.objects.create(name=name,phone=phone,email=email,clinic=clinic)
    else:
        patient.name=name or patient.name
        if email: patient.email=email
        patient.save(update_fields=['name','email'])
    service_obj=Service.objects.filter(id=data.get('service_id'),is_active=True).first() if data.get('service_id') else None
    doctor_obj=Doctor.objects.filter(id=data.get('doctor_id'),clinic=clinic,status='active').first() if data.get('doctor_id') else None
    service_name=service_obj.name if service_obj else str(data.get('service','Consultation')).strip() or 'Consultation'
    note=str(data.get('notes','')).strip()
    if doctor_obj: note=(note+'\nPreferred dentist: '+doctor_obj.name).strip()
    Appointment.objects.create(patient=patient,service=service_name,date=appointment_date,time=appointment_time,duration=service_obj.duration if service_obj and service_obj.duration else str(data.get('duration','30 min')),status='pending',clinic=clinic,notes=note)
    return JsonResponse({'ok':True,'message':'Appointment request received.'})

@csrf_exempt
@require_http_methods(['POST'])
def api_review(request):
    import json
    try: data=json.loads(request.body or '{}')
    except (TypeError,ValueError,json.JSONDecodeError): return JsonResponse({'error':'Invalid request data.'},status=400)
    comment=str(data.get('comment','')).strip()
    if not comment: return JsonResponse({'error':'Please write a review.'},status=400)
    try: rating=int(data.get('rating',5))
    except (TypeError,ValueError): rating=5
    Review.objects.create(patient_name=str(data.get('patient_name','Patient')).strip() or 'Patient',rating=max(1,min(5,rating)),comment=comment)
    return JsonResponse({'ok':True})

@csrf_exempt
@require_http_methods(['POST'])
def api_contact(request):
    import json
    try: data=json.loads(request.body or '{}')
    except (TypeError,ValueError,json.JSONDecodeError): return JsonResponse({'error':'Invalid request data.'},status=400)
    name=str(data.get('name','')).strip(); email=str(data.get('email','')).strip().lower(); message=str(data.get('message','')).strip()
    if not name or not email or not message or '@' not in email: return JsonResponse({'error':'Please provide a valid name, email and message.'},status=400)
    ContactMessage.objects.create(name=name,email=email,phone=str(data.get('phone','')).strip(),subject=str(data.get('subject','')).strip(),message=message)
    return JsonResponse({'ok':True})
