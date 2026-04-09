from rest_framework import serializers
from .models import CustomUser


class UserProfileserializer(serializers.ModelSerializer):

    password= serializers.CharField(max_length=50, write_only = True)
    password2= serializers.CharField(max_length=50, write_only = True)

    phone_number= serializers.CharField(write_only = True)


    class Meta:
        model = CustomUser
        fields =['email', 'password', 'first_name', 'last_name', 'password2', 'phone_number']

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("password can not be less than 8 characters")
        return value    

    def validate(self, attr):
        if attr.get('password') != attr.get('password2'):
            raise serializers.ValidationError("Passwords do not match.")
        else:
            attr.pop('password2')
        

        return attr
    

class UserProfileUpdateSerializer(serializers.Serializer):
    
    first_name = serializers.CharField(max_length=50, required=False)
    last_name = serializers.CharField(max_length=50, required=False)
    phone_number = serializers.CharField(max_length=15, required=False)

    def validate_phone_number(self, value):
        
        if not value.isdigit():
            raise ValueError("the phone number has to contain only a digit")
        return value