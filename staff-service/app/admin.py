from django.contrib import admin
from .models import Staff

@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['user', 'position', 'hire_date', 'phone']
    list_filter = ['position', 'hire_date']
    search_fields = ['user__username', 'user__email', 'phone']

# Staff service only handles staff - Customer/Employee models removed
