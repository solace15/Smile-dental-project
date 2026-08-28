from django.db import models
from django.conf import settings

class Clinic(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('maintenance', 'Maintenance'),
        ('closed', 'Closed'),
    ]
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    access_password = models.CharField(max_length=128, blank=True)
    address = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Clinics'

    def __str__(self):
        return self.name

    def set_access_password(self, raw_password):
        from django.contrib.auth.hashers import make_password
        self.access_password = make_password(raw_password)

    def check_access_password(self, raw_password):
        from django.contrib.auth.hashers import check_password
        return bool(self.access_password) and check_password(raw_password, self.access_password)

    @property
    def patient_count(self):
        return self.patients.filter(status='active').count()

    @property
    def staff_count(self):
        return self.staff.filter(is_active=True).count()

    @property
    def revenue(self):
        total = self.invoices.filter(status='paid').aggregate(models.Sum('amount'))['amount__sum'] or 0
        return f'UGX {total:,.0f}'

class Patient(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending'),
        ('inactive', 'Inactive'),
    ]
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    last_visit = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    avatar_initials = models.CharField(max_length=2, blank=True)
    total_visits = models.PositiveIntegerField(default=0)
    clinic = models.ForeignKey(Clinic, on_delete=models.CASCADE, related_name='patients')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.avatar_initials and self.name:
            parts = self.name.split()
            self.avatar_initials = ''.join([p[0] for p in parts[:2]]).upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Treatment(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duration = models.CharField(max_length=50)
    icon = models.CharField(max_length=50, default='heart-pulse')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    @property
    def formatted_price(self):
        return f'UGX {self.price:,.0f}'

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('pending', 'Pending'),
        ('cancelled', 'Cancelled'),
    ]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    service = models.CharField(max_length=100)
    date = models.DateField()
    time = models.TimeField()
    duration = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    clinic = models.ForeignKey(Clinic, on_delete=models.CASCADE, related_name='appointments')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'time']

    def __str__(self):
        return f"{self.patient.name} - {self.service}"

    @property
    def time_display(self):
        return self.time.strftime('%H:%M')

class Invoice(models.Model):
    STATUS_CHOICES = [
        ('paid', 'Paid'),
        ('pending', 'Pending'),
        ('overdue', 'Overdue'),
    ]
    invoice_id = models.CharField(max_length=50, unique=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='invoices')
    date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    clinic = models.ForeignKey(Clinic, on_delete=models.CASCADE, related_name='invoices')
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return self.invoice_id

    @property
    def formatted_amount(self):
        return f'UGX {self.amount:,.0f}'

class ActivityLog(models.Model):
    ACTION_TYPES = [
        ('appointment', 'Appointment'),
        ('payment', 'Payment'),
        ('patient', 'Patient'),
        ('alert', 'Alert'),
    ]
    clinic = models.ForeignKey(Clinic, on_delete=models.CASCADE, related_name='activities', null=True, blank=True)
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=200, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
