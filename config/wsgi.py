"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    os.environ.get('DJANGO_SETTINGS_MODULE', 'config.setting.production'),
)

# Initialize Django first
application = get_wsgi_application()

# Then import and initialize Celery to ensure it's set up with the same Django instance
from .celery import app as celery_app  # noqa
