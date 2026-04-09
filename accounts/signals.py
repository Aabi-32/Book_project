from django.core.mail import send_mail
from django.dispatch import receiver
from django.template.loader import render_to_string
from django.utils import timezone
from .Services import ProfileService, user_Rigetered
from accounts.models import CustomUser

@receiver(user_Rigetered, sender=ProfileService)
def new_user_signal(sender, user, **kwargs):
    """
    Signal handler for new user registration.
    Sends a welcome email with HTML content.
    """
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
        print(f"Error sending welcome email to {user.email}: {str(e)}")
