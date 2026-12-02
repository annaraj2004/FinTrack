"""
Django Settings for Expense Tracker Project
============================================

Before running the project:
1. Set your MySQL password in the DATABASES section below.
2. Change SECRET_KEY to a unique value before deploying.
3. Set DEBUG = False in production.
"""

import os
from pathlib import Path

# ------------------------------------------------------------------
# Base directory – the root folder of the entire project
# ------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------------
# SECURITY SETTINGS
# ------------------------------------------------------------------

# IMPORTANT: Change this secret key before deploying to production!
# Never share this key publicly. Never commit a real secret key to GitHub.
SECRET_KEY = 'django-insecure-expense-tracker-change-this-in-production-xyz123abc456'

# DEBUG = True means Django shows detailed error pages.
# Set to False in production.
DEBUG = True

# Allow requests from localhost during development.
ALLOWED_HOSTS = ['localhost', '127.0.0.1']


# ------------------------------------------------------------------
# INSTALLED APPLICATIONS
# ------------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',         # Django admin panel
    'django.contrib.auth',          # Built-in authentication
    'django.contrib.contenttypes',  # Content type framework
    'django.contrib.sessions',      # Session management
    'django.contrib.messages',      # Flash messages
    'django.contrib.staticfiles',   # Static file serving
    'Tracker',                      # Our expense tracker application
]


# ------------------------------------------------------------------
# MIDDLEWARE
# ------------------------------------------------------------------
# Middleware processes every request before it reaches views.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',       # CSRF protection
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# ------------------------------------------------------------------
# URL CONFIGURATION
# ------------------------------------------------------------------
ROOT_URLCONF = 'ExpenseTracker.urls'


# ------------------------------------------------------------------
# TEMPLATE CONFIGURATION
# ------------------------------------------------------------------
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # Look for templates in the project-level 'templates' directory
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,  # Also look inside each app's templates folder
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


# ------------------------------------------------------------------
# WSGI APPLICATION
# ------------------------------------------------------------------
WSGI_APPLICATION = 'ExpenseTracker.wsgi.application'


# ------------------------------------------------------------------
# DATABASE CONFIGURATION – MySQL
# ------------------------------------------------------------------
# STEP 1: Create the database in MySQL:
#   CREATE DATABASE expense_tracker CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
#
# STEP 2: Replace 'YOUR_MYSQL_PASSWORD' below with your actual MySQL password.
# STEP 3: If your MySQL user is not 'root', update 'USER' accordingly.
# STEP 4: If MySQL runs on a different port, update 'PORT'.
#
# NEVER commit your real password to GitHub. Add settings.py to .gitignore
# or use environment variables in production.

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',   # MySQL database backend
        'NAME': 'expense_tracker',               # Database name
        'USER': 'root',                          # MySQL username
        'PASSWORD': '1234',       # <-- CHANGE THIS to your MySQL password
        'HOST': '127.0.0.1',                     # Use explicit IPv4 (not 'localhost')
        'PORT': '3306',                          # MySQL default port
        'OPTIONS': {
            'charset': 'utf8mb4',
            # Named pipe for Windows local connection (bypasses TCP socket issues)
            'unix_socket': '',
        },
    }
}


# ------------------------------------------------------------------
# PASSWORD VALIDATION
# ------------------------------------------------------------------
# Django validates passwords against these rules during registration.
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 8},
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# ------------------------------------------------------------------
# INTERNATIONALIZATION
# ------------------------------------------------------------------
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'   # Change to your local timezone if needed
USE_I18N = True
USE_TZ = True               # Store datetimes in UTC in the database


# ------------------------------------------------------------------
# STATIC FILES (CSS, JavaScript, Images)
# ------------------------------------------------------------------
# URL prefix for static files
STATIC_URL = '/static/'

# Tell Django where to find static files during development
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# When you run 'collectstatic', files are copied here
STATIC_ROOT = BASE_DIR / 'staticfiles'

# ------------------------------------------------------------------
# MEDIA FILES (User-uploaded files, e.g. receipts)
# ------------------------------------------------------------------
# URL prefix for user-uploaded media files
MEDIA_URL = '/media/'

# Directory where uploaded files are stored on disk
MEDIA_ROOT = BASE_DIR / 'media'


# ------------------------------------------------------------------
# DEFAULT PRIMARY KEY FIELD TYPE
# ------------------------------------------------------------------
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ------------------------------------------------------------------
# AUTHENTICATION REDIRECTS
# ------------------------------------------------------------------
# Redirect to dashboard after successful login
LOGIN_REDIRECT_URL = '/dashboard/'
# Redirect to login page when @login_required is triggered
LOGIN_URL = '/login/'
# Redirect to login page after logout
LOGOUT_REDIRECT_URL = '/login/'


# ------------------------------------------------------------------
# MESSAGES FRAMEWORK
# ------------------------------------------------------------------
# Django messages are used to show success/error notifications.
from django.contrib.messages import constants as messages

MESSAGE_TAGS = {
    messages.DEBUG: 'debug',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'error',
}
