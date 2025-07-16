from django.contrib import admin  #type: ignore
from django.contrib.auth.admin import UserAdmin  #type: ignore
from .models import (
    Gctu_User,
    StudentProfile,
    LecturerProfile,
    StaffProfile,
    HealthcareProvider,
    Appointment,
    ProviderAvailability,
    Notification,
    MedicalRecord
)

# Custom admin for Gctu_User
@admin.register(Gctu_User)
class GctuUserAdmin(UserAdmin):
    model = Gctu_User
    list_display = ('username', 'email', 'user_type', 'is_staff', 'is_active')
    list_filter = ('user_type', 'is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone')}),
        ('Emergency Contact', {'fields': ('emergency_contact_name', 'emergency_contact_phone')}),
        ('Medical Info', {'fields': ('medical_conditions',)}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
        ('Custom Fields', {'fields': ('user_type',)}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'user_type'),
        }),
    )
    search_fields = ('username', 'email')
    ordering = ('username',)

# Enhanced admin for Appointment
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'provider', 'appointment_date', 'appointment_time', 'status', 'notification_method')
    list_filter = ('status', 'appointment_date', 'notification_method')
    search_fields = ('patient__email', 'provider__user__email', 'status')
    ordering = ('-appointment_date', '-appointment_time')




@admin.register(HealthcareProvider)
class HealthcareProviderAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'specialization')
    search_fields = ('user__email', 'department', 'specialization')
    list_filter = ('department',)
# Register other models
admin.site.register(StudentProfile)
admin.site.register(LecturerProfile)
admin.site.register(StaffProfile)
# admin.site.register(HealthcareProvider)
# admin.site.register(Appointment)
admin.site.register(ProviderAvailability)
admin.site.register(Notification)
admin.site.register(MedicalRecord)
