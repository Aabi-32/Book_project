from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractBaseUser, PermissionsMixin
# Create your models here.


class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra):
       if not email:
          raise ValueError("the email field is requared")
          
          
       email = self.normalize_email(email)
       user= self.model(email=email, **extra )
       user.set_password(password)
       user.save(using=self._db)
       return user
 



    def create_superuser(self, email, password = None, **extra):
        extra.setdefault('is_staff', True);
        extra.setdefault('is_superuser', True)
        return self.create_user(email,password,**extra)

class CustomUser(PermissionsMixin, AbstractBaseUser):
  
   first_name = models.CharField(max_length=50)
   last_name = models.CharField(max_length=50)
   email =models.EmailField( max_length=200, unique=True)
   is_staff = models.BooleanField(default=False)
   is_active = models.BooleanField(default=True)
   created_at = models.DateTimeField(auto_now_add=True)
   
   objects = UserManager()

   USERNAME_FIELD = 'email'  
   REQUIRED_FIELDS = ['first_name', 'last_name']

   def __str__(self):
     return f"{self.first_name} + {self.last_name}"