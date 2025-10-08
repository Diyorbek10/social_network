from rest_framework import generics, permissions
from .serializers import UserUpdateSerializer
from django.contrib.auth import get_user_model


class UserUpdateView(generics.RetrieveUpdateAPIView):
    serializer_class = UserUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
