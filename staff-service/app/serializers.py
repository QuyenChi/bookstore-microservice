from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Staff


class UserSerializer(serializers.ModelSerializer):
    get_full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'get_full_name']

    def get_get_full_name(self, obj):
        full = f"{obj.first_name} {obj.last_name}".strip()
        return full if full else obj.username


class StaffSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    username = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True)
    first_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    last_name = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Staff
        fields = ['id', 'user', 'username', 'email', 'password', 'first_name', 'last_name',
                  'position', 'hire_date', 'salary', 'phone']

    def create(self, validated_data):
        username = validated_data.pop('username')
        email = validated_data.pop('email')
        password = validated_data.pop('password')
        first_name = validated_data.pop('first_name', '')
        last_name = validated_data.pop('last_name', '')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        staff = Staff.objects.create(user=user, **validated_data)
        return staff


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
