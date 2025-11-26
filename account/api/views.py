from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from account.models import Account
from account.api.serializers import RegisterSerializer, UserSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from account.api.permissions import IsOwner
from rest_framework.permissions import IsAuthenticated



class RegisterView(generics.CreateAPIView):
    """_summary_

    Args:
        generics (_type_): _description_
    """
    queryset = Account.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]  



class ProfileView(generics.RetrieveAPIView):
    """_summary_

    Args:
        generics (_type_): _description_

    Returns:
        _type_: _description_
    """
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsOwner]

    def get_object(self):
        return self.request.user






class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """_summary_

    Args:
        TokenObtainPairSerializer (_type_): _description_

    Returns:
        _type_: _description_
    """
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
       
        token['username'] = user.username
        token['email'] = user.email
        return token


class CustomTokenObtainPairView(TokenObtainPairView):
    
    serializer_class = CustomTokenObtainPairSerializer
