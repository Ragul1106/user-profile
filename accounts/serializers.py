# users/serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile
from rest_framework.authtoken.models import Token

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ("username", "email", "password")

    def create(self, validated_data):
        username = validated_data["username"]
        email = validated_data.get("email", "")
        password = validated_data["password"]
        user = User.objects.create_user(username=username, email=email, password=password)
        # create token
        Token.objects.get_or_create(user=user)
        return user

class ProfileV1Serializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Profile
        fields = ("username", "email")

class ProfileV2Serializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", required=False)
    bio = serializers.CharField(allow_blank=True)
    location = serializers.CharField(allow_blank=True)

    class Meta:
        model = Profile
        fields = ("username", "email", "bio", "location")

    def update(self, instance, validated_data):
        # Handle user.email update
        if "user" in validated_data:
            user_data = validated_data.pop("user", {})
            email = user_data.get("email")
            if email is not None:
                instance.user.email = email
                instance.user.save()
        elif "user.email" in self.initial_data or "email" in validated_data:
            # Handle direct email field update (since source="user.email")
            email = validated_data.pop("email", None)
            if email is not None:
                instance.user.email = email
                instance.user.save()

        # Update profile fields
        return super().update(instance, validated_data)
