from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Appointment, Doctor
import datetime
import re

AM_PM_CHOICES = [
    ('AM', 'AM'),
    ('PM', 'PM'),
]

class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
        })
    )

    class Meta:
        model = User
        fields = ['username']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.help_text = None
            if field_name == 'password1':
                field.label = 'Password'
                field.widget.attrs.update({
                    'class': 'form-control',
                    'placeholder': 'Password',
                })
            else:
                label_text = field.label or ''
                field.widget.attrs.update({
                    'class': 'form-control',
                    'placeholder': label_text,
                })
                field.label = label_text.capitalize() if label_text else ''

class AppointmentForm(forms.ModelForm):
    time = forms.CharField(
        label='Time',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'hh:mm',
            'autocomplete': 'off',
        })
    )
    ampm = forms.ChoiceField(
        label='AM/PM',
        choices=AM_PM_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        initial='AM'
    )

    class Meta:
        model = Appointment
        fields = ['doctor', 'date', 'time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doctor'].queryset = Doctor.objects.filter(is_available=True)
        self.fields['doctor'].widget.attrs.update({'class': 'form-select'})
        self.fields['date'].widget.attrs.update({'class': 'form-control'})
        self.fields['time'].widget.attrs.update({'class': 'form-control', 'placeholder': 'hh:mm'})
        self.fields['ampm'].widget.attrs.update({'class': 'form-select'})

    def clean(self):
        cleaned_data = super().clean()
        time_value = cleaned_data.get('time')
        ampm = cleaned_data.get('ampm')

        if not time_value:
            self.add_error('time', 'Enter a time in hh:mm format.')
            return cleaned_data

        if not ampm:
            self.add_error('ampm', 'Select AM or PM.')
            return cleaned_data

        time_value = str(time_value).strip()
        match = re.match(r'^(\d{1,2}):(\d{2})$', time_value)
        if not match:
            self.add_error('time', 'Enter time as hh:mm.')
            return cleaned_data

        hour = int(match.group(1))
        minute = int(match.group(2))
        if hour < 1 or hour > 12:
            self.add_error('time', 'Hour must be between 1 and 12.')
            return cleaned_data
        if minute < 0 or minute > 59:
            self.add_error('time', 'Minutes must be between 00 and 59.')
            return cleaned_data

        if ampm == 'PM' and hour != 12:
            hour += 12
        if ampm == 'AM' and hour == 12:
            hour = 0

        cleaned_data['time'] = datetime.time(hour, minute)
        return cleaned_data