from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from django.utils import timezone
from .models import ShippingMethod, Shipment, ShipmentUpdate
from .serializers import ShippingMethodSerializer, ShipmentSerializer, ShipmentUpdateSerializer
import requests
from datetime import timedelta
import uuid


def get_order_info(order_id):
    """Fetch order info from order-service"""
    try:
        r = requests.get(f"{settings.ORDER_SERVICE_URL}/orders/{order_id}/", timeout=5)
        if r.status_code == 200:
            return r.json()
    except requests.RequestException:
        pass
    return None


class ShippingMethodList(APIView):
    """GET shipping methods"""
    def get(self, request):
        methods = ShippingMethod.objects.all()
        serializer = ShippingMethodSerializer(methods, many=True)
        return Response(serializer.data)


class ShipmentListCreate(APIView):
    """GET shipments / POST create new shipment"""
    def get(self, request):
        shipments = Shipment.objects.all()
        order_id = request.GET.get('order_id')
        customer_id = request.GET.get('customer_id')
        status_filter = request.GET.get('status')
        if order_id:
            shipments = shipments.filter(order_id=order_id)
        if customer_id:
            shipments = shipments.filter(customer_id=customer_id)
        if status_filter:
            shipments = shipments.filter(status=status_filter)
        serializer = ShipmentSerializer(shipments, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        data = request.data.copy()
        order_id = data.get('order_id')
        if order_id and not get_order_info(order_id):
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        shipping_method_id = data.get('shipping_method_id') or data.get('shipping_method')
        if shipping_method_id:
            try:
                method = ShippingMethod.objects.get(id=shipping_method_id)
            except ShippingMethod.DoesNotExist:
                return Response({'error': 'Shipping method not found'}, status=status.HTTP_404_NOT_FOUND)
            data['shipping_method_id'] = method.id
            data['estimated_delivery'] = timezone.now() + timedelta(days=method.estimated_days)

        data['tracking_number'] = data.get('tracking_number') or f"TRACK_{uuid.uuid4().hex[:8].upper()}"
        serializer = ShipmentSerializer(data=data)
        if serializer.is_valid():
            serializer.save(estimated_delivery=data.get('estimated_delivery'))
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ShipmentDetail(APIView):
    """GET/PUT shipment by tracking number or ID"""
    def get_object(self, pk):
        try:
            if pk.isdigit():
                return Shipment.objects.get(pk=pk)
            return Shipment.objects.get(tracking_number=pk)
        except Shipment.DoesNotExist:
            return None

    def get(self, request, pk):
        shipment = self.get_object(pk)
        if shipment:
            serializer = ShipmentSerializer(shipment)
            return Response(serializer.data)
        return Response({'error': 'Shipment not found'}, status=status.HTTP_404_NOT_FOUND)

    def put(self, request, pk):
        shipment = self.get_object(pk)
        if shipment:
            serializer = ShipmentSerializer(shipment, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response({'error': 'Shipment not found'}, status=status.HTTP_404_NOT_FOUND)


class ShipmentStatusUpdate(APIView):
    """PATCH shipment status and record a tracking update."""

    def patch(self, request, shipment_id):
        try:
            shipment = Shipment.objects.get(pk=shipment_id)
        except Shipment.DoesNotExist:
            return Response({'error': 'Shipment not found'}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        if not new_status:
            return Response({'error': 'status is required'}, status=status.HTTP_400_BAD_REQUEST)

        shipment.status = new_status
        if new_status == 'picked_up' and shipment.pickup_date is None:
            shipment.pickup_date = timezone.now()
        if new_status == 'delivered' and shipment.actual_delivery is None:
            shipment.actual_delivery = timezone.now()
        shipment.save()

        update = ShipmentUpdate.objects.create(
            shipment=shipment,
            status=new_status,
            location=request.data.get('location', ''),
            message=request.data.get('message', ''),
        )
        return Response(ShipmentUpdateSerializer(update).data, status=status.HTTP_201_CREATED)
