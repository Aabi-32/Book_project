from django.db import transaction
from django.db.models import F
from django.utils import timezone
from datetime import timedelta
from django.dispatch import Signal
from ..models import Book, BorrowRecord
from .exception import (
    BookNotAvailableError,
    BorrowLimitReachedError,
    BookAlreadyBorrowedError,
    BookAlreadyReturnedError,
    ActiveBorrowNotFoundError,
    LibraryException
)
import logging

from ..tasks import (
    send_borrowed_book_email,
    send_returned_book_email,
)

Borrow_created = Signal()
Borrow_returned = Signal()

logger = logging.getLogger('books.services')

class BookService:

    @staticmethod
    def base_queryset():
        return Book.objects.select_related('author')

    @staticmethod
    def get_books():

        return BookService.base_queryset().all()


    @staticmethod
    @transaction.atomic
    def borrow_book(book, member):

        try:
            if book.available_copies <= 0:
                logger.error(
                    f"[Borrow Failed] No copies available | "
                    f"Book: {book.title} | User: {member.user.email}"
                )
                raise BookNotAvailableError(book.title)

            if BorrowRecord.objects.filter(member=member, is_returned=False).count() >= 3:
                raise BorrowLimitReachedError(member.user.first_name)

            if BorrowRecord.objects.filter(book=book, member=member, is_returned=False).exists():
                raise BookAlreadyBorrowedError(book.title)

            updated = Book.objects.filter(pk=book.pk, available_copies__gt=0).update(
                available_copies=F("available_copies") - 1
            )
            if updated == 0:
                raise BookNotAvailableError(book.title)

            borrow_record = BorrowRecord.objects.create(
                book=book,
                member=member,
                due_date=timezone.now().date() + timedelta(days=14),
            )

            user_id = member.user.id
            borrow_record_id = borrow_record.id
            book_id = book.id
            transaction.on_commit(
                lambda: send_borrowed_book_email.delay(
                    user_id=user_id,
                    borrow_record_id=borrow_record_id,
                    book_id=book_id,
                )
            )
            logger.info(f"[TASK QUEUED] send_borrowed_book_email for user {user_id}, book {book_id}")

            Borrow_created.send(
                sender=BookService,
                borrow_record=borrow_record,
                book=book,
            )

            return borrow_record
        except LibraryException:
            raise
        except Exception as e:  
            logger.error(f"book can not be borrowed due to Server Error: {str(e)}")
            raise

        

    @staticmethod
    @transaction.atomic
    def return_book(book, user):

        try:
            if user.is_staff:
                active_record = BorrowRecord.objects.filter(book=book, is_returned=False).first()
                returned_record = BorrowRecord.objects.filter(book=book, is_returned=True).first()
            else:
                active_record = BorrowRecord.objects.filter(
                    book=book,
                    member=user.member_profile,
                    is_returned=False,
                ).first()

                returned_record = BorrowRecord.objects.filter(
                    book=book,
                    member=user.member_profile,
                    is_returned=True,
                ).first()



            if returned_record:
                raise BookAlreadyReturnedError(returned_record.book.title)
            if active_record:
                active_record.is_returned = True
                active_record.return_date = timezone.now().date()
                active_record.save(update_fields=["is_returned", "return_date"])

                Book.objects.filter(pk=book.pk).update(
                    available_copies=F("available_copies") + 1
                )

                user_id = user.id
                borrow_record_id = active_record.id
                book_id = book.id
                transaction.on_commit(
                    lambda: send_returned_book_email.delay(
                        user_id=user_id,
                        borrow_record_id=borrow_record_id,
                        book_id=book_id,
                    )
                )
                logger.info(f"[TASK QUEUED] send_returned_book_email for user {user_id}, book {book_id}")

                Borrow_returned.send(
                    sender=BookService,
                    book=book,
                    borrow_record=active_record,
                    actor=user,
                )

                return active_record
            else:
             raise ActiveBorrowNotFoundError(book.id)
       
        except LibraryException:
          raise 
        except Exception as e:
          logger.error(f"book can not be returned due to Server Error: {str(e)}")
          raise

           
        

        