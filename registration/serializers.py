"""This module contains serializers for the registration app."""
from rest_framework import serializers
from registration.models import UserProfile
from registration.utils import encode_id


class UserProfileListSerializer(serializers.Serializer):
    """Read-only serializer for listing profiles with a derived id."""
    id = serializers.SerializerMethodField()
    username = serializers.CharField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    date_of_birth = serializers.DateField()
    mobile_number = serializers.CharField()
    email = serializers.EmailField()
    status = serializers.CharField()
    created_at = serializers.DateTimeField()
    entered_by = serializers.CharField(source="entered_by_id")

    def get_id(self, obj):
        return encode_id(obj.id)


class UserProfileSerializer(serializers.Serializer):
    """Serializer for creating a UserProfile."""
    username = serializers.CharField(max_length=150)
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    date_of_birth = serializers.DateField()
    mobile_number = serializers.CharField(max_length=11)
    email = serializers.EmailField()
    password = serializers.CharField(max_length=128)

    def create(self, validated_data) -> UserProfile:
        validated_data.setdefault("entered_by_id", "system")
        return UserProfile.objects.create(**validated_data)


class UserProfileUpdateSerializer(serializers.Serializer):
    """Serializer for updating a UserProfile (all fields optional)."""
    username = serializers.CharField(max_length=150, required=False)
    first_name = serializers.CharField(max_length=100, required=False)
    last_name = serializers.CharField(max_length=100, required=False)
    date_of_birth = serializers.DateField(required=False)
    mobile_number = serializers.CharField(max_length=11, required=False)
    email = serializers.EmailField(required=False)
    password = serializers.CharField(max_length=128, required=False)
    status = serializers.ChoiceField(
        choices=UserProfile.Status.choices, required=False)

    def update(self, instance, validated_data) -> UserProfile:
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance
