from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .models import Customer, Employee, CustomerTier
from .serializers import CustomerSerializer, EmployeeSerializer, LoginSerializer, CustomerTierSerializer
import requests


class CustomerListCreate(APIView):
    """GET all customers / POST create new customer"""

    def get(self, request):
        customers = Customer.objects.all()
        serializer = CustomerSerializer(customers, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CustomerSerializer(data=request.data)
        if serializer.is_valid():
            customer = serializer.save()
            return Response(CustomerSerializer(customer).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomerDetail(APIView):
    """GET / PUT / DELETE single customer"""

    def get_object(self, pk):
        try:
            return Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return None

    def get(self, request, pk):
        customer = self.get_object(pk)
        if not customer:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CustomerSerializer(customer)
        return Response(serializer.data)

    def put(self, request, pk):
        customer = self.get_object(pk)
        if not customer:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CustomerSerializer(customer, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        customer = self.get_object(pk)
        if not customer:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)
        customer.user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CustomerByUsername(APIView):
    """GET customer by username"""

    def get(self, request, username):
        try:
            user = User.objects.get(username=username)
            customer = user.customer_profile
            serializer = CustomerSerializer(customer)
            return Response(serializer.data)
        except (User.DoesNotExist, Customer.DoesNotExist):
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)


class EmployeeListCreate(APIView):
    """GET all employees / POST create new employee"""

    def get(self, request):
        employees = Employee.objects.all()
        serializer = EmployeeSerializer(employees, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = EmployeeSerializer(data=request.data)
        if serializer.is_valid():
            employee = serializer.save()
            return Response(EmployeeSerializer(employee).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmployeeDetail(APIView):
    """GET single employee"""

    def get(self, request, pk):
        try:
            employee = Employee.objects.get(pk=pk)
            serializer = EmployeeSerializer(employee)
            return Response(serializer.data)
        except Employee.DoesNotExist:
            return Response({'error': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)


class CustomerLogin(APIView):
    """Authenticate customer credentials, return user info"""

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        user = authenticate(username=username, password=password)

        if user is None:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        if not hasattr(user, 'customer_profile'):
            return Response({'error': 'Not a customer account'}, status=status.HTTP_403_FORBIDDEN)

        customer = user.customer_profile
        return Response({
            'authenticated': True,
            'role': 'customer',
            'user_id': user.id,
            'customer_id': customer.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
        })


class EmployeeLogin(APIView):
    """Authenticate employee credentials, return user info"""

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        user = authenticate(username=username, password=password)

        if user is None:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        if not hasattr(user, 'employee_profile'):
            return Response({'error': 'Not an employee account'}, status=status.HTTP_403_FORBIDDEN)

        employee = user.employee_profile
        return Response({
            'authenticated': True,
            'role': 'employee',
            'user_id': user.id,
            'employee_id': employee.id,
            'username': user.username,
            'email': user.email,
            'position': employee.position,
        })


# ─── Customer Tier Management ───────────────────────────────────────────────────

class CustomerTierListCreate(APIView):
    """GET all tiers / POST create new tier"""

    def get(self, request):
        tiers = CustomerTier.objects.all()
        serializer = CustomerTierSerializer(tiers, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CustomerTierSerializer(data=request.data)
        if serializer.is_valid():
            tier = serializer.save()
            return Response(CustomerTierSerializer(tier).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomerTierDetail(APIView):
    """GET / PUT / DELETE single tier"""

    def get_object(self, pk):
        try:
            return CustomerTier.objects.get(pk=pk)
        except CustomerTier.DoesNotExist:
            return None

    def get(self, request, pk):
        tier = self.get_object(pk)
        if not tier:
            return Response({'error': 'Tier not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CustomerTierSerializer(tier)
        return Response(serializer.data)

    def put(self, request, pk):
        tier = self.get_object(pk)
        if not tier:
            return Response({'error': 'Tier not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CustomerTierSerializer(tier, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        tier = self.get_object(pk)
        if not tier:
            return Response({'error': 'Tier not found'}, status=status.HTTP_404_NOT_FOUND)
        tier.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CustomerUpdateTotalSpent(APIView):
    """POST /customers/{id}/update-total/ - Update customer's total spent and check for tier upgrade"""

    def post(self, request, pk):
        """Add amount to customer's total spent and upgrade tier if needed"""
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)

        amount = request.data.get('amount', 0)
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            return Response({'error': 'Invalid amount'}, status=status.HTTP_400_BAD_REQUEST)

        if amount <= 0:
            return Response({'error': 'Amount must be positive'}, status=status.HTTP_400_BAD_REQUEST)

        # Update total spent
        customer.total_spent += amount
        customer.save()

        # Check and upgrade tier
        old_tier = customer.current_tier
        customer.update_tier()
        customer.refresh_from_db()

        return Response({
            'customer_id': customer.id,
            'total_spent': float(customer.total_spent),
            'previous_tier': CustomerTierSerializer(old_tier).data if old_tier else None,
            'current_tier': CustomerTierSerializer(customer.current_tier).data if customer.current_tier else None,
            'tier_upgraded': customer.current_tier != old_tier if old_tier else (customer.current_tier is not None),
        })


class CustomerGetTier(APIView):
    """GET /customers/{id}/tier/ - Get customer's current tier and discount"""

    def get(self, request, pk):
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)

        tier_data = None
        if customer.current_tier:
            tier_data = CustomerTierSerializer(customer.current_tier).data

        # Also return all available tiers for reference
        all_tiers = CustomerTierSerializer(CustomerTier.objects.all(), many=True).data

        return Response({
            'customer_id': customer.id,
            'total_spent': float(customer.total_spent),
            'current_tier': tier_data,
            'discount_percent': float(customer.current_tier.discount_percent) if customer.current_tier else 0,
            'available_tiers': all_tiers,
        })


class CustomerSyncTotalSpent(APIView):
    """POST /customers/{id}/sync-total/ - Sync total_spent from delivered orders (order-service)"""

    def post(self, request, pk):
        """Recalculate total_spent from order-service delivered orders"""
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)

        import os
        order_service_url = os.environ.get('ORDER_SERVICE_URL', 'http://order-service:8000')
        try:
            r = requests.get(
                f"{order_service_url}/orders/",
                params={'customer_id': customer.id, 'delivered_total_only': '1'},
                timeout=5
            )
            if r.status_code != 200:
                return Response({'error': 'Could not fetch orders'}, status=status.HTTP_502_BAD_GATEWAY)
            data = r.json()
            new_total = float(data.get('delivered_total', 0))
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_502_BAD_GATEWAY)

        customer.total_spent = new_total
        customer.save()
        customer.update_tier()
        customer.refresh_from_db()

        tier_data = CustomerTierSerializer(customer.current_tier).data if customer.current_tier else None
        return Response({
            'customer_id': customer.id,
            'total_spent': float(customer.total_spent),
            'current_tier': tier_data,
        })
