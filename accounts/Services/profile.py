from django.db import IntegrityError, transaction
from django.utils import timezone
from django.dispatch import Signal
from ..models import CustomUser
from books.models import Member
from books.models import BorrowRecord
from ..tasks import send_new_user_email
from .exception import EmailAlreadyExistsError, ProfileCreationError , AccountException
import logging

logger = logging.getLogger('accounts.services')

user_Rigetered= Signal()

class ProfileService:

    @staticmethod
    @transaction.atomic
    def register_new_user(email, password, first_name, last_name, phone_number):
        try:
            user = CustomUser.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
            )

            Member.objects.create(user=user, phone_number=phone_number)
            user_id = user.id
            transaction.on_commit(lambda uid=user_id: send_new_user_email.delay(uid))
            logger.info(f"[TASK QUEUED] send_new_user_email for user {user.id}")
            return user
        except IntegrityError as exc:
            raise EmailAlreadyExistsError(email) from exc
        except AccountException:
            raise
        except Exception as exc:
            logger.error(f"User can not be registered due Server Error: {str(exc)}")
            raise 
            

    
    @staticmethod
    @transaction.atomic()
    def update_user_profile( user ,  data):
       
       try: 
           
            if 'first_name' in data:
                user.first_name = data['first_name']
            if 'last_name' in data:
                user.last_name = data['last_name']
            user.save()    

            member = user.member_profile

            if 'phone_number' in data:
                member.phone_number= data['phone_number']   
            member.save()   

            return user

       except Exception as e:
         logger.error(f"the Server could not update user due to : {str(e)}")
         raise

        
      
    @staticmethod
    def get_user_profile(user):
        
        today = timezone.now().date()
        member = user.member_profile
        records = BorrowRecord.objects.filter(member=member)

        total_borrows = records.count()
        active_borrows = records.filter(is_returned=False, due_date__gte=today).count()
        overdue_borrows = records.filter(is_returned=False, due_date__lt=today).count()

        return {
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "full_name": member.fullname,
            "phone_number": member.phone_number,
            "membership_date": member.membership_date,
            "created_at": user.created_at,
            "total_borrows": total_borrows,
            "active_borrows": active_borrows,
            "overdue_borrows": overdue_borrows,
        }