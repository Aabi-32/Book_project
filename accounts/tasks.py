from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone
from django.contrib.auth import get_user_model
import logging

logger = logging.getLogger('celery.tasks')

@shared_task
def send_new_user_email(user_id):
    User = get_user_model()
    logger.info(f"[TASK STARTED] send_new_user_email with user_id={user_id}")
    try:
        user = User.objects.get(pk=user_id)
        context = {
            'user': user,
            'membership_date': timezone.now().strftime('%B %d, %Y'),
        }
        html_message = render_to_string('emails/welcome_email.html', context)
        send_mail(
            subject='Welcome to BookPrj Library',
            message='Welcome to BookPrj Library! Your account has been created successfully.',
            from_email=None,  # uses DEFAULT_FROM_EMAIL from settings
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False
        )
        logger.info(f"[TASK SUCCESS] send_new_user_email sent to {user.email}")
    except User.DoesNotExist:
        logger.error(f"[TASK ERROR] User with id {user_id} does not exist")
    except Exception as e:
        logger.error(f"[TASK ERROR] Error sending welcome email to user_id {user_id}: {str(e)}", exc_info=True)
