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
    text = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = [
            "id",
            "conversation",
            "sender",
            "text",
            "created_at",
            "is_read",
            "is_deleted",
        ]
        read_only_fields = ["sender", "conversation", "is_deleted"]

    def get_text(self, obj):
        """if message delete user recive text """
        if obj.is_deleted:
            return "پیام پاک شد"
        return obj.text

