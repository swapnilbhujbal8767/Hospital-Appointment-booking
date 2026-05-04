from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Doctor(models.Model):
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100, blank=True)
    is_available = models.BooleanField(default=True)
    avg_consultation_time = models.IntegerField(default=15)  # in minutes

    def __str__(self):
        return f"{self.name} - {self.department}"

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    token_number = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('doctor', 'date', 'token_number')

    def __str__(self):
        return f"Appointment {self.token_number} - {self.user.username} with {self.doctor.name}"

class Queue(models.Model):
    doctor = models.OneToOneField(Doctor, on_delete=models.CASCADE)
    current_token = models.IntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Queue for {self.doctor.name} - Current Token: {self.current_token}"
