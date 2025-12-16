from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
import random
from .forms import CustomUserCreationForm, PhoneLoginForm, PhoneOTPForm, EmailOTPForm
from .models import CustomUser, PhoneOTP, EmailOTP

from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse
import random
import logging
from .forms import CustomUserCreationForm, PhoneLoginForm, PhoneOTPForm, EmailOTPForm
from .models import CustomUser, PhoneOTP, EmailOTP

logger = logging.getLogger(__name__)

def send_otp_email(email, otp):
    """Send OTP email to user"""
    try:
        subject = f'Your OTP for {settings.SITE_NAME}'
        message = f'''
        Hello,

        Your OTP for email verification is: {otp}

        This OTP will expire in 10 minutes.

        If you didn't request this, please ignore this email.

        Best regards,
        {settings.SITE_NAME} Team
        '''
        
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        logger.error(f"Failed to send OTP email to {email}: {str(e)}")
        return False

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_email_verified = False
            user.save()
            
            # Generate and send email OTP
            otp = str(random.randint(100000, 999999))
            EmailOTP.objects.create(email=user.email, otp=otp)
            
            # Send actual email
            if send_otp_email(user.email, otp):
                messages.info(request, 'OTP sent to your email address. Please check your inbox.')
            else:
                messages.error(request, 'Failed to send OTP email. Please try again.')
                return render(request, 'users/register.html', {'form': form})
            
            request.session['email_for_verification'] = user.email
            return redirect('verify_email')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'users/register.html', {'form': form})

def verify_email(request):
    email = request.session.get('email_for_verification')
    
    if not email:
        messages.error(request, 'Session expired. Please register again.')
        return redirect('signup')
    
    if request.method == 'POST':
        form = EmailOTPForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data['otp']
            
            try:
                # Get the latest OTP for this email (within last 10 minutes)
                from django.utils import timezone
                from datetime import timedelta
                
                ten_minutes_ago = timezone.now() - timedelta(minutes=10)
                email_otp = EmailOTP.objects.filter(
                    email=email, 
                    is_verified=False,
                    created_at__gte=ten_minutes_ago
                ).latest('created_at')
                
                if email_otp.otp == otp:
                    email_otp.is_verified = True
                    email_otp.save()
                    
                    user = CustomUser.objects.get(email=email)
                    user.is_email_verified = True
                    user.save()
                    
                    login(request, user)
                    messages.success(request, 'Email verified successfully!')
                    return redirect('home')
                else:
                    messages.error(request, 'Invalid OTP. Please try again.')
            except EmailOTP.DoesNotExist:
                messages.error(request, 'OTP expired or not found. Please request a new one.')
    else:
        form = EmailOTPForm()
    
    return render(request, 'users/verify_email.html', {
        'form': form,
        'email': email
    })

def resend_email_otp(request):
    email = request.session.get('email_for_verification')
    if not email:
        messages.error(request, 'Session expired. Please register again.')
        return redirect('signup')
    
    # Generate new OTP
    otp = str(random.randint(100000, 999999))
    EmailOTP.objects.create(email=email, otp=otp)
    
    # Send actual email
    if send_otp_email(email, otp):
        messages.info(request, 'New OTP sent to your email address.')
    else:
        messages.error(request, 'Failed to send OTP email. Please try again.')
    
    return redirect('verify_email')

# ... keep the phone-related functions the same for now ...

def phone_login(request):
    if request.method == 'POST':
        form = PhoneLoginForm(request.POST)
        if form.is_valid():
            phone_number = form.cleaned_data['phone_number']
            
            # Generate OTP
            otp = str(random.randint(100000, 999999))
            PhoneOTP.objects.create(phone_number=phone_number, otp=otp)
            
            # In production, integrate with SMS service like Twilio
            print(f"OTP for {phone_number}: {otp}")  # Remove in production
            
            request.session['phone_for_verification'] = phone_number
            messages.info(request, 'OTP sent to your phone number.')
            return redirect('verify_phone')
    else:
        form = PhoneLoginForm()
    
    return render(request, 'users/phone_login.html', {'form': form})

def verify_phone(request):
    if request.method == 'POST':
        form = PhoneOTPForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data['otp']
            phone_number = request.session.get('phone_for_verification')
            
            if not phone_number:
                messages.error(request, 'Session expired. Please try again.')
                return redirect('phone_login')
            
            try:
                phone_otp = PhoneOTP.objects.filter(phone_number=phone_number, is_verified=False).latest('created_at')
                if phone_otp.otp == otp:
                    phone_otp.is_verified = True
                    phone_otp.save()
                    
                    # Find or create user
                    try:
                        user = CustomUser.objects.get(phone_number=phone_number)
                    except CustomUser.DoesNotExist:
                        user = CustomUser.objects.create(
                            email=f"{phone_number}@temp.com",
                            phone_number=phone_number,
                            is_phone_verified=True
                        )
                        user.set_unusable_password()
                        user.save()
                    
                    user.is_phone_verified = True
                    user.save()
                    
                    login(request, user)
                    messages.success(request, 'Phone verified successfully!')
                    return redirect('home')
                else:
                    messages.error(request, 'Invalid OTP. Please try again.')
            except PhoneOTP.DoesNotExist:
                messages.error(request, 'OTP not found or already used.')
    else:
        form = PhoneOTPForm()
    
    return render(request, 'users/verify_phone.html', {'form': form})

def resend_phone_otp(request):
    phone_number = request.session.get('phone_for_verification')
    if not phone_number:
        messages.error(request, 'Session expired. Please try again.')
        return redirect('phone_login')
    
    # Generate new OTP
    otp = str(random.randint(100000, 999999))
    PhoneOTP.objects.create(phone_number=phone_number, otp=otp)
    
    # In production, integrate with SMS service like Twilio
    print(f"New OTP for {phone_number}: {otp}")  # Remove in production
    
    messages.info(request, 'New OTP sent to your phone number.')
    return redirect('verify_phone')

@login_required
def complete_profile(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        
        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']
        
        user.save()
        messages.success(request, 'Profile completed successfully!')
        return redirect('home')
    
    return render(request, 'users/complete_profile.html')

@login_required
def profile(request):
    return render(request, 'users/profile.html')