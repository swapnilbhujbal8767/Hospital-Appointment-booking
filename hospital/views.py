from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from datetime import date, time
from django.db import models
from .models import Doctor, Appointment, Queue
from .forms import RegisterForm, AppointmentForm

def home(request):
    # Redirect admins to admin panel
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('hospital:admin_panel')
    
    doctors = Doctor.objects.filter(is_available=True)
    queues = Queue.objects.all()
    context = {
        'doctors': doctors,
        'queues': queues,
    }
    return render(request, 'hospital/home.html', context)

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('hospital:dashboard')
    else:
        form = RegisterForm()
    return render(request, 'hospital/register.html', {'form': form})

def login_view(request):
    next_url = request.GET.get('next') or request.POST.get('next')
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect(next_url or 'hospital:dashboard')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'hospital/login.html')


def admin_login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('hospital:admin_panel')

    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('hospital:admin_panel')
        elif user is not None:
            messages.error(request, 'You do not have admin access.')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'hospital/admin_login.html')


def logout_view(request):
    logout(request)
    return redirect('hospital:home')

@login_required
def dashboard(request):
    upcoming_appointments = Appointment.objects.filter(
        user=request.user,
        date__gte=date.today(),
        status__in=['pending', 'confirmed']
    ).order_by('date', 'time')
    
    context = {
        'upcoming_appointments': upcoming_appointments,
    }
    return render(request, 'hospital/dashboard.html', context)

@login_required
@user_passes_test(lambda u: not u.is_staff, login_url='hospital:admin_panel')
def book_appointment(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.user = request.user
            
            # Generate token number
            doctor = appointment.doctor
            today = appointment.date
            last_token = Appointment.objects.filter(
                doctor=doctor,
                date=today
            ).aggregate(max_token=models.Max('token_number'))['max_token'] or 0
            appointment.token_number = last_token + 1
            
            appointment.save()
            messages.success(request, f'Appointment booked! Your token number is {appointment.token_number}')
            return redirect('hospital:token_display')
    else:
        form = AppointmentForm()
    return render(request, 'hospital/book_appointment.html', {'form': form})

@login_required
def token_display(request):
    # Show the latest appointment for the user
    appointment = Appointment.objects.filter(user=request.user).order_by('-created_at').first()
    if appointment:
        queue, created = Queue.objects.get_or_create(doctor=appointment.doctor)
        patients_ahead = Appointment.objects.filter(
            doctor=appointment.doctor,
            date=appointment.date,
            token_number__lt=appointment.token_number,
            status__in=['pending', 'confirmed']
        ).count()
        estimated_wait = patients_ahead * appointment.doctor.avg_consultation_time
        context = {
            'appointment': appointment,
            'current_token': queue.current_token,
            'patients_ahead': patients_ahead,
            'estimated_wait': estimated_wait,
        }
    else:
        context = {}
    return render(request, 'hospital/token_display.html', context)

@login_required
def queue_status(request):
    queues = Queue.objects.all()
    appointments = []
    for queue in queues:
        user_appointment = Appointment.objects.filter(
            user=request.user,
            doctor=queue.doctor,
            date__gte=date.today(),
            status__in=['pending', 'confirmed']
        ).order_by('date', 'time').first()
        if user_appointment:
            patients_ahead = Appointment.objects.filter(
                doctor=queue.doctor,
                date=user_appointment.date,
                token_number__lt=user_appointment.token_number,
                status__in=['pending', 'confirmed']
            ).count()
            estimated_wait = patients_ahead * queue.doctor.avg_consultation_time
            appointments.append({
                'appointment': user_appointment,
                'current_token': queue.current_token,
                'patients_ahead': patients_ahead,
                'estimated_wait': estimated_wait,
            })
    context = {
        'appointments': appointments,
    }
    return render(request, 'hospital/queue_status.html', context)

@user_passes_test(lambda u: u.is_staff, login_url='hospital:admin_login')
def admin_panel(request):
    doctors = Doctor.objects.all()
    appointments = Appointment.objects.all().order_by('-date', '-time')
    queues = Queue.objects.all()
    
    # Add queue to doctors for template
    for doctor in doctors:
        doctor.queue = queues.filter(doctor=doctor).first()
    
    context = {
        'doctors': doctors,
        'appointments': appointments,
        'queues': queues,
        'status_choices': Appointment.STATUS_CHOICES,
    }
    return render(request, 'hospital/admin_panel.html', context)

@user_passes_test(lambda u: u.is_staff, login_url='hospital:admin_login')
def update_token(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    queue, created = Queue.objects.get_or_create(doctor=doctor)
    if request.method == 'POST':
        new_token = int(request.POST.get('current_token', 0))
        queue.current_token = new_token
        queue.save()
        messages.success(request, f'Updated current token for {doctor.name} to {new_token}')
    return redirect('hospital:admin_panel')

@user_passes_test(lambda u: u.is_staff, login_url='hospital:admin_login')
def update_appointment_status(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Appointment.STATUS_CHOICES):
            appointment.status = new_status
            appointment.save()
            messages.success(request, f'Appointment status updated to {appointment.get_status_display()}')
        else:
            messages.error(request, 'Invalid appointment status selected.')
    return redirect('hospital:admin_panel')
