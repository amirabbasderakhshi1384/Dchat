from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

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
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={'text': openapi.Schema(type=openapi.TYPE_STRING)},
            required=['text']
        ),
        responses={200: MessageSerializer}
    )
    def post(self, request, conversation_id):
        try:
            conversation = Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            return Response({"error": "Conversation not found"}, status=404)

        if request.user not in conversation.participants.all():
            return Response({"error": "Not allowed"}, status=403)

        message = Message.objects.create(
            conversation=conversation,
            sender=request.user,
            text=request.data["text"]
        )

        return Response(MessageSerializer(message).data)



# List Messages

class MessageListView(APIView):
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
    def get(self, request, conversation_id):
        try:
            conversation = Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            return Response({"error": "Conversation not found"}, status=404)

        if request.user not in conversation.participants.all():
            return Response({"error": "Not allowed"}, status=403)

        messages = conversation.messages.order_by("-created_at")
        paginator = StandardResultsSetPagination()
        result_page = paginator.paginate_queryset(messages, request)
        serializer = MessageSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)



class UnreadMessagesView(APIView):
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
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Message.objects.filter(
            conversation__participants=request.user,
            is_read=False
        ).exclude(sender=request.user).update(is_read=True)

        return Response({"status": "all messages marked as read"})
