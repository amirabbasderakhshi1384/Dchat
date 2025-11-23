from rest_framework.permissions import BasePermission

class IsOwner(BasePermission):
    message = "You can only access your own profile."

    def has_object_permission(self, request, view, obj):
        return obj == request.user
