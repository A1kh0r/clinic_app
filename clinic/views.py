from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages
from django.http import JsonResponse
from datetime import date, datetime, timedelta
from .forms import AppointmentBookingForm
from .models import Doctor, WorkSchedule, Appointment, Patient


def home(request):
    return render(request, 'clinic/home.html')


class DoctorListView(ListView):
    model = Doctor
    template_name = 'clinic/doctor_list.html'
    context_object_name = 'doctors'


def doctor_schedule(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    schedules = WorkSchedule.objects.filter(doctor=doctor)
    return render(request, 'clinic/doctor_schedule.html', {
        'doctor': doctor,
        'schedules': schedules
    })


def get_available_slots(doctor, date):
    weekday = date.weekday()
    schedule = WorkSchedule.objects.filter(doctor=doctor, weekday=weekday).first()

    if not schedule:
        return []

    slots = []
    current_time = datetime.combine(date, schedule.start_time)
    end_time = datetime.combine(date, schedule.end_time)

    while current_time < end_time:
        slots.append(current_time.time())
        current_time += timedelta(minutes=schedule.slot_duration)

    booked = Appointment.objects.filter(
        doctor=doctor,
        date=date,
        status='scheduled'
    ).values_list('time', flat=True)

    available = [slot for slot in slots if slot not in booked]
    return available


def get_available_dates(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    days_ahead = 60  # смотрим на 2 месяца вперёд

    today = date.today()
    available_dates = []

    for i in range(days_ahead):
        check_date = today + timedelta(days=i)
        weekday = check_date.weekday()

        # Проверяем, есть ли расписание на этот день недели
        schedule = WorkSchedule.objects.filter(doctor=doctor, weekday=weekday).first()

        if schedule:
            # Проверяем, есть ли хотя бы один свободный слот
            slots = get_available_slots(doctor, check_date)
            if slots:
                available_dates.append(check_date.isoformat())

    return JsonResponse({'available_dates': available_dates})


@login_required
def book_appointment(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    available_slots = []

    if request.method == 'POST':
        selected_date = request.POST.get('date')
        if selected_date:
            selected_date = datetime.strptime(selected_date, '%Y-%m-%d').date()
            available_slots = get_available_slots(doctor, selected_date)

        form = AppointmentBookingForm(request.POST, available_slots=available_slots)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.doctor = doctor
            appointment.patient = request.user.patient
            appointment.save()
            messages.success(request, 'Вы успешно записались на прием!')
            return redirect('clinic:my_appointments')
    else:
        form = AppointmentBookingForm()

    return render(request, 'clinic/book_appointment.html', {
        'form': form,
        'doctor': doctor,
        'available_slots': available_slots
    })


@login_required
def get_time_slots(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    date_str = request.GET.get('date')

    if date_str:
        selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        slots = get_available_slots(doctor, selected_date)
        return JsonResponse({
            'slots': [{'value': slot.strftime('%H:%M:%S'), 'label': slot.strftime('%H:%M')} for slot in slots]
        })

    return JsonResponse({'slots': []})


@login_required
def my_appointments(request):
    # Проверяем, является ли пользователь пациентом
    try:
        patient = request.user.patient
        appointments = Appointment.objects.filter(
            patient=patient
        ).order_by('-date', '-time')
        user_role = 'patient'
    except Patient.DoesNotExist:
        # Проверяем, является ли пользователь врачом
        try:
            doctor = request.user.doctor
            appointments = Appointment.objects.filter(
                doctor=doctor
            ).order_by('-date', '-time')
            user_role = 'doctor'
        except Doctor.DoesNotExist:
            # Пользователь не является ни пациентом, ни врачом
            appointments = []
            user_role = None

    return render(request, 'clinic/my_appointments.html', {
        'appointments': appointments,
        'user_role': user_role
    })


@login_required
def complete_appointment(request, appointment_id):
    try:
        doctor = request.user.doctor
        appointment = get_object_or_404(Appointment, pk=appointment_id, doctor=doctor)
        if request.method == 'POST' and appointment.status == 'scheduled':
            appointment.status = 'completed'
            appointment.save()
            messages.success(request, 'Прием отмечен как завершенный')
    except Doctor.DoesNotExist:
        messages.error(request, 'У вас нет прав для этого действия')

    return redirect('clinic:my_appointments')


@login_required
def cancel_appointment(request, appointment_id):
    appointment = None

    try:
        patient = request.user.patient
        appointment = get_object_or_404(Appointment, pk=appointment_id, patient=patient)
    except Patient.DoesNotExist:
        pass

    if not appointment:
        try:
            doctor = request.user.doctor
            appointment = get_object_or_404(Appointment, pk=appointment_id, doctor=doctor)
        except Doctor.DoesNotExist:
            messages.error(request, 'Запись не найдена')
            return redirect('clinic:my_appointments')

    if request.method == 'POST' and appointment.status == 'scheduled':
        appointment.status = 'cancelled'
        appointment.save()
        messages.success(request, 'Запись отменена')

    return redirect('clinic:my_appointments')
