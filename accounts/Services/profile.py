
from django.db import IntegrityError, transaction
from django.dispatch import Signal
from ..models import CustomUser
from books.models import Member
from .exception import EmailAlreadyExistsError, ProfileCreationError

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
            user_Rigetered.send(
                sender = ProfileService,
                user = user
            )
            return user
        except IntegrityError as exc:
            raise EmailAlreadyExistsError(email) from exc
        except Exception as exc:
            raise ProfileCreationError() from exc

    
    @staticmethod
    @transaction.atomic()
    def update_user_profile( user ,  data):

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
        
 