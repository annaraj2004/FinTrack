"""
App Configuration for the Tracker Application
==============================================

Django uses AppConfig to store metadata about an application.
The 'name' must match the directory name of the app.
"""

from django.apps import AppConfig


class TrackerConfig(AppConfig):
    """Configuration class for the Tracker application."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'Tracker'
    verbose_name = 'Expense Tracker'  # Human-readable name shown in admin
