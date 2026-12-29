from django.db import models
from django.conf import settings



class ElectricianDocument(models.Model):
    """Additional documents for electrician"""
    electrician = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=50)
    document_file = models.FileField(upload_to='electrician_docs/', null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.electrician.username} - {self.document_type}"