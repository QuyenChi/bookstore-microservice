from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    get_status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ['payment_date']
