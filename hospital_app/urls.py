from django.contrib.auth.views import LogoutView  # type: ignore
from django.urls import path  # type: ignore
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Authentication
    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', LogoutView.as_view(next_page='home'), name='logout'),

    # Dashboards
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/user/', views.user_dashboard, name='user_dashboard'),
    path('dashboard/provider/', views.provider_dashboard, name='provider_dashboard'),

    # Appointments
    path('appointments/book/', views.book_appointment, name='book_appointment'),
    path('appointments/confirm/<int:appointment_id>/', views.confirm_appointment, name='confirm_appointment'),
    path('appointments/cancel/<int:appointment_id>/', views.cancel_appointment, name='cancel_appointment'),
    path('appointments/complete/<int:appointment_id>/', views.complete_appointment, name='complete_appointment'),
    path('appointments/available-slots/', views.get_available_slots, name='get_available_slots'),
    path('logout/', views.logout_user, name='logout'),
    path('admin/assign-provider/', views.assign_provider_role, name='assign_provider'),


    # ✅ Additional appointment-related URLs (OPTIONAL for future use)
    # path('appointments/reminders/', views.send_appointment_reminders, name='send_appointment_reminders'),  # could be cron-triggered
    # path('appointments/statistics/', views.get_appointment_statistics, name='get_appointment_statistics'),
    # path('appointments/report/', views.generate_appointment_report, name='generate_appointment_report'),
]
