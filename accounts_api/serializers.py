from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile
from django.contrib.auth.password_validation import validate_password
from django.core import exceptions


class UserProfileSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    follows = serializers.PrimaryKeyRelatedField(
        many=True, queryset=UserProfile.objects.all())
    followed_by = serializers.PrimaryKeyRelatedField(
        many=True, read_only=True)
    profile_id = serializers.IntegerField(source="id")

    class Meta:
        model = UserProfile
        fields = ["profile_id", "user", "age", "photo",
                  "description", "follows", "followed_by"]

        extra_kwargs = {
            "followed_by": {
                "read_only": True,
            }
        }


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "profile", "posts"]
        depth = 1

        extra_kwargs = {
            "password": {
                "write_only": True,
                "style": {"input_type": "password"}
            },
            "profile": {
                "read_only": True
            }
        }

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user





class CreateUserSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(max_length=255, write_only=True)
    password = serializers.CharField(max_length=255, write_only=True)
    class Meta:
        model = "User"
        fields = ["email", "password", "password2", "id"]

    def validate(self, attrs):
        if attrs.get("password") != attrs.get("password2"):
            raise serializers.ValidationError("Passwords do not match!")    

        try:
            validate_password(attrs.get("password"))
        except exceptions.ValidationError as e:
            raise serializers.ValidationError({"password":list(e.message)}) 

        return super().validate(attrs)

    def create(self, validated_data):
        validated_data.pop("password2", None)
        return User.objects.create(**validated_data)   
