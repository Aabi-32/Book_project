from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


'''
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('email', 'first_name', 'last_name', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active', 'groups')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)
    filter_horizontal = ('groups', 'user_permissions')
    

    
 


admin.site.register(CustomUser, CustomUserAdmin)

'''

admin.site.register(CustomUser)
