from django.core.mail import send_mail
from django.dispatch import receiver
from books.models import AuditLog
from .Services import (
    BookService, BorrowService, Borrow_created, Borrow_returned, Extent_Borrow )




# ── Audit log handlers ────────────────────────────────────────────────────────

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
