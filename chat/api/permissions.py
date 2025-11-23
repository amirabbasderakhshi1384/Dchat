from rest_framework.permissions import BasePermission

class IsConversationParticipant(BasePermission):
    message = "You are not a participant in this conversation."

    def has_object_permission(self, request, view, obj):
        return request.user in obj.participants.all()


class IsMessageConversationParticipant(BasePermission):
    message = "You are not allowed to access messages in this conversation."

    def has_object_permission(self, request, view, obj):
        return request.user in obj.conversation.participants.all()