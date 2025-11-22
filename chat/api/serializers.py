from rest_framework import serializers
from chat.models import Conversation, Message
from account.api.serializers import UserSerializer


class ConversationSerializer(serializers.ModelSerializer):
    participants = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ["id", "participants", "created_at"]


class CreateConversationSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()


class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ["id", "conversation", "sender", "text", "created_at", "is_read"]
        read_only_fields = ["sender", "conversation"]
