import os
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from clinic.models import Clinic, Patient, Treatment, Appointment, Invoice, ActivityLog
from admin_portal.models import AuditLog
from patient_portal.models import Doctor, Service, Review

class Command(BaseCommand):
    help = 'Populate Smile Dental with realistic demo data.'

    def handle(self, *args, **kwargs):
        clinics_data = [
            dict(name='Smile Dental Kampala', slug='kampala', address='Plot 12, Acacia Avenue, Kololo, Kampala', phone='+256 700 100 100', email='kampala@smiledental.ug'),
            dict(name='Smile Dental Entebbe', slug='entebbe', address='Airport Road, Entebbe, Wakiso', phone='+256 700 200 200', email='entebbe@smiledental.ug'),
            dict(name='Smile Dental Jinja', slug='jinja', address='Main Street, Jinja City', phone='+256 700 300 300', email='jinja@smiledental.ug'),
            dict(name='Smile Dental Mbarara', slug='mbarara', address='High Street, Mbarara City', phone='+256 700 400 400', email='mbarara@smiledental.ug'),
        ]
        clinics=[]
        for data in clinics_data:
            c,_=Clinic.objects.get_or_create(slug=data['slug'], defaults=data)
            for k,v in data.items(): setattr(c,k,v)
            c.status='active'; c.save()
            clinics.append(c)

        # Clinic passwords are deliberately not printed into the UI or README.
        # Set SMILE_CLINIC_PASSWORD_<SLUG> before running this command to customize them.
        default_clinic_password = os.environ.get('SMILE_CLINIC_PASSWORD', 'SmileClinic2026!')
        for c in clinics:
            pw=os.environ.get(f'SMILE_CLINIC_PASSWORD_{c.slug.upper()}', default_clinic_password)
            if not c.access_password: c.set_access_password(pw); c.save(update_fields=['access_password'])

        admin_name='Paul Kermu'
        admin_username='paul.kermu'
        admin_password=os.environ.get('SMILE_ADMIN_PASSWORD')
        if not admin_password:
            admin_password='ChangeMeBeforeProduction!'
            self.stdout.write(self.style.WARNING('No SMILE_ADMIN_PASSWORD environment variable found; a temporary admin password was created. Change it before production.'))
        admin=User.objects.filter(username=admin_username).first()
        if not admin:
            admin=User.objects.create_user(username=admin_username,email='admin@smiledental.ug',first_name='Paul',last_name='Kermu',role='admin',is_staff=True,is_superuser=True,password=admin_password)
        else:
            admin.first_name='Paul'; admin.last_name='Kermu'; admin.role='admin'; admin.is_staff=True; admin.is_superuser=True; admin.save()
            if admin_password != 'ChangeMeBeforeProduction!': admin.set_password(admin_password); admin.save()

        staff_data=[
            ('kampala','Dr. Sarah Nambasa','Dentist','sarah.nambasa@smiledental.ug'),
            ('entebbe','Dr. James Okello','Dentist','james.okello@smiledental.ug'),
            ('jinja','Dr. Aisha Namukasa','Dentist','aisha.namukasa@smiledental.ug'),
            ('mbarara','Dr. Brian Tumusiime','Dentist','brian.tumusiime@smiledental.ug'),
        ]
        for slug,name,role,email in staff_data:
            username=f'clinic_{slug}'
            c=Clinic.objects.get(slug=slug)
            u=User.objects.filter(username=username).first()
            first,last=(name.replace('Dr. ','').split(' ',1)+[''])[:2]
            if not u: u=User.objects.create_user(username=username,email=email,first_name=first,last_name=last,role='dentist',clinic=c,password='ClinicStaff2026!')
            else: u.clinic=c; u.role='dentist'; u.save()

        treatments=[
            ('General Dentistry','Exams, cleaning, fillings and routine oral health care.',80000,'45 min'),
            ('Dental Implants','Planned tooth replacement with a natural-looking result.',2500000,'2 hrs'),
            ('Orthodontics','Braces and clear aligners for improved bite and alignment.',3000000,'Varies'),
            ('Root Canal Therapy','Treatment for infected or damaged tooth pulp.',300000,'90 min'),
            ('Pediatric Dentistry','Gentle, age-appropriate dental care for children.',50000,'30 min'),
            ('Teeth Whitening','Professional whitening designed around your smile goals.',150000,'60 min'),
            ('Dental Fillings','Tooth-coloured restorations for cavities and minor damage.',120000,'45 min'),
            ('Crowns & Bridges','Restore damaged or missing teeth with planned restorative care.',700000,'60 min'),
            ('Gum Care','Assessment and treatment for gum health and periodontal concerns.',180000,'60 min'),
            ('Dentures','Removable tooth-replacement options planned for comfort and function.',600000,'Varies'),
            ('Oral Surgery','Surgical dental care planned around your individual clinical needs.',900000,'Varies'),
            ('Emergency Dental Care','Help with urgent tooth pain, swelling, injury and other dental concerns.',150000,'30–60 min'),
        ]
        for n,d,p,dur in treatments:
            Treatment.objects.get_or_create(name=n,defaults=dict(description=d,price=p,duration=dur,icon='heart-pulse'))
            Service.objects.get_or_create(name=n,defaults=dict(description=d,price=p,duration=dur))

        doctors=[
            ('Dr. Sarah Nambasa','General & Family Dentistry','kampala'),
            ('Dr. James Okello','Restorative Dentistry','entebbe'),
            ('Dr. Aisha Namukasa','Cosmetic Dentistry','jinja'),
            ('Dr. Brian Tumusiime','Orthodontics','mbarara'),
            ('Dr. Esther Atim','Paediatric Dentistry','kampala'),
            ('Dr. Isaac Mugisha','Oral Surgery','mbarara'),
        ]
        for n,spec,slug in doctors:
            Doctor.objects.get_or_create(name=n,clinic=Clinic.objects.get(slug=slug),defaults={'specialization':spec,'email':n.lower().replace(' ','').replace('dr.','')+'@smiledental.ug'})

        patients=[
            ('Mariam Namirembe','mariam.n@sample.ug','+256 772 123 456','kampala'),
            ('Joshua Ssemanda','joshua.s@sample.ug','+256 783 234 567','entebbe'),
            ('Sarah Nakato','sarah.n@sample.ug','+256 701 345 678','jinja'),
            ('David Mugisha','david.m@sample.ug','+256 752 456 789','mbarara'),
            ('Grace Achieng','grace.a@sample.ug','+256 775 567 890','kampala'),
        ]
        for name,email,phone,slug in patients:
            c=Clinic.objects.get(slug=slug)
            Patient.objects.get_or_create(email=email,defaults={'name':name,'phone':phone,'clinic':c,'status':'active','last_visit':timezone.now().date()-timedelta(days=8),'total_visits':3})

        # Demo patient account for testing the patient portal.
        demo_email='mariam.n@sample.ug'
        demo_password=os.environ.get('SMILE_PATIENT_PASSWORD', 'PatientDemo2026!')
        demo=User.objects.filter(username=demo_email).first()
        if not demo:
            demo=User.objects.create_user(username=demo_email,email=demo_email,first_name='Mariam',last_name='Namirembe',role='patient',phone='+256 772 123 456',password=demo_password)
        else:
            demo.role='patient'; demo.phone='+256 772 123 456'; demo.set_password(demo_password); demo.save()

        today=timezone.now().date()
        first_clinic=clinics[0]
        for i,p in enumerate(Patient.objects.all()[:5]):
            Appointment.objects.get_or_create(patient=p,date=today+timedelta(days=i+1),time=f'{9+i:02d}:00',defaults={'service':['Dental Cleaning','Check-up','Whitening','Filling','Braces'][i],'duration':'45 min','status':'confirmed' if i<3 else 'pending','clinic':p.clinic})
        for i,p in enumerate(Patient.objects.all()[:4]):
            Invoice.objects.get_or_create(invoice_id=f'UG-2026-{842-i}',defaults={'patient':p,'date':today-timedelta(days=i+2),'amount':[80000,250000,120000,450000][i],'status':'paid' if i<3 else 'pending','clinic':p.clinic,'description':'Dental treatment'})

        for name,rating,comment,slug in [
            ('Mariam Namirembe',5,'The team was kind, professional and explained everything clearly.','kampala'),
            ('Joshua Ssemanda',5,'Clean facility and a very smooth appointment experience.','entebbe'),
            ('Sarah Nakato',4,'Friendly staff and good follow-up after treatment.','jinja'),
        ]:
            Review.objects.get_or_create(patient_name=name,comment=comment,defaults={'rating':rating,'clinic':Clinic.objects.get(slug=slug)})

        self.stdout.write(self.style.SUCCESS('Smile Dental demo data is ready.'))
        self.stdout.write('Clinic links: /clinic/kampala/  /clinic/entebbe/  /clinic/jinja/  /clinic/mbarara/')
