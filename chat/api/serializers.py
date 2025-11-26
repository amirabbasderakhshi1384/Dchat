from rest_framework import serializers
from chat.models import Conversation, Message
from account.api.serializers import UserSerializer


class ConversationSerializer(serializers.ModelSerializer):
    """
    Serializer for the `Conversation` model.

    - Includes a list of participants represented using the `UserSerializer`.
    - Provides the conversation ID and creation timestamp.
    - All fields are read-only.
    """
    participants = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ["id", "participants", "created_at"]


class CreateConversationSerializer(serializers.Serializer):
    """
    Serializer for creating a new conversation.

    - Accepts a single `user_id` field representing the target user.
    - Validates the input to ensure the user ID is provided.
    """
    user_id = serializers.IntegerField()

    def validate(self, data):
        user_id = data.get("user_id")
        if not user_id:
            raise serializers.ValidationError("The user ID field is required.")
        return data


class MessageSerializer(serializers.ModelSerializer):
    """
    Serializer for the `Message` model.

    - Represents the sender using the `UserSerializer`.
    - Includes fields for the conversation, message text, creation timestamp, and read status.
    - `sender` and `conversation` fields are read-only.
    """
    sender = UserSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ["id", "conversation", "sender", "text", "created_at", "is_read"]
        read_only_fields = ["sender", "conversation"]
