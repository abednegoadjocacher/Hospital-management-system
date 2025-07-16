# hospital_mgmt/celery.py
import os
from celery import Celery
from celery.schedules import crontab  #type: ignore
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HospitalMS.settings')

app = Celery('HospitalMS')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Add beat schedule here
app.conf.beat_schedule = {
    'send-daily-appointment-reminders': {
        'task': 'hospital_app.tasks.run_daily_reminders',
        'schedule': crontab(hour=7, minute=0),  # Runs every day at 7:00 AM
    },
}
