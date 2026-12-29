from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import ServiceRequest, Notification

@login_required
def accept_job(request, job_id):
    if request.user.role != 'electrician':
        messages.error(request, 'Only electricians can accept jobs')
        return redirect('home')
    
    job = get_object_or_404(ServiceRequest, id=job_id, status='pending')
    
    if job.expires_at and timezone.now() > job.expires_at:
        job.status = 'expired'
        job.save()
        messages.error(request, 'This job request has expired')
        return redirect('electrician:feed')
    
    profile = request.user.electrician_profile
    if not profile.is_available or profile.is_busy:
        messages.error(request, 'You are not available to accept jobs right now')
        return redirect('electrician:feed')
    
    job.electrician = request.user
    job.status = 'assigned'
    job.assigned_at = timezone.now()
    job.save()
    
    profile.is_busy = True
    profile.save()
    
    Notification.objects.create(
        user=job.customer,
        title='Job Accepted',
        message=f'Electrician {request.user.username} has accepted your request #{job.id}'
    )
    
    messages.success(request, f'Job #{job.id} accepted successfully!')
    return redirect('electrician:todo')

@login_required
def complete_job(request, job_id):
    job = get_object_or_404(ServiceRequest, id=job_id, electrician=request.user)
    
    if job.status == 'assigned':
        job.status = 'completed'
        job.completed_at = timezone.now()
        job.save()
        
        profile = request.user.electrician_profile
        profile.is_busy = False
        profile.total_jobs += 1
        profile.total_earnings += job.total_price
        profile.save()
        
        Notification.objects.create(
            user=job.customer,
            title='Job Completed',
            message=f'Your service request #{job.id} has been completed'
        )
        
        messages.success(request, 'Job marked as completed!')
    else:
        messages.error(request, 'Cannot complete this job')
    
    return redirect('electrician:todo')