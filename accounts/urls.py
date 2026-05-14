from django.urls import path
from .views import CreateAccount, UserProfile , UpdateUserAccount

urlpatterns = [
    path('signup/', CreateAccount.as_view(), name='signup'),
    path('user/', UserProfile.as_view(), name='user'),
    path('update_profile/', UpdateUserAccount.as_view() , name='update'),
]

