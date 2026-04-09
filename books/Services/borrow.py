from django.core.exceptions import ObjectDoesNotExist
from ..models import Book, BorrowRecord
from django.utils import timezone
from datetime import timedelta ,datetime
from django.dispatch import Signal
from .exception import BookAlreadyReturnedError, BookAlreadyOverdueError ,BookExtendDateRuleError ,BookExtendLimitRuleError , BookExtendValidDateNotReached , LibraryException

Extent_Borrow = Signal()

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
    def extend_borrow_date(record, data):
 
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

        Extent_Borrow.send(
            sender=BorrowService,
            book=record.book,
            borrow_record=record,
        )
        return record
    

