from django.test import TestCase
from ..models import Book, Author , Member
from django.contrib.auth import get_user_model
from ..Services import(
    BorrowLimitReachedError,
    BookService, 
    BookAlreadyBorrowedError ,
    BookNotAvailableError,
    BookAlreadyReturnedError,
    ActiveBorrowNotFoundError
)


User = get_user_model()

class BookServiceTest(TestCase):

    def setUp(self):
        
        self.author = Author.objects.create(
            name="Test Author",
            birth_date="1980-01-01",
            nationality="Test"
        )

        self.book = Book.objects.create(
    
            title="Test Book",
            author=self.author,
            isbn="123456",
            published="2020-01-01",
            genre="Fiction",
            available_copies=1,
            total_copies=1
        )
        self.book1 = Book.objects.create(
            title="Test Book 1",
            author=self.author,
            isbn="123412",
            published="2020-01-01",
            genre="Fiction",
            available_copies=1,
            total_copies=1
        )
        self.book2 = Book.objects.create(
            title="Test Book 2",
            author=self.author,
            isbn="1234513",
            published="2020-01-01",
            genre="Fiction",
            available_copies=1,
            total_copies=1
        )
        self.book3 = Book.objects.create(
            title="Test Book 3",
            author=self.author,
            isbn="1234514",
            published="2020-01-01",
            genre="Fiction",
            available_copies=1,
            total_copies=1
        )
        
        self.user = User.objects.create_user(
            email="test@test.com",
            password="test123"

        )
        self.user2 = User.objects.create_user(
            email="test@test2.com",
            password="test123"

        )

        self.staff_user = User.objects.create_create_superuser(
            email= 'admintester@gmail'
            password='12313222'
        )

        self.member = Member.objects.create(
            user= self.user,
            phone_number = '1234442'
        )
        self.member2 = Member.objects.create(
            user= self.user2,
            phone_number = '12344422'
        )

# borrow tests        
    def test_succesful_borrows(self):
        
        record = BookService.borrow_book(self.book, self.member)
        self.assertEqual(self.book.id, record.id)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies,0)
        self.assertEqual(self.book.author.id,self.author.id)

    def test_book_is_unvailable(self):
        self.book.available_copies=0
        self.book.save()

        with self.assertRaises(BookNotAvailableError):
            BookService.borrow_book(self.book, self.member)
           
    def test_book_already_borrowed(self):
         self.book.available_copies=3
         self.book.save()

         BookService.borrow_book(self.book, self.member)

        
         with self.assertRaises(BookAlreadyBorrowedError):
             BookService.borrow_book(self.book, self.member)

    def test_book_limit_reached(self):
         
         BookService.borrow_book(self.book1, self.member)
         BookService.borrow_book(self.book2, self.member)
         BookService.borrow_book(self.book, self.member)

         with self.assertRaises(BorrowLimitReachedError):
             BookService.borrow_book(self.book3, self.member)

# return tests

    def test_successful_returns(self):

        record = BookService.borrow_book(self.book, self.member)
        return_record = BookService.return_book(self.book, self.user)
        self.assertEqual(return_record.book.id, self.book.id)

    def test_book_already_returned_error(self):
        
        record = BookService.borrow_book(self.book, self.member)
        BookService.return_book(self.book, self.user)

        with self.assertRaises(BookAlreadyReturnedError):
            BookService.return_book(self.book, self.user)


    def test_available_copies_after_return(self):
        BookService.borrow_book(self.book, self.member)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies,0)

        BookService.return_book(self.book, self.user)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies,1)

    def test_borrow_record_notfound_error(self):
          
          with self.assertRaises(ActiveBorrowNotFoundError):
              BookService.return_book(self.book, self.user)

    def test_staff_can_return_any_book(self):
        record = BookService.borrow_book(self.book, self.member)

        admin_record = BookService.return_book(self.book, self.staff_user)

        self.assertEqual(admin_record.is_returned, True)

        

    def test_non_staff_cannot_return_unborrowed_book(self):
        record = BookService.borrow_book(self.book, self.member)

        return_record = BookService.return_book(self.book, self.member2)

        self.assertEqual(return_record.is_returned, False)
        
    