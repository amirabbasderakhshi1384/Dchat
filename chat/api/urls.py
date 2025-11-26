from django.urls import path
from chat.api.views import (
    CreateConversationView,
    ConversationListView,
    SendMessageView,
    MessageListView,
    UnreadMessagesView,
    MarkMessagesAsReadView ,
    DeleteMessageView
)

urlpatterns = [
    path('', ConversationListView.as_view()),  # لیست کانورسیشن‌ها
    path('create/', CreateConversationView.as_view()),  # ساخت کانورسیشن
    path('<int:conversation_id>/messages/', MessageListView.as_view()),  # دریافت پیام‌ها
    path('<int:conversation_id>/send/', SendMessageView.as_view()),  # ارسال پیام
    path('notifications/unread/', UnreadMessagesView.as_view()),  # دریافت پیام‌های جدید
    path('notifications/read/', MarkMessagesAsReadView.as_view()),  # علامت‌زدن پیام‌ها به عنوان خوانده شده
    path("messages/<int:message_id>/delete/", DeleteMessageView.as_view(), name="delete-message"),



]
