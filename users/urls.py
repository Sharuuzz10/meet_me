from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('signup/', views.register, name='signup'),
    path('verify-email/', views.verify_email, name='verify_email'),
    path('resend-email-otp/', views.resend_email_otp, name='resend_email_otp'),
    path('phone-login/', views.phone_login, name='phone_login'),
    path('verify-phone/', views.verify_phone, name='verify_phone'),
    path('resend-phone-otp/', views.resend_phone_otp, name='resend_phone_otp'),
    path('complete-profile/', views.complete_profile, name='complete_profile'),
    path('profile/', views.profile, name='profile'),
    
    # Authentication URLs
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]