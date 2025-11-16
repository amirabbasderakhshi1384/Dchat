from django.urls import path
from chat.api.views import (
    CreateConversationView,
    ConversationListView,
    SendMessageView,
    MessageListView
)

urlpatterns = [
    path('', ConversationListView.as_view()),  # لیست کانورسیشن‌ها
    path('create/', CreateConversationView.as_view()),  # ساخت کانورسیشن
    path('<int:conversation_id>/messages/', MessageListView.as_view()),  # دریافت پیام‌ها
    path('<int:conversation_id>/send/', SendMessageView.as_view()),  # ارسال پیام
]
