from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
from ..models import Book, BorrowRecord
from django.utils import timezone
from datetime import timedelta ,datetime
from django.dispatch import Signal
from django.db.models import Case, When, BooleanField, Q , ExpressionWrapper , Value , F , fields
from .exception import (
    BookAlreadyReturnedError,
    BookAlreadyOverdueError ,
    BookExtendDateRuleError ,
    BookExtendLimitRuleError , 
    BookExtendValidDateNotReached ,
    LibraryException )
from ..tasks import send_extended_borrow_email
import logging 


Extent_Borrow = Signal()
logger = logging.getLogger('books.services')

class BorrowService:
    @staticmethod
    def base_queryset():
        return BorrowRecord.objects.select_related('book__author', 'book', 'member__user')

    @staticmethod
    def get_borrows(user):

        if user.is_staff:
            return BorrowService.base_queryset().all()

        try:
            return BorrowService.base_queryset().filter(member=user.member_profile)
        except ObjectDoesNotExist:
            return BorrowService.base_queryset().none()

    @staticmethod
    def get_borrows_with_overdue_status(user):
        """Get borrows with is_overdue annotation for efficient database queries"""
        today = timezone.now().date()
        
        queryset = BorrowService.get_borrows(user).annotate(
            annotated_is_overdue=Case(
                When(
                    Q(is_returned=False) & Q(due_date__lt=today),
                    then=True
                ),
                default=False,
                output_field=BooleanField()
            ),
            time_diffrence = ExpressionWrapper(
                Value(today) - F('due_date'),
                output_field= fields.DurationField()
            )
        )
        return queryset

    @staticmethod
    def extend_borrow_date(record, data):
     

        try:
            today = timezone.now().date()
            ten_days =  timedelta(days=10)
            five_days = record.due_date + timedelta(days=6)
            valid_date= record.due_date - ten_days
            remaining_days = record.due_date - today
            if record.is_returned:
                raise BookAlreadyReturnedError(record.book.title)
            
            if  record.due_date < today:
                raise BookAlreadyOverdueError(record.book.title)
            


            if remaining_days >= ten_days:
                raise BookExtendValidDateNotReached(valid_date)
            
            
            if 'due_date' not in data:
                raise LibraryException(message="the due_date must be provided" , code="due_date_not_provided")
            

            
    
            due_date = datetime.strptime(data['due_date'], "%Y-%m-%d").date()
            if due_date < record.due_date:
                raise BookExtendDateRuleError()
            elif due_date > five_days:
                raise BookExtendLimitRuleError()

            record.due_date= due_date


            record.save(update_fields=['due_date'])

            user_id = record.member.user.id
            borrow_record_id = record.id
            book_id = record.book.id
            transaction.on_commit(
                lambda: send_extended_borrow_email.delay(
                    user_id=user_id,
                    borrow_record_id=borrow_record_id,
                    book_id=book_id,
                )
            )
            logger.info(f"[TASK QUEUED] send_extended_borrow_email for user {user_id}, book {book_id}")

            Extent_Borrow.send(
                sender=BorrowService,
                book=record.book,
                borrow_record=record,
            )
            return record
        except LibraryException:
           raise
        except Exception as e:
           logger.error(f"book can not be borrowed due to Server Error: {str(e)}")
           raise


