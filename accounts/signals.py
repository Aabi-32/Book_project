from django.core.mail import send_mail
from django.dispatch import receiver
from django.template.loader import render_to_string
from django.utils import timezone
from .Services import ProfileService, user_Rigetered
from accounts.models import CustomUser

