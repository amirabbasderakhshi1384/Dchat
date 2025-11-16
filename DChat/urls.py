from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
    openapi.Info(
        title="Chatbot API",
        default_version='v1',
        description="مستندات API پروژه چت بات"
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # -------------------------
    # Accounts API
    # -------------------------
    path('api/account/', include('account.api.urls')),

    # -------------------------
    # Conversation API (Chat App)
    # -------------------------
    path('api/chat/', include('chat.api.urls')),


    # -------------------------
    # Swagger / Redoc
    # -------------------------
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]
