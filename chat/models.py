from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL


class Conversation(models.Model):
    participants = models.ManyToManyField(User, related_name="conversations")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        users = ", ".join([p.email for p in self.participants.all()])
        return f"Conversation ({users})"


# class Message(models.Model):
#     conversation = models.ForeignKey(
#         Conversation,
#         related_name="messages",
#         on_delete=models.CASCADE
#     )
#     sender = models.ForeignKey(
#         User,
#         related_name="sent_messages",
#         on_delete=models.CASCADE
#     )
#     text = models.TextField()
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"{self.sender.email}: {self.text[:20]}"
class Message(models.Model):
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

    
    is_deleted = models.BooleanField(default=False)

    def delete_message(self):
        """
        Soft delete the message.
        """
        self.text = "پیام پاک شد"
        self.is_deleted = True
        self.save()

    def __str__(self):
        return f"{self.sender.email}: {self.text[:20]}"
    