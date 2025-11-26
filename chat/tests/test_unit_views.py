from rest_framework.test import APITestCase, APIRequestFactory, force_authenticate
from django.urls import reverse
from account.models import Account
from chat.models import Conversation, Message
from chat.api.views import (
    CreateConversationView,
    ConversationListView,
    SendMessageView,
    MessageListView,
    UnreadMessagesView,
    MarkMessagesAsReadView
)

class CreateConversationViewTests(APITestCase):

    def setUp(self):
        self.factory = APIRequestFactory()
        self.view = CreateConversationView.as_view()

        self.user1 = Account.objects.create_user(
            email="u1@test.com", username="u1", password="123"
        )
        self.user2 = Account.objects.create_user(
            email="u2@test.com", username="u2", password="123"
        )

    def test_create_new_conversation(self):
        data = {"user_id": self.user2.id}

        request = self.factory.post("/chat/create/", data, format="json")
        force_authenticate(request, user=self.user1)

        response = self.view(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Conversation.objects.count(), 1)
        conv = Conversation.objects.first()
        self.assertIn(self.user1, conv.participants.all())
        self.assertIn(self.user2, conv.participants.all())

    def test_get_existing_conversation(self):
        # existing conv
        conv = Conversation.objects.create()
        conv.participants.add(self.user1, self.user2)

        data = {"user_id": self.user2.id}
        request = self.factory.post("/chat/create/", data, format="json")
        force_authenticate(request, user=self.user1)

        response = self.view(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Conversation.objects.count(), 1)


class ConversationListViewTests(APITestCase):

    def setUp(self):
        self.factory = APIRequestFactory()
        self.view = ConversationListView.as_view()

        self.user = Account.objects.create_user(
            email="u@test.com", username="u", password="123"
        )

        self.conv1 = Conversation.objects.create()
        self.conv1.participants.add(self.user)

    def test_list_conversations(self):
        request = self.factory.get("/chat/conversations/")
        force_authenticate(request, user=self.user)

        response = self.view(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)



class SendMessageViewTests(APITestCase):

    def setUp(self):
        self.factory = APIRequestFactory()
        self.view = SendMessageView.as_view()

        self.user1 = Account.objects.create_user(email="1@test.com", username="u1", password="123")
        self.user2 = Account.objects.create_user(email="2@test.com", username="u2", password="123")

        self.conv = Conversation.objects.create()
        self.conv.participants.add(self.user1, self.user2)

    def test_send_message(self):
        data = {"text": "Hello!"}

        request = self.factory.post("/chat/send/1/", data, format="json")
        force_authenticate(request, user=self.user1)

        response = self.view(request, conversation_id=self.conv.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Message.objects.count(), 1)
        message = Message.objects.first()
        self.assertEqual(message.text, "Hello!")
        self.assertEqual(message.sender, self.user1)


class MessageListViewTests(APITestCase):

    def setUp(self):
        self.factory = APIRequestFactory()
        self.view = MessageListView.as_view()

        self.user1 = Account.objects.create_user(email="1@test.com", username="u1", password="123")
        self.user2 = Account.objects.create_user(email="2@test.com", username="u2", password="123")

        self.conv = Conversation.objects.create()
        self.conv.participants.add(self.user1, self.user2)

        Message.objects.create(conversation=self.conv, sender=self.user1, text="Hello")

    def test_get_messages(self):
        request = self.factory.get("/chat/messages/")
        force_authenticate(request, user=self.user1)

        response = self.view(request, conversation_id=self.conv.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

class UnreadMessagesViewTests(APITestCase):

    def setUp(self):
        self.factory = APIRequestFactory()
        self.view = UnreadMessagesView.as_view()

        self.user1 = Account.objects.create_user(email="1@test.com", username="u1", password="123")
        self.user2 = Account.objects.create_user(email="2@test.com", username="u2", password="123")

        self.conv = Conversation.objects.create()
        self.conv.participants.add(self.user1, self.user2)

        Message.objects.create(
            conversation=self.conv, sender=self.user2, text="New message", is_read=False
        )

    def test_unread_messages(self):
        request = self.factory.get("/chat/unread/")
        force_authenticate(request, user=self.user1)

        response = self.view(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
