from django.shortcuts import redirect  # type: ignore
from django.core.mail import send_mail  # type: ignore
from django.conf import settings  # type: ignore
from django.template.loader import render_to_string  # type: ignore
from django.utils import timezone  # type: ignore
from datetime import datetime, timedelta  # type: ignore
import logging

logger = logging.getLogger(__name__)

def send_email_notification(user, subject, message, html_message=None):
    """Send email notification to user"""
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {user.email}: {str(e)}")
        return False

def send_sms_notification(phone_number, message):
    """Send SMS notification using Twilio or any SMS provider"""
    try:
        # Simulated SMS sending (replace with real API like Twilio)
        logger.info(f"SMS to {phone_number}: {message}")
        return True
    except Exception as e:
        logger.error(f"Failed to send SMS to {phone_number}: {str(e)}")
        return False

def send_notification(appointment, event_type):
    """Send notification(s) based on appointment and event type ('confirmed', 'cancelled', etc.)"""
    from .models import Notification

    user = appointment.patient
    provider_name = appointment.provider.user.get_full_name()
    appointment_datetime = f"{appointment.appointment_date} at {appointment.appointment_time}"

    # Prepare message content
    subject = f"Appointment {event_type.title()}"
    message = f"Your appointment with {provider_name} on {appointment_datetime} has been {event_type}."

    # Find all unsent notifications tied to this appointment
    notifications = Notification.objects.filter(appointment=appointment, is_sent=False)

    if not notifications.exists():
        # Fallback to appointment.notification_method if no explicit notifications
        notifications = [Notification(
            user=user,
            appointment=appointment,
            notification_type=appointment.notification_method,
            message=message
        )]

    for notification in notifications:
        success = False

        if notification.notification_type in ['email', 'both']:
            success = send_email_notification(user, subject, message)

        if notification.notification_type in ['sms', 'both']:
            sms_success = send_sms_notification(user.phone, message)
            success = success or sms_success

        if success:
            notification.is_sent = True
            notification.sent_at = timezone.now()
            notification.save()

def send_appointment_reminders():
    """Send reminders for tomorrow's confirmed appointments"""
    from .models import Appointment, Notification

    tomorrow = timezone.now().date() + timedelta(days=1)

    appointments = Appointment.objects.filter(
        appointment_date=tomorrow,
        status='confirmed'
    ).select_related('patient', 'provider__user')

    for appointment in appointments:
        already_sent = Notification.objects.filter(
            appointment=appointment,
            message__icontains='Reminder',
            is_sent=True
        ).exists()

        if not already_sent:
            message = f"Reminder: You have an appointment with {appointment.provider.user.get_full_name()} tomorrow at {appointment.appointment_time}."
            Notification.objects.create(
                user=appointment.patient,
                appointment=appointment,
                notification_type='both',
                message=message
            )
            send_notification(appointment, 'reminder')

def send_initial_confirmation(appointment):
    """Send confirmation message when appointment is newly booked"""
    from .models import Notification

    user = appointment.patient
    provider = appointment.provider.user
    datetime_str = f"{appointment.appointment_date} at {appointment.appointment_time}"
    method = appointment.notification_method

    message = f"Your appointment with {provider.get_full_name()} has been scheduled for {datetime_str}."

    # Log Notification
    Notification.objects.create(
        user=user,
        appointment=appointment,
        notification_type=method,
        message=message
    )

    send_notification(appointment, 'confirmed')

def validate_appointment_slot(provider, date, time):
    """Validate if a slot is available for a given provider"""
    from .models import Appointment, ProviderAvailability

    existing_appointment = Appointment.objects.filter(
        provider=provider,
        appointment_date=date,
        appointment_time=time,
        status__in=['pending', 'confirmed']
    ).exists()

    if existing_appointment:
        return False, "This time slot is already booked."

    day_of_week = date.weekday()
    availability = ProviderAvailability.objects.filter(
        provider=provider,
        day_of_week=day_of_week,
        is_available=True
    ).first()

    if not availability:
        return False, "Provider is not available on this day."

    if not (availability.start_time <= time <= availability.end_time):
        return False, "Time is outside provider's working hours."

    if availability.break_start and availability.break_end:
        if availability.break_start <= time < availability.break_end:
            return False, "Time is during provider's break."

    return True, "Slot is available."

def generate_appointment_report(start_date, end_date, provider=None):
    """Generate report of all appointments within a time range"""
    from .models import Appointment

    appointments = Appointment.objects.filter(
        appointment_date__range=[start_date, end_date]
    ).select_related('patient', 'provider__user')

    if provider:
        appointments = appointments.filter(provider=provider)

    report = []
    for app in appointments:
        report.append({
            "appointment_id": app.id,
            "patient_name": app.patient.get_full_name(),
            "patient_email": app.patient.email,
            "provider_name": app.provider.user.get_full_name(),
            "appointment_date": app.appointment_date.strftime("%Y-%m-%d"),
            "appointment_time": app.appointment_time.strftime("%H:%M"),
            "status": app.status.title(),
            "created_at": app.created_at.strftime("%Y-%m-%d %H:%M"),
        })
    return report

def get_appointment_statistics():
    """Return appointment stats (today, month, status counts)"""
    from .models import Appointment
    from django.db.models import Count  # type: ignore

    today = timezone.now().date()
    this_month = today.replace(day=1)

    return {
        'total_appointments': Appointment.objects.count(),
        'today_appointments': Appointment.objects.filter(appointment_date=today).count(),
        'this_month_appointments': Appointment.objects.filter(appointment_date__gte=this_month).count(),
        'pending_appointments': Appointment.objects.filter(status='pending').count(),
        'confirmed_appointments': Appointment.objects.filter(status='confirmed').count(),
        'completed_appointments': Appointment.objects.filter(status='completed').count(),
        'cancelled_appointments': Appointment.objects.filter(status='cancelled').count(),
    }

def redirect_user_dashboard(user):
    """Redirect user to dashboard based on user_type"""
    if user.user_type == 'admin':
        return redirect('admin_dashboard')
    elif user.user_type in ['doctor', 'nurse']:
        return redirect('provider_dashboard')
    else:
        return redirect('user_dashboard')
