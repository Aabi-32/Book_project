from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone
import logging

logger = logging.getLogger('celery.tasks')

@shared_task
def send_new_user_email(user):
    
    try:
        # Create context for email template
        context = {
            'user': user,
            'membership_date': timezone.now().strftime('%B %d, %Y'),
        }
        
        # Render HTML email template
        html_message = render_to_string('emails/welcome_email.html', context)
        
        # Send email with HTML content
        send_mail(
            subject='Welcome to BookPrj Library',
            message='Welcome to BookPrj Library! Your account has been created successfully.',
            from_email='admin@djan.com',
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False
        )
    except Exception as e:
        logger.error(f"Error sending welcome email to {user.email}: {str(e)}")
        
    