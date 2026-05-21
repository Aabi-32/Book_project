from celery import shared_task
from django.template.loader import render_to_string
from django.core.mail import send_mail


@shared_task(
          autoretry_for =(Exception,),
          retry_backoff = True,
          retry_kwargs = {"max_retries": 3,}
)
def send_borrowed_book_email(user, book, borrow_record, **kwargs):

    

        context = {
            "user": user,
            "book": book,
            "due_date": borrow_record.due_date,
        }

        html_message = render_to_string('emails/book_borrowed.html', context)

        send_mail(
        subject='Borrow Confirmed',
        recipient_list=[user.email],
        from_email='admin@bookprj.com',
        fail_silently=True,
        html_message=html_message
         )
        
        
        
    


@shared_task(
          autoretry_for =(Exception,),
          retry_backoff = True,
          retry_kwargs = {"max_retries": 3,}
)
def send_returned_book_email(user, borrow_record, book, **kwargs):
  

        context = {
            "user": user,
            "book": book,
        }

        html_message = render_to_string('emails/book_returned.html', context)

        send_mail(
        subject='Return Confirmed',
        recipient_list=[user.email],
        from_email='admin@bookprj.com',
        fail_silently=True,
        html_message=html_message
         )
        
        
        
    

@shared_task(
          autoretry_for =(Exception,),
          retry_backoff = True,
          retry_kwargs = {"max_retries": 3,}
)
def send_extended_borrow_email(user, borrow_record, book, **kwargs):
   

        context = {
            "user": user,
            "book": book,
            "new_due_date": borrow_record.due_date
        }

        html_message = render_to_string('emails/borrow_date_extended.html', context)

        send_mail(
        subject='Due date Extended',
        recipient_list=[user.email],
        from_email='admin@bookprj.com',
        fail_silently=True,
        html_message=html_message
         )
        
        
        
        
   
   

# more here       