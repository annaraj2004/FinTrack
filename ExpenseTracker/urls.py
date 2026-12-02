"""
Root URL Configuration for Expense Tracker
==========================================

This file maps the top-level URL patterns to either:
- The Django admin site
- The Tracker application URLs

Request flow:
  Browser → manage.py runserver → Django URL resolver → This file → Tracker/urls.py → View function
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django built-in admin panel
    path('admin/', admin.site.urls),

    # Include all URLs from the Tracker application.
    # The empty string '' means Tracker URLs are mounted at the root (/).
    path('', include('Tracker.urls')),
]

# Serve static files (CSS, JS, images) during development (DEBUG=True)
# Django dev server does NOT serve static files unless this is added.
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    # Serve user-uploaded media files (receipts, etc.) during development
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

