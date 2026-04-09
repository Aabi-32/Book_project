from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from .permission import BookManagementPerm , RealUsersPerm , AuthorEditorPerm , BorrowPerm
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .filters import Bookfilter, OverdueRecordFilter
from .models import Author
from django.db.models import Min, Count
from .serializer import AuthorSerializer , BookSerializer  , BarrowSerializer
from .Services import BookService
from .Services import BorrowService
from .Services import LibraryException




class AuthorViewSet(viewsets.ModelViewSet):
 
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes =[IsAuthenticated , AuthorEditorPerm]
    # permission_classes = [IsAuthenticated]  # Uncomment to require login

    # ----- OPTIONAL: Override methods if you need custom behavior -----

   
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

class BookViewSet(viewsets.ModelViewSet):
    
    serializer_class = BookSerializer
    #permission_classes =[BookManagementPerm, IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter , OrderingFilter]
    filterset_class = Bookfilter
    search_fields = ['title', 'genre']
    ordering_fields =['total_copies', 'published']
    ordering =['-published']

    def get_queryset(self):
        return BookService.get_books()


    def list(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page,many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'] ,permission_classes=[IsAuthenticated, ])
    def borrow_book(self, request, pk=None):
       
        try:
            book = self.get_object()
            member = request.user.member_profile
            BookService.borrow_book(book=book, member=member)
        except Http404: 
                return Response({'code': 'book_not_found', 'message': f"No Book record found for books id {pk}."}, status=status.HTTP_404_NOT_FOUND)
        except ObjectDoesNotExist:
            return Response({'code': 'member_profile_missing', 'message': 'User does not have a member profile'}, status=status.HTTP_400_BAD_REQUEST)
        except LibraryException as exc:
            return Response({'code': exc.code, 'message': exc.message}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'message': 'Book borrowed successfully'}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'] , permission_classes=[IsAuthenticated])
    def return_book(self, request, pk=None):
        
        try:
            book = self.get_object()
            BookService.return_book(book=book, user=request.user)
        except Http404:
            return Response({'code': 'book_not_found', 'message': f"No Book record found for books id {pk}."}, status=status.HTTP_404_NOT_FOUND)
        except ObjectDoesNotExist:
            return Response({'code': 'member_profile_missing', 'message': 'User does not have a member profile'}, status=status.HTTP_400_BAD_REQUEST)
        except LibraryException as exc:
            return Response({'code': exc.code, 'message': exc.message}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'message': 'Book successfully returned'}, status=status.HTTP_200_OK)
    
class BorrowViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = BarrowSerializer
    permission_classes = [IsAuthenticated , BorrowPerm]

    def get_queryset(self):
        return BorrowService.get_borrows(self.request.user)

    def list(self, request, *args, **kwargs):
        
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many= True)
        return Response({
                'count': queryset.count(),
                'Result': serializer.data   } )


    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def active(self, request):

        today = timezone.now().date()
        active_record = self.get_queryset().filter(is_returned = False, due_date__gte=today)

        serializer = self.get_serializer(active_record, many= True)

        return Response({'count': active_record.count(),
                        'result': serializer.data})

    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def overdue(self, request):

        today = timezone.now().date()
        overdue_record = self.get_queryset().filter(is_returned = False, due_date__lt=today)

        serializer = self.get_serializer(overdue_record, many= True)

        return Response({'count': overdue_record.count(),
                        'result': serializer.data})


    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def summary(self, request):
        
        today = timezone.now().date()
        record = self.get_queryset()
        Active = record.filter(is_returned = False, due_date__gte=today)
        Overdue = record.filter(is_returned = False, due_date__lt=today)

        min_duedate= record.filter(is_returned = False).aggregate( min_date= Min('due_date'))
        target_date = min_duedate['min_date']
        nearest_record = record.filter(is_returned = False, due_date=target_date).first()


        return Response({
            'Readed': record.count(),
            'active_count': Active,
            'overdue_count': Overdue ,
            'nearest_duedate': target_date,
            'to_return':  nearest_record.book.title
        })

    
    

 




class AdminViewSet(viewsets.ModelViewSet):
    serializer_class = BarrowSerializer
    permission_classes=[IsAuthenticated,BorrowPerm]
    filter_backends=[DjangoFilterBackend, OrderingFilter]
    filterset_class= OverdueRecordFilter
    ordering_fields = ['due_date', 'book__title', 'member__user__first_name']
    ordering = ['due_date']
    
    
    def get_queryset(self):
        if self.action== 'list':
            record= BorrowService.get_borrows(self.request.user)
            return record.filter(is_returned=False)
        if self.action=='retreive':
            record= BorrowService.get_borrows(self.request.user)
            return record.filter(is_returned=False)
            

        if self.action== 'list':
            record= BorrowService.get_borrows(self.request.user)
            return record.filter(is_returned=False)
            
         
        return BorrowService.get_borrows(self.request.user)
    

    @action(detail=True, methods=['post'],permission_classes=[IsAuthenticated,BorrowPerm])
    def extend_borrow(self, request, pk=None):
        
        book = self.get_object()
        try:
           record = BorrowService.extend_borrow_date(record=book, data= request.data)
           return Response({
               'message': 'the data is extended Successfully',
               'New Date': record.due_date
           })
        except Http404:
            return Response({
                'message': 'this borrow record does not exist',
                'code': 'borrow_record_not_found'
            }, status=status.HTTP_404_NOT_FOUND)
        except LibraryException as ex:
            return Response({
                'message': ex.message,
                'code': ex.code
            }, status=status.HTTP_400_BAD_REQUEST)


    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def stats(self,request): 
        queryset = self.get_queryset()

        stats_obj={

            'total_overdue': queryset.count(),
            'total_unique_members': queryset.values('member').distinct().count(),
            'most_overdue_book': queryset.values('book_title').annotate(count=Count('id')).order_by('-count').first()

        }   

        return Response(stats_obj)