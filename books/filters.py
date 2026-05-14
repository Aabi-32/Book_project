import django_filters
from .models import Book , BorrowRecord
from django.utils import timezone
from datetime import timedelta

class Bookfilter(django_filters.FilterSet):
    published_after = django_filters.DateFilter(field_name='published', lookup_expr='gte' )
    title= django_filters.CharFilter(field_name='title', lookup_expr='icontains')
    class Meta:
        model= Book
        fields=['genre', 'author']


class BorrowRecordFilter(django_filters.FilterSet):
    book_title = django_filters.CharFilter(field_name='book__title', lookup_expr='icontains')
    borrowed_after = django_filters.DateFilter(field_name='borrowed_date', lookup_expr='gte')

    class Meta:
        model = BorrowRecord
        fields = ['book_title', 'borrowed_after']


class OverdueRecordFilter(django_filters.FilterSet):

    due_date_from= django_filters.DateFilter(field_name='due_date', lookup_expr='gte')
    due_date_to = django_filters.DateFilter(field_name='due_date', lookup_expr='lte')

    member_name = django_filters.CharFilter(
        field_name='member_user_first_name',
        lookup_expr='icontains'
    )

    book_title = django_filters.CharFilter(
        field_name='book_title',
        lookup_expr='icontains'
    )

    days_overdue_min= django_filters.DateFilter(method='filterby_days_overdue_min')
    days_overdue_max = django_filters.DateFilter(method='filterby_days_overdue_max')

    class Meta:
        model = BorrowRecord
        fields= ['due_date','book_title']   

    def filterby_days_overdue_min(self, queryset,name, value):
         cutoff_date = timezone.now().date() - timedelta(days=value)
         return queryset.filter(due_date__lte=cutoff_date)

    def filterby_days_overdue_max(self, queryset, name,  value):
         cutoff_date = timezone.now().date() - timedelta(days=value)
         return queryset.filter(due_date__gte=cutoff_date) 