from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import UserRateThrottle
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from .serializers import RegisterSerializer, ProfileV1Serializer, ProfileV2Serializer


class RegisterViewSet(viewsets.ViewSet):
    """
    Register a new user and return token.
    """
    permission_classes = [AllowAny]

    def create(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "token": token.key,
            },
            status=status.HTTP_201_CREATED,
        )


class BaseProfileViewSet(viewsets.ViewSet):
    """
    Base ViewSet: each user has only one profile.
    Provide `me` action at /profile/ instead of /profile/<pk>/.
    """
    permission_classes = [IsAuthenticated]
    throttle_classes = [UserRateThrottle]
    serializer_class = None  # overridden in subclasses

    def get_object(self):
        return self.request.user.profile

    @action(detail=False, methods=["get", "put", "patch", "delete"])
    def me(self, request):
        profile = self.get_object()

        if request.method == "GET":
            serializer = self.serializer_class(profile)
            return Response(serializer.data)

        if request.method in ["PUT", "PATCH"]:
            serializer = self.serializer_class(
                profile, data=request.data, partial=(request.method == "PATCH")
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

        if request.method == "DELETE":
            profile.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileViewSetV1(BaseProfileViewSet):
    serializer_class = ProfileV1Serializer


class ProfileViewSetV2(BaseProfileViewSet):
    serializer_class = ProfileV2Serializer
