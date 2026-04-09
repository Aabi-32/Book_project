from django.contrib import admin
from .models import Author, Book, Member, BorrowRecord

# Register your models here.

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'nationality', 'birth_date')
    search_fields = ('name', 'nationality')


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id','title', 'author', 'isbn', 'genre', 'available_copies', 'total_copies')
    list_filter = ('genre', 'author')
    search_fields = ('title', 'isbn', 'author__name')


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ( 'membership_date', 'phone_number')
    


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ('book', 'member', 'borrowed_date', 'due_date', 'return_date', 'is_returned')
    list_filter = ('is_returned', 'borrowed_date', 'due_date')
    search_fields = ('book__title', 'member__first_name', 'member__last_name')
