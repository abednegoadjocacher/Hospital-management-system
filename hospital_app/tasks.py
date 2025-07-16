from celery import shared_task  #type: ignore
from .utils import send_appointment_reminders

@shared_task
def run_daily_reminders():
    send_appointment_reminders()


