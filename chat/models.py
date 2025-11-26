from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL


class Conversation(models.Model):
    """
    Represents a conversation between multiple participants.

    Fields:
    - `participants`: A many-to-many relationship with the `User` model, representing users in the conversation.
    - `created_at`: The timestamp when the conversation was created.

    Methods:
    - `__str__`: Returns a string representation of the conversation, listing participant emails.
    """
    participants = models.ManyToManyField(User, related_name="conversations")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        users = ", ".join([p.email for p in self.participants.all()])
        return f"Conversation ({users})"


class Message(models.Model):
    """
    Represents a message within a conversation.

    Fields:
    - `conversation`: A foreign key to the `Conversation` model, linking the message to a conversation.
    - `sender`: A foreign key to the `User` model, representing the user who sent the message.
    - `text`: The content of the message.
    - `created_at`: The timestamp when the message was created.
    - `is_read`: A boolean indicating whether the message has been read.

    Methods:
    - `__str__`: Returns a string representation of the message, showing the sender's email and a preview of the text.
    """
    conversation = models.ForeignKey(
        Conversation,
        related_name="messages",
        on_delete=models.CASCADE
    )
    sender = models.ForeignKey(
        User,
        related_name="sent_messages",
        on_delete=models.CASCADE
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.sender.email}: {self.text[:20]}"