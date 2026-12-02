"""
ASGI config for ExpenseTracker project.
Used by async-capable web servers in production.
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ExpenseTracker.settings')

application = get_asgi_application()
