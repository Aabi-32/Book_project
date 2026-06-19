from celery import shared_task
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
import logging

logger = logging.getLogger('celery.tasks')


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_borrowed_book_email(user_id, book_id, borrow_record_id, **kwargs):
    from .models import Book, BorrowRecord
    User = get_user_model()
    logger.info(f"[TASK STARTED] send_borrowed_book_email user_id={user_id}, book_id={book_id}, borrow_record_id={borrow_record_id}")
    try:
        user = User.objects.get(pk=user_id)
        book = Book.objects.get(pk=book_id)
        borrow_record = BorrowRecord.objects.get(pk=borrow_record_id)
        context = {
            "user": user,
            "book": book,
            "due_date": borrow_record.due_date,
        }
        html_message = render_to_string('emails/book_borrowed.html', context)
        send_mail(
            subject='Borrow Confirmed',
            message=f'You borrowed "{book.title}". Due date: {borrow_record.due_date}.',
            from_email=None,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"[TASK SUCCESS] send_borrowed_book_email sent to {user.email}")
    except Exception as e:
        logger.error(f"[TASK ERROR] Error sending Borrow Confirmation Email: {str(e)}", exc_info=True)
        raise


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_returned_book_email(user_id, borrow_record_id, book_id, **kwargs):
    from .models import Book, BorrowRecord
    User = get_user_model()
    logger.info(f"[TASK STARTED] send_returned_book_email user_id={user_id}, book_id={book_id}, borrow_record_id={borrow_record_id}")
    try:
        user = User.objects.get(pk=user_id)
        book = Book.objects.get(pk=book_id)
        borrow_record = BorrowRecord.objects.get(pk=borrow_record_id)
        context = {
            "user": user,
            "book": book,
        }
        html_message = render_to_string('emails/book_returned.html', context)
        send_mail(
            subject='Return Confirmed',
            message=f'Thank you for returning "{book.title}".',
            from_email=None,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"[TASK SUCCESS] send_returned_book_email sent to {user.email}")
    except Exception as e:
        logger.error(f"[TASK ERROR] Error sending Return Confirmation email: {str(e)}", exc_info=True)
        raise


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_extended_borrow_email(user_id, borrow_record_id, book_id, **kwargs):
    from .models import Book, BorrowRecord
    User = get_user_model()
    logger.info(f"[TASK STARTED] send_extended_borrow_email user_id={user_id}, book_id={book_id}, borrow_record_id={borrow_record_id}")
    try:
        user = User.objects.get(pk=user_id)
        book = Book.objects.get(pk=book_id)
        borrow_record = BorrowRecord.objects.get(pk=borrow_record_id)
        context = {
            "user": user,
            "book": book,
            "new_due_date": borrow_record.due_date
        }
        html_message = render_to_string('emails/borrow_date_extended_email.html', context)
        send_mail(
            subject='Due date Extended',
            message=f'The due date for "{book.title}" has been extended to {borrow_record.due_date}.',
            from_email=None,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"[TASK SUCCESS] send_extended_borrow_email sent to {user.email}")
    except Exception as e:
        logger.error(f"[TASK ERROR] Error sending Due Date extension email: {str(e)}", exc_info=True)
        raise
