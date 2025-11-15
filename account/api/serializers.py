from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from models import Accounts


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password]
    )
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = Accounts
        fields = ('email', 'username', 'password', 'password2')

    # -------------------------
    # Validate fields
    # -------------------------
    def validate(self, attrs):
        # چک کردن یکسان بودن رمز
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Passwords do not match."})

        return attrs
   
    # -------------------------
    # Create user
    # -------------------------
    def create(self, validated_data):
        validated_data.pop('password2')

        user = Accounts.objects.create_user(
            email=validated_data["email"],
            username=validated_data["username"],
            password=validated_data["password"]
        )

        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Accounts
        fields = ('id', 'email', 'username')
