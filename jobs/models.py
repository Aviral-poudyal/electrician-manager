from django.db import models
from django.conf import settings
from django.utils import timezone

class ServiceRequest(models.Model):
    PRIORITY_CHOICES = (
        ('normal', '🟢 Normal (3-5 days)'),
        ('urgent', '🟡 Urgent (24-48 hours)'),
        ('emergency', '🔴 Emergency (2-4 hours)'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('enroute', 'On The Way'),
        ('working', 'Working'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='customer_requests')
    electrician = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal')
    problem_type = models.CharField(max_length=100)
    description = models.TextField()
    location_lat = models.DecimalField(max_digits=9, decimal_places=6)
    location_lng = models.DecimalField(max_digits=9, decimal_places=6)
    address = models.TextField()
    available_date = models.DateField(null=True, blank=True)
    available_time_slot = models.CharField(max_length=50, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    assigned_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Pricing fields
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extra_parts_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extra_labour_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extra_description = models.TextField(blank=True, null=True)
    final_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # ✅ Cancel Reason Fields
    cancel_reason = models.TextField(blank=True, null=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"#{self.id} - {self.priority} - Rs {self.price}"


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Notification for {self.user.username}"


class Rating(models.Model):
    request = models.OneToOneField(ServiceRequest, on_delete=models.CASCADE, related_name='rating')
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='given_ratings')
    electrician = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_ratings')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=5)
    review = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Rating: {self.rating}/5 for #{self.request.id}"