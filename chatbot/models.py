from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

class ChatMessage(models.Model):
    # ✅ User (null allowed for guests)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='chat_messages',
        null=True,
        blank=True
    )
    
    # ✅ Session tracking for guests
    session_id = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        db_index=True,
        help_text="Session ID for guest users"
    )
    
    # ✅ Message content
    message = models.TextField(
        help_text="User's message"
    )
    response = models.TextField(
        help_text="Bot's response"
    )
    
    # ✅ Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    # ✅ Read status
    is_read = models.BooleanField(
        default=False,
        db_index=True
    )
    
    # ✅ User role tracking
    USER_ROLES = (
        ('customer', 'Customer'),
        ('electrician', 'Electrician'),
        ('admin', 'Admin'),
        ('guest', 'Guest'),
    )
    user_role = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        choices=USER_ROLES,
        default='guest',
        db_index=True
    )
    
    # ✅ Intent tracking
    intent = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        db_index=True,
        help_text="Detected intent of the message"
    )
    
    # ✅ Feedback
    is_helpful = models.BooleanField(
        null=True, 
        blank=True,
        help_text="Did the user find this response helpful?"
    )
    
    # ✅ Rating (1-5 stars)
    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="User rating for the response (1-5 stars)"
    )
    
    # ✅ Message type
    MESSAGE_TYPES = (
        ('text', 'Text'),
        ('quick_reply', 'Quick Reply'),
        ('file', 'File Upload'),
        ('voice', 'Voice Message'),
    )
    message_type = models.CharField(
        max_length=20,
        choices=MESSAGE_TYPES,
        default='text'
    )
    
    # ✅ New: Conversation ID (for grouping messages)
    conversation_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        db_index=True,
        help_text="ID to group messages in a conversation"
    )
    
    # ✅ New: Response time (in seconds)
    response_time = models.FloatField(
        null=True,
        blank=True,
        help_text="Time taken to generate response in seconds"
    )
    
    # ✅ New: User IP address (for analytics)
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="User's IP address"
    )
    
    # ✅ New: User agent (for analytics)
    user_agent = models.TextField(
        blank=True,
        null=True,
        help_text="User's browser/device information"
    )
    
    def __str__(self):
        if self.user:
            return f"{self.user.username}: {self.message[:50]}"
        return f"Guest ({self.session_id}): {self.message[:50]}"
    
    def mark_as_read(self):
        """Mark message as read"""
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read'])
    
    def mark_as_helpful(self):
        """Mark message as helpful"""
        self.is_helpful = True
        self.save(update_fields=['is_helpful'])
    
    def mark_as_not_helpful(self):
        """Mark message as not helpful"""
        self.is_helpful = False
        self.save(update_fields=['is_helpful'])
    
    def get_message_preview(self, length=50):
        """Get preview of message"""
        if len(self.message) > length:
            return self.message[:length] + '...'
        return self.message
    
    def get_response_preview(self, length=50):
        """Get preview of response"""
        if len(self.response) > length:
            return self.response[:length] + '...'
        return self.response
    
    def get_rating_display(self):
        """Get star display for rating"""
        if self.rating:
            return '⭐' * self.rating
        return None
    
    def is_from_electrician(self):
        """Check if message is from electrician"""
        return self.user_role == 'electrician'
    
    def is_from_customer(self):
        """Check if message is from customer"""
        return self.user_role == 'customer'
    
    def is_guest(self):
        """Check if message is from guest"""
        return self.user_role == 'guest'
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['session_id', 'created_at']),
            models.Index(fields=['user_role', 'created_at']),
            models.Index(fields=['is_read', 'created_at']),
            models.Index(fields=['intent']),
            models.Index(fields=['conversation_id', 'created_at']),
            models.Index(fields=['user_role', 'intent']),
        ]
        verbose_name = 'Chat Message'
        verbose_name_plural = 'Chat Messages'