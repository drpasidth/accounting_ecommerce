from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from accounting.views import tenants_view, login_view, logout_view, home_view
from accounting.package_views import packages_view
from accounting.registration_views import (
    register_trial_view,
    register_google_view,
    google_oauth_callback_view,
    complete_registration_view,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('tenants/', tenants_view, name='tenants'),
    path('packages/', packages_view, name='packages'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/trial/', register_trial_view, name='register_trial'),
    path('register/complete/', complete_registration_view, name='register_complete'),
    path('register/google/callback/', google_oauth_callback_view, name='google_oauth_callback'),
    path('register/google/', register_google_view, name='register_google'),
    path('', home_view, name='home'),
    path('', include('accounting.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
