from rest_framework.permissions import BasePermission, SAFE_METHODS


class ClientPermission(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'client'


class OwnerPermission(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'owner'


class AdminOrReadOnlyPermission(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or bool(request.user and request.user.is_staff)


class HotelOwnerPermission(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.role == 'owner'

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        if hasattr(obj, 'room'):
            hotel = obj.room.hotel
        else:
            hotel = getattr(obj, 'hotel', obj)
        return hotel.owner == request.user


class CreatorPermission(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user
