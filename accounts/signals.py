from django.core.mail import send_mail
from django.dispatch import receiver
from django.template.loader import render_to_string
from django.utils import timezone
from .Services import ProfileService, user_Rigetered
from accounts.models import CustomUser
import logging

logger = logging.getLogger('accounts')

# Note: send_new_user_email is called directly in ProfileService.register_new_user()
# via send_new_user_email.delay(user.id) so no signal receiver is needed here

