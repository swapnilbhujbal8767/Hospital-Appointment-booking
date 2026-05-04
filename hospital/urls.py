from django.urls import path
from . import views

app_name = 'hospital'

urlpatterns = [
    path('home/', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('admin-login/', views.admin_login_view, name='admin_login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('book-appointment/', views.book_appointment, name='book_appointment'),
    path('token-display/', views.token_display, name='token_display'),
    path('queue-status/', views.queue_status, name='queue_status'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('update-token/<int:doctor_id>/', views.update_token, name='update_token'),
    path('update-appointment-status/<int:appointment_id>/', views.update_appointment_status, name='update_appointment_status'),
]