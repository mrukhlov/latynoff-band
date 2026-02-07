from django.conf import settings
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from apps.core import views as core_views

urlpatterns = [
    # Admin
    path(settings.ADMIN_URL if hasattr(settings, 'ADMIN_URL') else 'admin/', admin.site.urls),
    
    # Health checks
    path('health/', core_views.health_check, name='health_check'),
    path('health/readiness/', core_views.readiness_check, name='readiness_check'),
    path('health/liveness/', core_views.liveness_check, name='liveness_check'),
    
    # Authentication
    path('accounts/', include('allauth.urls')),
    
    # App URLs
    path('', include('pages.urls')),
]

# Debug toolbar (только в development)
if settings.DEBUG:
    import debug_toolbar
    urlpatterns = [
        path('__debug__/', include(debug_toolbar.urls)),
    ] + urlpatterns

if settings.DEBUG:
    import debug_toolbar
    urlpatterns = [
        path('__debug__/', include(debug_toolbar.urls)),
] + urlpatterns
