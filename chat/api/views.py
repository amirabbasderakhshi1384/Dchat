from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from chat.api.permissions import IsConversationParticipant
from account.models import Account
from chat.models import Conversation, Message
from chat.api.serializers import (
    ConversationSerializer,
    MessageSerializer,
    CreateConversationSerializer
)
from chat.api.pagination import StandardResultsSetPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


# -----------------------------
# Create or Get Conversation
# -----------------------------
class CreateConversationView(APIView):
    """
    Handles the creation of a new conversation or retrieves an existing one.

    - Requires authentication.
    - Accepts a user ID to start a conversation with.
    - If a conversation already exists between the authenticated user and the target user, it is returned.
    - Otherwise, a new conversation is created.
    """
    permission_classes = [IsAuthenticated,]

    @swagger_auto_schema(
        request_body=CreateConversationSerializer,
        responses={200: ConversationSerializer}
    )
    def post(self, request):
        serializer = CreateConversationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target_user_id = serializer.validated_data["user_id"]

        
        try:
            other_user = Account.objects.get(id=target_user_id)
        except Account.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

       
        conversation = (
            Conversation.objects
            .filter(participants=request.user)
            .filter(participants=other_user)
            .first()
        )

        if not conversation:
            conversation = Conversation.objects.create()
            conversation.participants.add(request.user, other_user)

        return Response(ConversationSerializer(conversation).data)
        

# -----------------------------
# List Conversations
# -----------------------------
class ConversationListView(APIView):
    """
    Retrieves a paginated list of conversations for the authenticated user.

    - Requires authentication.
    - Supports pagination with `page` and `page_size` query parameters.
    - Returns conversations ordered by creation date (most recent first).
    """
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'page',
                openapi.IN_QUERY,
                description="شماره صفحه",
                type=openapi.TYPE_INTEGER
            ),
            openapi.Parameter(
                'page_size',
                openapi.IN_QUERY,
                description="تعداد آیتم در هر صفحه",
                type=openapi.TYPE_INTEGER
            ),
        ],
        responses={200: ConversationSerializer(many=True)}
    )
    def get(self, request):
        conversations = request.user.conversations.all().order_by("-created_at")
        paginator = StandardResultsSetPagination()
        result_page = paginator.paginate_queryset(conversations, request)
        serializer = ConversationSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)
# -----------------------------
# Send Message
# -----------------------------
class SendMessageView(APIView):
    """
    Allows an authenticated user to send a message in a conversation.

    - Requires authentication and conversation participation.
    - Accepts the conversation ID and message text.
    - Creates a new message in the specified conversation.
    """
    permission_classes = [IsAuthenticated, IsConversationParticipant]

    @swagger_auto_schema(...)
    def post(self, request, conversation_id):
        conversation = Conversation.objects.get(id=conversation_id)
        self.check_object_permissions(request, conversation)

        message = Message.objects.create(
            conversation=conversation,
            sender=request.user,
            text=request.data["text"]
        )

        return Response(MessageSerializer(message).data)


# List Messages
class MessageListView(APIView):
    """
    Retrieves a paginated list of messages in a conversation.

    - Requires authentication and conversation participation.
    - Supports pagination with `page` and `page_size` query parameters.
    - Returns messages ordered by creation date (most recent first).
    """
    permission_classes = [IsAuthenticated, IsConversationParticipant]

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'page',
                openapi.IN_QUERY,
                description="شماره صفحه",
                type=openapi.TYPE_INTEGER
            ),
            openapi.Parameter(
                'page_size',
                openapi.IN_QUERY,
                description="تعداد آیتم در هر صفحه",
                type=openapi.TYPE_INTEGER
            ),
        ],
        responses={200: MessageSerializer(many=True)}
    )
    def get(self, request, conversation_id):
        conversation = Conversation.objects.get(id=conversation_id)
        self.check_object_permissions(request, conversation)

        messages = conversation.messages.order_by("-created_at")
        paginator = StandardResultsSetPagination()
        result_page = paginator.paginate_queryset(messages, request)
        serializer = MessageSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)



class UnreadMessagesView(APIView):
    """
    Retrieves a paginated list of unread messages for the authenticated user.

    - Requires authentication.
    - Supports pagination with `page` and `page_size` query parameters.
    - Excludes messages sent by the authenticated user.
    """
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'page',
                openapi.IN_QUERY,
                description="شماره صفحه",
                type=openapi.TYPE_INTEGER
            ),
            openapi.Parameter(
                'page_size',
                openapi.IN_QUERY,
                description="تعداد آیتم در هر صفحه",
                type=openapi.TYPE_INTEGER
            ),
        ],
        responses={200: MessageSerializer(many=True)}
    )
    def get(self, request):
        unread_messages = Message.objects.filter(
            conversation__participants=request.user,
            is_read=False
        ).exclude(sender=request.user).order_by("-created_at")

        paginator = StandardResultsSetPagination()
        result_page = paginator.paginate_queryset(unread_messages, request)
        serializer = MessageSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)
    
    
class MarkMessagesAsReadView(APIView):
    """
    Marks all unread messages for the authenticated user as read.

    - Requires authentication.
    - Excludes messages sent by the authenticated user.
    - Updates the `is_read` status of all unread messages.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Message.objects.filter(
            conversation__participants=request.user,
            is_read=False
        ).exclude(sender=request.user).update(is_read=True)

        return Response({"status": "all messages marked as read"})
    
class DeleteMessageView(APIView):
    """
    Soft delete a message.
    - Only the sender can delete the message.
    - is_deleted = True
    - text will be hidden through serializer
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, message_id):
        try:
            message = Message.objects.get(id=message_id)
        except Message.DoesNotExist:
            return Response({"error": "Message not found"}, status=404)

        # فقط فرستنده پیام اجازه حذف دارد
        if message.sender != request.user:
            return Response({"error": "Not allowed"}, status=403)

        # Soft Delete
        message.is_deleted = True
        message.text = ""
        message.save()

        return Response({"status": "Message deleted successfully"})
