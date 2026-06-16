from .base import *

# --- Debug ---
DEBUG = True

# --- Hosts ---
ALLOWED_HOSTS = ['*']
CORS_ALLOW_ALL_ORIGINS = True

# --- Email: print to console in dev, no real SMTP needed ---
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'fake_smtp'
EMAIL_PORT = 1025
