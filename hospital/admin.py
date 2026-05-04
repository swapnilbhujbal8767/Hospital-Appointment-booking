from django.contrib import admin
from .models import Doctor, Appointment, Queue

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'specialization', 'is_available', 'avg_consultation_time')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'doctor', 'date', 'time', 'token_number', 'status')
    list_filter = ('status', 'date', 'doctor')
    search_fields = ('user__username', 'doctor__name')

@admin.register(Queue)
class QueueAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'current_token', 'last_updated')
