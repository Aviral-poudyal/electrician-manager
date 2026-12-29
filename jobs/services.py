from django.db import transaction
from django.utils import timezone

class FirstComeFirstServeAssignment:
    
    @staticmethod
    def assign_job(request_id, electrician_user):
        with transaction.atomic():
            from .models import ServiceRequest
            
            try:
                job = ServiceRequest.objects.select_for_update().get(id=request_id)
            except ServiceRequest.DoesNotExist:
                return False, "Job not found", None
            
            if job.status != 'pending':
                return False, f"Job already {job.status}", None
            
            if job.expires_at and timezone.now() > job.expires_at:
                job.status = 'expired'
                job.save()
                return False, "Job request has expired", None
            
            profile = electrician_user.electrician_profile
            if not profile.is_available or profile.is_busy:
                return False, "You are not available right now", None
            
            job.electrician = electrician_user
            job.status = 'assigned'
            job.assigned_at = timezone.now()
            job.save()
            
            profile.is_busy = True
            profile.save()
            
            return True, "Job assigned successfully", job