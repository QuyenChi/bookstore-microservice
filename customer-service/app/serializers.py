from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Customer, Employee, CustomerTier


class UserSerializer(serializers.ModelSerializer):
    get_full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'get_full_name']

    def get_get_full_name(self, obj):
        full = f"{obj.first_name} {obj.last_name}".strip()
        return full if full else obj.username


class CustomerTierSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerTier
        fields = ['id', 'tier_name', 'min_total_spent', 'discount_percent', 'description']


class EmployeeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    username = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True)
    first_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    last_name = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Employee
        fields = ['id', 'user', 'username', 'email', 'password', 'first_name', 'last_name',
                  'position', 'phone', 'hire_date']
        read_only_fields = ['id', 'hire_date']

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
        employee = Employee.objects.create(user=user, **validated_data)
        return employee


class CustomerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    username = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True)
    first_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    last_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    current_tier = CustomerTierSerializer(read_only=True)
    discount_percent = serializers.SerializerMethodField()

    class Meta:
        model = Customer
        fields = ['id', 'user', 'username', 'email', 'password', 'first_name', 'last_name',
                  'phone', 'address', 'city', 'postal_code', 'country', 'date_of_birth', 
                  'created_at', 'total_spent', 'current_tier', 'discount_percent']
        read_only_fields = ['id', 'created_at', 'total_spent']

    def get_discount_percent(self, obj):
        if obj.current_tier:
            return obj.current_tier.discount_percent
        return 0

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
        customer = Customer.objects.create(user=user, **validated_data)
        return customer


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
