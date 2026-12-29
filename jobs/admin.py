from django.contrib import admin
from .models import ServiceRequest, Notification

@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'electrician', 'priority', 'status', 'price', 'final_total', 'created_at')
    list_filter = ('priority', 'status')
    search_fields = ('customer__username', 'problem_type')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'title', 'is_read', 'created_at')
    list_filter = ('is_read',)