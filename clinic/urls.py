from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'clinic'

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', auth_views.LoginView.as_view(template_name='clinic/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('doctors/', views.DoctorListView.as_view(), name='doctor_list'),
    path('doctors/<int:pk>/schedule/', views.doctor_schedule, name='doctor_schedule'),
    path('book/<int:doctor_id>/', views.book_appointment, name='book_appointment'),
    path('my-appointments/', views.my_appointments, name='my_appointments'),
    path('cancel/<int:appointment_id>/', views.cancel_appointment, name='cancel_appointment'),
    path('complete/<int:appointment_id>/', views.complete_appointment, name='complete_appointment'),
    path('api/time-slots/<int:doctor_id>/', views.get_time_slots, name='get_time_slots'),
    path('api/available-dates/<int:doctor_id>/', views.get_available_dates, name='get_available_dates'),

]
