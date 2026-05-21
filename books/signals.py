#rom django.core.mail import send_mail
from django.dispatch import receiver
from django.db.models.signals import post_delete, post_save
from django.core.cache import cache
from books.models import AuditLog , Book , Author
from .Services import (
    BookService, BorrowService, Borrow_created, Borrow_returned, Extent_Borrow )
import logging 

logger = logging.getLogger('books')

# Audit log handlers 

@receiver(Borrow_created, sender=BookService)
def audit_borrow_created(sender, book, borrow_record, **kwargs):
    AuditLog.objects.create(
        event_type='borrow',
        actor=borrow_record.member.user,
        book=book,
        borrow_record=borrow_record,
        metadata={
            'borrowed_date': str(borrow_record.borrowed_date),
            'due_date': str(borrow_record.due_date),
        },
    )


@receiver(Borrow_returned, sender=BookService)
def audit_borrow_returned(sender, borrow_record, actor, book, **kwargs):
    AuditLog.objects.create(
        event_type='return',
        actor=actor,
        book=book,
        borrow_record=borrow_record,
        metadata={
            'return_date': str(borrow_record.return_date),
        },
    )


@receiver(Extent_Borrow, sender=BorrowService)
def audit_borrow_extended(sender, borrow_record, **kwargs):
    AuditLog.objects.create(
        event_type='extend',
        actor=borrow_record.member.user,
        book=borrow_record.book,
        borrow_record=borrow_record,
        metadata={
            'new_due_date': str(borrow_record.due_date),
        },
    )


# cache invalidation strategy:
# i will put it here. 
@receiver(post_save , sender=Book)
@receiver(post_delete, sender= Book )
def invalidate_book_list_cache(sender,instance, **kwargs):
    try:
       cache.delete_pattern(":1:book_list*")


    except Exception as e:
        logger.error(
            f"[Cache Error] Failed to clear book cache | {str(e)}"
        )   



@receiver(post_save , sender=Author)
@receiver(post_delete, sender= Author )
def invalidate_author_list_cache(sender,instance, **kwargs):
    try:
       cache.delete_pattern(":1:Author_list*")

    except Exception as e:
        logger.error(
            f"[Cache Error] Failed to clear author cache | "
            f"Author: {instance.name} | Error: {str(e)}"
        ) 

