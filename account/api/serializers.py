from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from account.models import Account


class RegisterSerializer(serializers.ModelSerializer):
    """_summary_

    Args:
        serializers (_type_): _description_

    Raises:
        serializers.ValidationError: _description_

    Returns:
        _type_: _description_
    """
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = Account
        fields = ('email', 'username', 'password', 'password2')

    def validate(self, attrs):
        """_summary_

        Args:
            attrs (_type_): _description_

        Raises:
            serializers.ValidationError: _description_

        Returns:
            _type_: _description_
        """
        
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        """_summary_

        Args:
            validated_data (_type_): _description_

        Returns:
            _type_: _description_
        """
        
        validated_data.pop('password2')

        
        user = Account.objects.create(
            email=validated_data['email'],
            username=validated_data['username'],
        )

       
        user.set_password(validated_data['password'])
        user.save()
        return user
class UserSerializer(serializers.ModelSerializer):
    """_summary_

    Args:
        serializers (_type_): _description_
    """
    class Meta:
        model = Account
        fields = ('id', 'email', 'username')

