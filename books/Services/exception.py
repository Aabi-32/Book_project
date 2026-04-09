class LibraryException(Exception):
    default_code = "library_error"

    def __init__(self, message, code=None):
        self.message = message
        self.code = code or self.default_code
        super().__init__(self.message)


class BookNotFoundError(LibraryException):
    def __init__(self, book_id):
        message = f"Book with id {book_id} was not found."
        super().__init__(message, code="book_not_found")


class BookAlreadyBorrowedError(LibraryException):
    def __init__(self, book_title):
        message = f"Book '{book_title}' is already borrowed."
        super().__init__(message, code="book_already_borrowed")


class BorrowLimitReachedError(LibraryException):
    def __init__(self, member_identifier):
        message = f"Member '{member_identifier}' has reached the borrowing limit."
        super().__init__(message, code="borrowing_limit_reached")


class BookNotAvailableError(LibraryException):
    def __init__(self, book_title):
        message = f"Book '{book_title}' is not available."
        super().__init__(message, code="book_not_available")


class ActiveBorrowNotFoundError(LibraryException):
    def __init__(self, book_id):
        message = f"No active borrow record found for book id {book_id}."
        super().__init__(message, code="active_borrow_not_found")
      
class BookAlreadyReturnedError(LibraryException):
    def __init__(self, book_title):
        message = f"Book '{book_title}' is already returned."
        super().__init__(message, code="book_already_returned")      


class BookAlreadyOverdueError(LibraryException):

    def __init__(self, book_title):
        message= f" Book '{book_title}' is already overdue"
        super().__init__(message, code="book_is_already_overdue")

class BookExtendLimitRuleError(LibraryException):
    def __init__(self):
        message= "you can only extend the date upto 10 days and not less than "
        super().__init__(message, code="duedate_limit_is_10_days")    
class BookExtendDateRuleError(LibraryException):
    def __init__(self):
        message= "the new duedate must be greater than the current duuedate "
        super().__init__(message, code="new_due_date_should_exceed_the_previous_one")     

class BookExtendValidDateNotReached(LibraryException):
    def __init__(self, valid_date):
        message= F"You cannot extend before '{valid_date}' "
        super().__init__(message, code="cannot_extend_while_10_days_are_remaning")  
