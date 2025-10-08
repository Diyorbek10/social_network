from rest_framework import generics, permissions
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.accounts.serializers import (
    EmailSerializer,
    VerifyCodeSerializer,
    FinalRegisterSerializer, CustomTokenObtainPairSerializer
)


class RequestEmailVerificationView(generics.CreateAPIView):
    serializer_class = EmailSerializer
    permission_classes = [permissions.AllowAny]


class VerifyEmailCodeView(generics.CreateAPIView):
    serializer_class = VerifyCodeSerializer
    permission_classes = [permissions.AllowAny]


class FinalRegisterView(generics.CreateAPIView):
    serializer_class = FinalRegisterSerializer
    permission_classes = [permissions.AllowAny]


class CustomLoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
