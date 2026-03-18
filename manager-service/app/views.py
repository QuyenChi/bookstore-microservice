from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from .models import Manager
from .serializers import ManagerSerializer, LoginSerializer


class EmployeeListCreate(APIView):
    """GET all managers / POST create new manager."""

    def get(self, request):
        employees = Manager.objects.select_related('user').all()
        serializer = ManagerSerializer(employees, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ManagerSerializer(data=request.data)
        if serializer.is_valid():
            employee = serializer.save()
            return Response(ManagerSerializer(employee).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmployeeDetail(APIView):
    """GET single manager."""

    def get(self, request, pk):
        try:
            employee = Manager.objects.select_related('user').get(pk=pk)
            serializer = ManagerSerializer(employee)
            return Response(serializer.data)
        except Manager.DoesNotExist:
            return Response({'error': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)


class CustomerLogin(APIView):
    """Compatibility endpoint retained for old clients."""

    def post(self, request):
        return Response({'error': 'Customer login is not available in manager-service'}, status=status.HTTP_404_NOT_FOUND)


class EmployeeLogin(APIView):
    """Authenticate manager credentials and return profile info."""

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        user = authenticate(username=username, password=password)

        if user is None:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        if not hasattr(user, 'manager_profile'):
            return Response({'error': 'Not an employee account'}, status=status.HTTP_403_FORBIDDEN)

        employee = user.manager_profile
        return Response({
            'authenticated': True,
            'role': 'employee',
            'user_id': user.id,
            'employee_id': employee.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'position': employee.role,
            'department': employee.department,
            'phone': employee.phone,
        })
