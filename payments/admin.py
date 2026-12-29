from django.contrib import admin
from .models import Invoice, Payment

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'request', 'total_amount', 'paid_amount', 'payment_status', 'created_at')
    list_filter = ('payment_status', 'created_at')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('invoice', 'amount', 'method', 'status', 'paid_at')
    list_filter = ('method', 'status')