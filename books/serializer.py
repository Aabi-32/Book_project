from rest_framework import serializers
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from .models import Author, Book , Member , BorrowRecord


class AuthorSerializer(serializers.ModelSerializer):
    birth_date = serializers.DateField(write_only = True)
    class Meta:
        model = Author
        fields =['name', 'nationality','birth_date']

    def validate_nationality(self, value):
        if value=='somalia':
            raise serializers.ValidationError("this country is not allowed")
        return value
        
class BookSerializer(serializers.ModelSerializer):

    author = AuthorSerializer(read_only = True)
    author_id= serializers.PrimaryKeyRelatedField (
        queryset = Author.objects.all(),
        source ='author',
        write_only = True
    )

    class Meta:
        model = Book
        fields = ['id','title', 'author', 'author_id', 'isbn' , 'published' , 'genre', 'total_copies', 'available_copies', 'is_available']
        read_only_fields =['id']
    def validate(self, attr):
        instance = getattr(self, 'instance', None)
    
        available = attr.get('available_copies', getattr(instance, 'available_copies', 0))
        total = attr.get('total_copies', getattr(instance, 'total_copies', 0))

        if available > total:
            raise serializers.ValidationError("the book cannot have more available copies than total copies")   
        return attr

class MemberSerializer(serializers.ModelSerializer):
    fullname = serializers.SerializerMethodField()
    email = serializers.SerializerMethodField()

    class Meta:
        model = Member
        fields = ['fullname', 'email', 'phone_number']

    def get_fullname(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"

    def get_email(self, obj):
        return obj.user.email

class BarrowSerializer(serializers.ModelSerializer):

    book_id = serializers.PrimaryKeyRelatedField(queryset= Book.objects.all(), source='book', write_only = True)

    book = BookSerializer(read_only = True)
    is_overdue = serializers.SerializerMethodField(read_only=True)
    time_diffrence = serializers.SerializerMethodField(read_only = True)

    class Meta:
        model = BorrowRecord
        fields =['id', 'book', 'book_id', 'borrowed_date', 'due_date', 'is_returned', 'is_overdue', 'time_diffrence']
        read_only_fields =['id', 'borrowed_date', 'due_date', 'is_returned', 'is_overdue']

    def get_is_overdue(self, obj):
        # Uses the annotated field from the queryset for efficiency
        if hasattr(obj, 'annotated_is_overdue'):
            return obj.annotated_is_overdue
        # Fallback to property for single object access
        return obj.is_overdue

    def get_time_diffrence(self, obj):
        if hasattr(obj, 'time_diffrence') and obj.time_diffrence is not None:
            return abs(obj.time_diffrence.days)
        return 0

  

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')

        if request and request.user.is_staff:
            data['return_date'] = instance.return_date  
            serial = MemberSerializer(instance.member).data
            data['member'] = serial
            data['membership_date'] = instance.member.membership_date
        
        elif request and request.method == 'GET':
            data['member'] = MemberSerializer(instance.member).data

       
        return data