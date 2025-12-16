from django.shortcuts import redirect
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from users import views as user_views
from video_app import views as video_views

def redirect_to_video_dashboard(request):
    return redirect('home')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', video_views.dashboard, name='home'),
    path('dashboard/', redirect_to_video_dashboard, name='dashboard'),
    
    # Authentication URLs - include users app URLs
    path('accounts/', include('users.urls')),
    path('video/', include('video_app.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)