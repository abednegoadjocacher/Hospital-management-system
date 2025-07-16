from django.db import models  #type: ignore
from django.contrib.auth.models import AbstractUser  #type: ignore
from django.core.validators import RegexValidator  #type: ignore
from django.utils import timezone  #type: ignore

class Gctu_User(AbstractUser):
    USER_TYPES = [
        ('admin', 'Admin'),
        ('doctor', 'Doctor'),
        ('nurse', 'Nurse'),
        ('student', 'Student'),
        ('lecturer', 'Lecturer'),
        ('staff', 'Non-Teaching Staff'),
    ]
    
    user_type = models.CharField(max_length=20, choices=USER_TYPES)
    phone = models.CharField(max_length=15, validators=[RegexValidator(r'^\+?1?\d{9,15}$')])
    emergency_contact_name = models.CharField(max_length=100)
    emergency_contact_phone = models.CharField(max_length=15, validators=[RegexValidator(r'^\+?1?\d{9,15}$')])
    medical_conditions = models.TextField(blank=True, null=True)
    is_active_user = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class StudentProfile(models.Model):
    user = models.OneToOneField(Gctu_User, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True)
    program = models.CharField(max_length=100)
    year_of_study = models.CharField(max_length=20)

class LecturerProfile(models.Model):
    user = models.OneToOneField(Gctu_User, on_delete=models.CASCADE, related_name='lecturer_profile')
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    position = models.CharField(max_length=50)

class StaffProfile(models.Model):
    user = models.OneToOneField(Gctu_User, on_delete=models.CASCADE, related_name='staff_profile')
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    role = models.CharField(max_length=50)

class HealthcareProvider(models.Model):
    PROVIDER_TYPES = [
        ('doctor', 'Doctor'),
        ('nurse', 'Nurse'),
    ]
    
    user = models.OneToOneField(Gctu_User, on_delete=models.CASCADE, related_name='provider_profile')
    provider_type = models.CharField(max_length=10, choices=PROVIDER_TYPES)
    specialization = models.CharField(max_length=100)
    license_number = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=100)
    is_available = models.BooleanField(default=True)

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    APPOINTMENT_TYPES = [
        ('general', 'General Checkup'),
        ('consultation', 'Consultation'),
        ('follow-up', 'Follow-up'),
        ('emergency', 'Emergency'),
    ]

    NOTIFICATION_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('both', 'Both'),
    ]
    
    patient = models.ForeignKey(Gctu_User, on_delete=models.CASCADE, related_name='patient_appointments')
    provider = models.ForeignKey(HealthcareProvider, on_delete=models.CASCADE, related_name='provider_appointments')
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    appointment_type = models.CharField(max_length=20, choices=APPOINTMENT_TYPES)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, null=True)
    notification_method = models.CharField(max_length=10, choices=NOTIFICATION_CHOICES, default='email')
    updated_by = models.ForeignKey(Gctu_User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_appointments')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['provider', 'appointment_date', 'appointment_time']

class ProviderAvailability(models.Model):
    DAYS_OF_WEEK = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    provider = models.ForeignKey(HealthcareProvider, on_delete=models.CASCADE, related_name='availability')
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    break_start = models.TimeField(null=True, blank=True)
    break_end = models.TimeField(null=True, blank=True)
    is_available = models.BooleanField(default=True)

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('both', 'Both'),
    ]
    
    user = models.ForeignKey(Gctu_User, on_delete=models.CASCADE, related_name='notifications')
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=10, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    sent_at = models.DateTimeField(null=True, blank=True)
    is_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class MedicalRecord(models.Model):
    patient = models.ForeignKey(Gctu_User, on_delete=models.CASCADE, related_name='medical_records')
    provider = models.ForeignKey(HealthcareProvider, on_delete=models.CASCADE, related_name='created_records')
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='medical_record')
    diagnosis = models.TextField()
    treatment = models.TextField()
    prescription = models.TextField(blank=True, null=True)
    follow_up_required = models.BooleanField(default=False)
    follow_up_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
