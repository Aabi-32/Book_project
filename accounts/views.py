from .serializer import UserProfileserializer , UserProfileUpdateSerializer
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from .Services import (AccountException, 
                       EmailAlreadyExistsError , 
                       ProfileService)


# Create your views here.

class CreateAccount(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserProfileserializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user = ProfileService.register_new_user(**serializer.validated_data)
            return Response(
                {
                    'message': 'The user was created successfully.',
                    'email': user.email,
                },
                status=status.HTTP_201_CREATED,
            )
        except EmailAlreadyExistsError as exc:
            return Response(
                {'code': exc.code, 'message': exc.message},
                status=status.HTTP_409_CONFLICT,
            )
        except AccountException as exc:
            return Response(
                {'code': exc.code, 'message': exc.message},
                status=status.HTTP_400_BAD_REQUEST,
            )
    



class UpdateUserAccount(APIView):
    permission_classes = [AllowAny]

    def patch(self, request):
        serializer = UserProfileUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            ProfileService.update_user_profile(request.user, serializer.validated_data)
            return Response({'message': 'the users info was updated correctly'})
        except AccountException as e:
            return Response(
                {'code': e.code, 'message': e.message},
                status=status.HTTP_400_BAD_REQUEST,
            )

class UserProfile(APIView):

    def get(self, request):
        try:
            userInfo = ProfileService.get_user_profile(request.user)
            return Response(userInfo)
        except AccountException as e:
            return Response(
                {'code': e.code, 'message': e.message},
                status=status.HTTP_400_BAD_REQUEST,
            )

    
