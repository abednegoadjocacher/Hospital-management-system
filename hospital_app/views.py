from django.shortcuts import render, redirect, get_object_or_404  #type: ignore
from django.contrib.auth import login, logout, authenticate  #type: ignore
from django.contrib.auth.decorators import login_required  #type: ignore
from django.contrib import messages   #type: ignore
from django.http import JsonResponse   #type: ignore
from django.views.decorators.csrf import csrf_exempt   #type: ignore
from django.utils import timezone  #type: ignore
from django.db.models import Q, Count   #type: ignore
from datetime import datetime, timedelta   #type: ignore
import json
from .models import *
# from .forms import *
from .utils import send_notification
from .utils import redirect_user_dashboard
from django.views.decorators.http import require_POST  #type: ignore
from django.contrib.auth import get_user_model  #type: ignore
from django.contrib.auth.decorators import user_passes_test  #type: ignore

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
@require_POST
def assign_provider_role(request):
    """Assign provider role (doctor/nurse) to a user"""
    user_id = request.POST.get('user_id')
    role = request.POST.get('provider_type')

    if not user_id or not role:
        messages.error(request, 'Both user and role are required.')
        return redirect('admin_dashboard')

    user = get_object_or_404(get_user_model(), id=user_id)

    if HealthcareProvider.objects.filter(user=user).exists():
        messages.error(request, f"{user.get_full_name()} is already a provider.")
        return redirect('admin_dashboard')

    HealthcareProvider.objects.create(user=user, provider_type=role, is_available=True)
    messages.success(request, f"{user.get_full_name()} has been assigned as a {role.capitalize()} successfully.")

    return redirect('admin_dashboard')





def home(request):
    """Home page view"""
    return render(request, 'hospital_app/index.html')

# def register_user(request):
#     """User registration view"""
#     if request.method == 'POST':
#         user_type = request.POST.get('userType')
        
#         # Create base user
#         user_data = {
#             'username': request.POST.get('email'),
#             'email': request.POST.get('email'),
#             'first_name': request.POST.get('firstName'),
#             'last_name': request.POST.get('lastName'),
#             'phone': request.POST.get('phone'),
#             'user_type': user_type,
#             'emergency_contact_name': request.POST.get('emergencyContact'),
#             'emergency_contact_phone': request.POST.get('emergencyPhone'),
#             'medical_conditions': request.POST.get('medicalConditions', ''),
#         }
        
#         user = Gctu_User.objects.create_user(
#             password=request.POST.get('password'),
#             **user_data
#         )
        
#         # Create specific profile based on user type
#         if user_type == 'student':
#             StudentProfile.objects.create(
#                 user=user,
#                 student_id=request.POST.get('studentId'),
#                 program=request.POST.get('program'),
#                 year_of_study=request.POST.get('year')
#             )
#         elif user_type == 'lecturer':
#             LecturerProfile.objects.create(
#                 user=user,
#                 employee_id=request.POST.get('employeeId'),
#                 department=request.POST.get('department'),
#                 position=request.POST.get('position')
#             )
#         elif user_type == 'staff':
#             StaffProfile.objects.create(
#                 user=user,
#                 employee_id=request.POST.get('staffEmployeeId'),
#                 department=request.POST.get('staffDepartment'),
#                 role=request.POST.get('staffRole')
#             )
        
#         messages.success(request, 'Registration successful! Please login.')
#         return redirect('login')
    
#     return render(request, 'hospital_app/register.html')


def register_user(request):
    """User registration view"""
    if request.method == 'POST':
        email = request.POST.get('email').lower()
        user_type = request.POST.get('userType')

        # Check if email already exists
        if Gctu_User.objects.filter(email=email).exists():
            messages.error(request, 'An account with this email already exists.')
            return render(request, 'hospital_app/register.html')

        user_data = {
            'username': email,
            'email': email,
            'first_name': request.POST.get('firstName'),
            'last_name': request.POST.get('lastName'),
            'phone': request.POST.get('phone'),
            'user_type': user_type,
            'emergency_contact_name': request.POST.get('emergencyContact'),
            'emergency_contact_phone': request.POST.get('emergencyPhone'),
            'medical_conditions': request.POST.get('medicalConditions', ''),
        }

        user = Gctu_User.objects.create_user(
            password=request.POST.get('password'),
            **user_data
        )

        # Create profile based on user type
        if user_type == 'student':
            StudentProfile.objects.create(
                user=user,
                student_id=request.POST.get('studentId'),
                program=request.POST.get('program'),
                year_of_study=request.POST.get('year')
            )
        elif user_type == 'lecturer':
            LecturerProfile.objects.create(
                user=user,
                employee_id=request.POST.get('employeeId'),
                department=request.POST.get('department'),
                position=request.POST.get('position')
            )
        elif user_type == 'staff':
            StaffProfile.objects.create(
                user=user,
                employee_id=request.POST.get('staffEmployeeId'),
                department=request.POST.get('staffDepartment'),
                role=request.POST.get('staffRole')
            )

        # ✅ Log in the user
        login(request, user)

        # ✅ Redirect to dashboard based on user type
        return redirect_user_dashboard(user)

    return render(request, 'hospital_app/register.html')


def login_user(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect_user_dashboard(request.user)

    if request.method == 'POST':
        email = request.POST.get('email').lower()
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)

        if user:
            login(request, user)
            return redirect_user_dashboard(user)
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'hospital_app/login.html')



# def login_user(request):
#     """User login view"""
#     if request.method == 'POST':
#         email = request.POST.get('email')
#         password = request.POST.get('password')
#         user_type = request.POST.get('userType')
        
#         user = authenticate(request, username=email, password=password)
        
#         if user and user.user_type == user_type:
#             login(request, user)
            
#             # Redirect based on user type
#             if user_type == 'admin':
#                 return redirect('admin_dashboard')
#             elif user_type in ['doctor', 'nurse']:
#                 return redirect('provider_dashboard')
#             else:
#                 return redirect('user_dashboard')
#         else:
#             messages.error(request, 'Invalid credentials or user type.')
    
#     return render(request, 'hospital_app/login.html')

@login_required
def admin_dashboard(request):
    """Admin dashboard view"""
    if request.user.user_type != 'admin':
        return redirect('home')
    
    # Get statistics
    total_users = Gctu_User.objects.filter(user_type__in=['student', 'lecturer', 'staff']).count()
    total_doctors = HealthcareProvider.objects.filter(provider_type='doctor').count()
    total_nurses = HealthcareProvider.objects.filter(provider_type='nurse').count()
    today_appointments = Appointment.objects.filter(appointment_date=timezone.now().date()).count()
    
    # Get recent appointments
    recent_appointments = Appointment.objects.select_related('patient', 'provider__user').order_by('-created_at')[:10]
    
    # Get provider statistics
    providers_stats = HealthcareProvider.objects.annotate(
        total_appointments=Count('provider_appointments'),
        completed_appointments=Count('provider_appointments', filter=Q(provider_appointments__status='completed')),
        pending_appointments=Count('provider_appointments', filter=Q(provider_appointments__status='pending')),
        cancelled_appointments=Count('provider_appointments', filter=Q(provider_appointments__status='cancelled'))
    )
    
    context = {
        'total_users': total_users,
        'total_doctors': total_doctors,
        'total_nurses': total_nurses,
        'today_appointments': today_appointments,
        'recent_appointments': recent_appointments,
        'providers_stats': providers_stats,
    }
    
    return render(request, 'hospital_app/admin_dashboard.html', context)

@login_required
def user_dashboard(request):
    """User dashboard view"""
    if request.user.user_type not in ['student', 'lecturer', 'staff']:
        return redirect('home')
    
    # Get user's appointments
    appointments = Appointment.objects.filter(patient=request.user).select_related('provider__user').order_by('-appointment_date', '-appointment_time')
    
    # Get statistics
    upcoming_appointments = appointments.filter(appointment_date__gte=timezone.now().date(), status__in=['pending', 'confirmed']).count()
    completed_appointments = appointments.filter(status='completed').count()
    pending_appointments = appointments.filter(status='pending').count()
    cancelled_appointments = appointments.filter(status='cancelled').count()

    # ✅ Add doctors and nurses for appointment booking form
    doctors = HealthcareProvider.objects.filter(provider_type='doctor', is_available=True).select_related('user')
    nurses = HealthcareProvider.objects.filter(provider_type='nurse', is_available=True).select_related('user')
    
    context = {
        'appointments': appointments,
        'upcoming_appointments': upcoming_appointments,
        'completed_appointments': completed_appointments,
        'pending_appointments': pending_appointments,
        'cancelled_appointments': cancelled_appointments,

        # 👇 Add these
        'doctors': doctors,
        'nurses': nurses,
    }
    
    return render(request, 'hospital_app/user_dashboard.html', context)

@login_required
def provider_dashboard(request):
    """Provider dashboard view"""
    if request.user.user_type not in ['doctor', 'nurse']:
        return redirect('home')
    
    provider = get_object_or_404(HealthcareProvider, user=request.user)
    
    # Get provider's appointments
    appointments = Appointment.objects.filter(provider=provider).select_related('patient').order_by('-appointment_date', '-appointment_time')
    
    # Get today's appointments
    today_appointments = appointments.filter(appointment_date=timezone.now().date())
    
    # Get statistics
    pending_confirmations = appointments.filter(status='pending').count()
    completed_this_month = appointments.filter(
        status='completed',
        appointment_date__month=timezone.now().month,
        appointment_date__year=timezone.now().year
    ).count()
    cancelled_this_month = appointments.filter(
        status='cancelled',
        appointment_date__month=timezone.now().month,
        appointment_date__year=timezone.now().year
    ).count()
    
    context = {
        'provider': provider,
        'appointments': appointments,
        'today_appointments': today_appointments,
        'pending_confirmations': pending_confirmations,
        'completed_this_month': completed_this_month,
        'cancelled_this_month': cancelled_this_month,
    }
    
    return render(request, 'hospital_app/provider_dashboard.html', context)

@login_required
def book_appointment(request):
    """Book appointment view"""
    if request.method == 'POST':
        provider_id = request.POST.get('provider')
        appointment_date = request.POST.get('preferredDate')
        appointment_time = request.POST.get('preferredTime')
        appointment_type = request.POST.get('appointmentType')
        reason = request.POST.get('reason')
        notification_method = request.POST.get('notificationMethod')

        provider = get_object_or_404(HealthcareProvider, id=provider_id)

        # Check if slot is already taken
        existing_appointment = Appointment.objects.filter(
            provider=provider,
            appointment_date=appointment_date,
            appointment_time=appointment_time
        ).exists()

        if existing_appointment:
            messages.error(request, 'This time slot is already booked. Please select another.')
            return redirect('user_dashboard')

        # ✅ Create appointment
        appointment = Appointment.objects.create(
            patient=request.user,
            provider=provider,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            appointment_type=appointment_type,
            reason=reason,
            notification_method=notification_method  # <-- this field should exist in Appointment
        )

        # ✅ Create notification
        Notification.objects.create(
            user=request.user,
            appointment=appointment,
            notification_type=notification_method,
            message=f'Your appointment with {provider.user.get_full_name()} has been scheduled for {appointment_date} at {appointment_time}.'
        )

        # ✅ Send real-time notification (via email, SMS or both)
        send_notification(appointment, 'confirmed')

        messages.success(request, 'Appointment booked successfully!')
        return redirect('user_dashboard')

    # GET request – show doctors and nurses
    doctors = HealthcareProvider.objects.filter(provider_type='doctor', is_available=True).select_related('user')
    nurses = HealthcareProvider.objects.filter(provider_type='nurse', is_available=True).select_related('user')

    context = {
        'doctors': doctors,
        'nurses': nurses,
    }

    return render(request, 'hospital_app/book_appointment.html', context)

@login_required
@csrf_exempt
def confirm_appointment(request, appointment_id):
    """Confirm appointment (Provider only)"""
    if request.user.user_type not in ['doctor', 'nurse']:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    appointment = get_object_or_404(Appointment, id=appointment_id, provider__user=request.user)
    appointment.status = 'confirmed'
    appointment.save()
    
    # Send confirmation notification
    send_notification(appointment, 'confirmed')
    
    return JsonResponse({'success': True, 'message': 'Appointment confirmed'})

@login_required
@csrf_exempt
def cancel_appointment(request, appointment_id):
    """Cancel appointment"""
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    # Check permissions
    if request.user != appointment.patient and request.user != appointment.provider.user:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    if request.method == 'POST':
        reason = request.POST.get('reason', 'No reason provided')

        appointment.status = 'cancelled'
        appointment.notes = f"Cancelled: {reason}"
        appointment.save()
        
        # Send cancellation notification
        send_notification(appointment, 'cancelled')

        # ✅ Redirect to dashboard with success message
        messages.success(request, 'Appointment cancelled successfully.')
        return redirect('user_dashboard')
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)

@login_required
@csrf_exempt
def complete_appointment(request, appointment_id):
    """Mark appointment as completed (Provider only)"""
    if request.user.user_type not in ['doctor', 'nurse']:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    appointment = get_object_or_404(Appointment, id=appointment_id, provider__user=request.user)
    appointment.status = 'completed'
    appointment.save()
    
    return JsonResponse({'success': True, 'message': 'Appointment marked as completed'})

@login_required
def get_available_slots(request):
    """Get available time slots for a provider"""
    provider_id = request.GET.get('provider_id')
    date = request.GET.get('date')
    
    if not provider_id or not date:
        return JsonResponse({'error': 'Missing parameters'}, status=400)
    
    provider = get_object_or_404(HealthcareProvider, id=provider_id)
    appointment_date = datetime.strptime(date, '%Y-%m-%d').date()
    
    # Get provider's availability for the day
    day_of_week = appointment_date.weekday()
    availability = ProviderAvailability.objects.filter(
        provider=provider,
        day_of_week=day_of_week,
        is_available=True
    ).first()
    
    if not availability:
        return JsonResponse({'slots': []})
    
    # Get booked slots
    booked_slots = Appointment.objects.filter(
        provider=provider,
        appointment_date=appointment_date,
        status__in=['pending', 'confirmed']
    ).values_list('appointment_time', flat=True)
    
    # Generate available slots
    available_slots = []
    current_time = availability.start_time
    end_time = availability.end_time
    
    while current_time < end_time:
        # Skip break time
        if availability.break_start and availability.break_end:
            if availability.break_start <= current_time < availability.break_end:
                current_time = (datetime.combine(appointment_date, current_time) + timedelta(minutes=30)).time()
                continue
        
        # Check if slot is not booked
        if current_time not in booked_slots:
            available_slots.append(current_time.strftime('%H:%M'))
        
        # Move to next 30-minute slot
        current_time = (datetime.combine(appointment_date, current_time) + timedelta(minutes=30)).time()
    
    return JsonResponse({'slots': available_slots})

@login_required
def logout_user(request):
    """Logout the user and redirect to home page"""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')