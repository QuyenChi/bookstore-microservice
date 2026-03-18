from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from .models import Staff
from .serializers import StaffSerializer, LoginSerializer


class EmployeeListCreate(APIView):
    """GET all staff / POST create new staff."""

    def get(self, request):
        employees = Staff.objects.select_related('user').all()
        serializer = StaffSerializer(employees, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = StaffSerializer(data=request.data)
        if serializer.is_valid():
            employee = serializer.save()
            return Response(StaffSerializer(employee).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmployeeDetail(APIView):
    """GET single staff member."""

    def get(self, request, pk):
        try:
            employee = Staff.objects.select_related('user').get(pk=pk)
            serializer = StaffSerializer(employee)
            return Response(serializer.data)
        except Staff.DoesNotExist:
            return Response({'error': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)


class CustomerLogin(APIView):
    """Compatibility endpoint retained for old clients."""

    def post(self, request):
        return Response({'error': 'Customer login is not available in staff-service'}, status=status.HTTP_404_NOT_FOUND)


class EmployeeLogin(APIView):
    """Authenticate staff credentials and return profile info."""

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        user = authenticate(username=username, password=password)

        if user is None:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        if not hasattr(user, 'staff_profile'):
            return Response({'error': 'Not an employee account'}, status=status.HTTP_403_FORBIDDEN)

        employee = user.staff_profile
        return Response({
            'authenticated': True,
            'role': 'employee',
            'user_id': user.id,
            'employee_id': employee.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'position': employee.position,
            'phone': employee.phone,
        })
