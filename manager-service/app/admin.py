from django.contrib import admin
from .models import Manager

@admin.register(Manager)
class ManagerAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'department', 'hire_date', 'phone']
    list_filter = ['role', 'department', 'hire_date']
    search_fields = ['user__username', 'user__email', 'phone', 'department']

# Manager service only handles managers - Customer/Employee models removed
