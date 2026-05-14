from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.conf import settings

# Create your models here.

class Author(models.Model):
    name= models.CharField( max_length=100) 
    birth_date= models.DateField( auto_now=False, blank=True )
    biography= models.TextField(blank=True )
    nationality = models.CharField(max_length=50 , blank=False )

    def __str__(self):
        return self.name
    

class Book(models.Model):
    GENRE_CHOICES = [
        ('Fiction', 'Fiction'),
        ('Non-Fiction', 'Non-Fiction'),
        ('Sci-Fi', 'Science Fiction'),
        ('Mystery', 'Mystery'),
        ('Biography', 'Biography'),
        ('Other', 'Other'),
    ]
    title = models.CharField(max_length=100)   
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books') 
    isbn = models.CharField(max_length=150, unique=True)
    published =models.DateField()
    genre = models.CharField(max_length=50, choices=GENRE_CHOICES)
    available_copies = models.PositiveIntegerField(default=1)
    total_copies = models.PositiveIntegerField()

    class Meta:
        permissions =[

    ("can_borrow_book", "can borrow books"),
    ("can_return_book", "can return books")
    
                     ]

    def __str__(self):
        return f"{self.title} by {self.author.name}"
    
    @property
    def is_available(self):
        return self.available_copies >0


class Member (models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='member_profile')
    membership_date = models.DateField(auto_now_add=True)
    phone_number= models.CharField(blank=True)
    
    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"

    @property
    def fullname(self):
        return f"{self.user.first_name} {self.user.last_name}"    
    

class BorrowRecord (models.Model):
   book = models.ForeignKey(Book, on_delete=models.CASCADE)
   member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='barrow_records')
   borrowed_date = models.DateField(auto_now_add=True)
   due_date = models.DateField()
   return_date = models.DateField(null=True, blank=True)
   is_returned = models.BooleanField(default=False)
  

   def __str__(self):
       return f"{self.book.title} borrowed by {self.member.user.first_name}"
   
   @property
   def is_overdue(self):
       """Check if the book is overdue (not returned and past due date)"""
       if self.is_returned:
           return False
       return timezone.now().date() > self.due_date
   
   def save(self, *args, **kwargs):
       
       if not self.due_date  or  self.due_date < timezone.now().date():
           self.due_date = timezone.now().date() + timedelta(days=14)
      
       super().save( *args, **kwargs)


class AuditLog(models.Model):

    EVENT_TYPE =[
        ('return','Return_Book'),
        ('borrow','Borrow_Book'),
        ('extend','Extent_Borrow')

    ]
    event_type = models.CharField(max_length = 20, choices=EVENT_TYPE)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='audit_logs')
    book = models.ForeignKey(Book, on_delete=models.SET_NULL , null= True, blank=True)
    borrow_record= models.ForeignKey(BorrowRecord, on_delete=models.SET_NULL , null= True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict)


    class Meta:
        ordering = ['-timestamp']


    def __str__(self):
        return F"{self.event_type}  by {self.actor.email}  at {self.timestamp}"

