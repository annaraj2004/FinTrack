"""
WSGI config for ExpenseTracker project.
Used by web servers like Gunicorn or Apache mod_wsgi in production.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ExpenseTracker.settings')

application = get_wsgi_application()
