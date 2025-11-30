from django.contrib.auth.models import User
from django.db import models


class Specialty(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialty = models.ForeignKey(Specialty, on_delete=models.PROTECT)
    room = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.specialty})"


class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    policy_number = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.user.get_full_name()


class WorkSchedule(models.Model):
    WEEKDAY_CHOICES = [
        (0, 'Понедельник'),
        (1, 'Вторник'),
        (2, 'Среда'),
        (3, 'Четверг'),
        (4, 'Пятница'),
        (5, 'Суббота'),
        (6, 'Воскресенье'),
    ]

    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="schedules")
    weekday = models.IntegerField(choices=WEEKDAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_duration = models.PositiveIntegerField(default=15)

    class Meta:
        unique_together = ("doctor", "weekday", "start_time", "end_time")

    def get_weekday_display(self):
        return dict(self.WEEKDAY_CHOICES).get(self.weekday)


class Appointment(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT, related_name="appointments")
    patient = models.ForeignKey(Patient, on_delete=models.PROTECT, related_name="appointments")
    date = models.DateField()
    time = models.TimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ("scheduled", "Запланирован"),
            ("completed", "Завершен"),
            ("cancelled", "Отменен"),
        ],
        default="scheduled",
    )

    class Meta:
        unique_together = ("doctor", "date", "time")
