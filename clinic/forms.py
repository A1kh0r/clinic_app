from django import forms
from .models import Appointment
from datetime import date


class AppointmentBookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['date', 'time']
        widgets = {
            'date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'min': date.today().isoformat(),
            }),
            'time': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        available_slots = kwargs.pop('available_slots', [])
        super().__init__(*args, **kwargs)

        if available_slots:
            self.fields['time'].widget = forms.Select(
                choices=[(slot, slot.strftime('%H:%M')) for slot in available_slots],
                attrs={'class': 'form-control'}
            )
        else:
            self.fields['time'].widget.attrs['disabled'] = True
