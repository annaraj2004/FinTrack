#!/usr/bin/env python
"""
Django's command-line utility for administrative tasks.
Run this script to execute management commands like:
  python manage.py runserver
  python manage.py migrate
  python manage.py createsuperuser
"""

import os
import sys


def main():
    """Run administrative tasks."""
    # Tell Django which settings module to use
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ExpenseTracker.settings')

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
