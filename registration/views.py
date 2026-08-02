"""This module contains the views for the registration app."""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from registration.serializers import (
    UserProfileSerializer,
    UserProfileListSerializer,
    UserProfileUpdateSerializer,
)
from registration.models import UserProfile as UserProfileModel
from registration.utils import decode_id


class UserProfile(APIView):
    """List all user profiles, or create a new user profile."""
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        """Return all user profiles or filter by search query."""
        try:
            query = request.query_params.get("q", "").strip()
            profiles = UserProfileModel.objects.all()

            if query:
                profiles = self._search_profiles(query, profiles)

            serializer = UserProfileListSerializer(profiles, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception:
            return Response(status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _search_profiles(self, query: str, queryset):
        """Search profiles by id, name, mobile, or email."""
        from django.db.models import Q

        if query.startswith("U-"):
            try:
                raw_id = decode_id(query)
                return queryset.filter(id=raw_id)
            except Exception:
                pass

        parts = query.split()
        if len(parts) == 2:
            first, last = parts[0], parts[1]
            return queryset.filter(
                Q(first_name__icontains=first) & Q(last_name__icontains=last)
            ).distinct()

        return queryset.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(mobile_number__icontains=query) |
            Q(email__icontains=query)
        ).distinct()

    def post(self, request):
        """Create a new user profile."""
        serializer = UserProfileSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileDetail(APIView):
    """Retrieve, update, or delete a single user profile by derived ID."""
    permission_classes = [permissions.AllowAny]

    def _get_object(self, derived_id: str):
        try:
            raw_id = decode_id(derived_id)
            return UserProfileModel.objects.get(id=raw_id)
        except (ValueError, UserProfileModel.DoesNotExist):
            return None

    def get(self, request, derived_id: str):
        """Return a single user profile."""
        instance = self._get_object(derived_id)
        if instance is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = UserProfileListSerializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, derived_id: str):
        """Update a user profile."""
        instance = self._get_object(derived_id)
        if instance is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = UserProfileUpdateSerializer(
            instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            updated = UserProfileListSerializer(instance)
            return Response(updated.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, derived_id: str):
        """Delete a user profile."""
        instance = self._get_object(derived_id)
        if instance is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
