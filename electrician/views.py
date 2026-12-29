from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from jobs.models import ServiceRequest, Rating, Notification
from accounts.models import ElectricianProfile
from jobs.utils import calculate_price
from math import radians, sin, cos, sqrt, atan2
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from django.db.models import Sum, Count, Avg
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in km with better precision"""
    if not all([lat1, lon1, lat2, lon2]):
        return Decimal('0.00')
    
    try:
        # Convert to float for math operations
        lat1, lon1, lat2, lon2 = map(float, [lat1, lon1, lat2, lon2])
        
        R = 6371  # Earth's radius in km
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        distance = R * c
        return Decimal(str(round(distance, 2)))
    except (ValueError, TypeError) as e:
        logger.error(f"Distance calculation error: {e}")
        return Decimal('0.00')

def get_electrician_profile(user):
    """Get or create electrician profile with default location"""
    try:
        profile = user.electrician_profile
    except ElectricianProfile.DoesNotExist:
        profile = ElectricianProfile.objects.create(
            user=user,
            current_lat=27.7172,  # Kathmandu default
            current_lng=85.3240
        )
    return profile

def get_default_location():
    """Return default Kathmandu coordinates"""
    return Decimal('27.7172'), Decimal('85.3240')

def calculate_job_priority_score(priority):
    """Calculate priority score for sorting"""
    priority_map = {'emergency': 1, 'urgent': 2, 'normal': 3}
    return priority_map.get(priority, 3)

def process_job_for_feed(job, electrician_lat, electrician_lng, max_distance=10, has_emergency=False):
    """Process a single job for feed with distance and price"""
    distance = haversine_distance(
        electrician_lat,
        electrician_lng,
        job.location_lat,
        job.location_lng
    )
    
    # Skip if beyond radius
    if distance > Decimal(str(max_distance)):
        return None
    
    price_data = calculate_price(job.priority)
    
    # ✅ Check if emergency job is locked
    is_emergency_locked = has_emergency and job.priority == 'emergency'
    
    return {
        'id': job.id,
        'priority': job.priority,
        'priority_score': calculate_job_priority_score(job.priority),
        'customer_name': job.customer.username,
        'customer_phone': getattr(job.customer, 'phone', 'No phone'),
        'problem_type': job.problem_type,
        'description': job.description[:50] + '...' if len(job.description) > 50 else job.description,
        'created_at': job.created_at,
        'distance': float(distance),
        'distance_display': f"{distance} km away" if distance > 0 else "Location not set",
        'price': price_data['price'],
        'price_display': f"Rs. {price_data['price']:,}",
        'is_emergency': job.priority == 'emergency',
        'is_emergency_locked': is_emergency_locked,  # ✅ For template
        'location_lat': float(job.location_lat) if job.location_lat else None,
        'location_lng': float(job.location_lng) if job.location_lng else None,
    }

def has_active_emergency(user):
    """Check if electrician has an active emergency job"""
    return ServiceRequest.objects.filter(
        electrician=user,
        priority='emergency'
    ).exclude(
        status__in=['completed', 'cancelled']
    ).exists()

# ==========================================
# MAIN VIEWS
# ==========================================

@login_required
def dashboard(request):
    """Electrician dashboard with live feed within 10km radius"""
    if request.user.role != 'electrician':
        messages.error(request, 'Access denied. Electricians only.')
        return redirect('home')
    
    # Get or create profile
    profile = get_electrician_profile(request.user)
    
    # Get current location with fallback
    current_lat = profile.current_lat if profile.current_lat else Decimal('27.7172')
    current_lng = profile.current_lng if profile.current_lng else Decimal('85.3240')
    
    # ========== STATISTICS ==========
    active_count = ServiceRequest.objects.filter(
        electrician=request.user
    ).exclude(
        status__in=['completed', 'cancelled']
    ).count()
    
    total_jobs = profile.total_jobs
    total_earnings = profile.total_earnings
    
    # ✅ Check if electrician has active emergency
    has_emergency = has_active_emergency(request.user)
    
    # ========== LIVE FEED WITH 10KM RADIUS ==========
    # Get pending jobs (limited for performance)
    pending_jobs = ServiceRequest.objects.filter(
        status='pending'
    ).select_related('customer').order_by('-created_at')[:20]
    
    feed_jobs = []
    for job in pending_jobs:
        job_data = process_job_for_feed(job, current_lat, current_lng, max_distance=10, has_emergency=has_emergency)
        if job_data:
            feed_jobs.append(job_data)
    
    # Sort by priority then distance
    feed_jobs.sort(key=lambda x: (x['priority_score'], x['distance']))
    available_count_10km = len(feed_jobs)
    
    # Limit feed jobs for display
    feed_jobs = feed_jobs[:10]
    
    context = {
        'available_count': available_count_10km,
        'active_count': active_count,
        'is_available': profile.is_available,
        'total_jobs': total_jobs,
        'total_earnings': total_earnings,
        'feed_jobs': feed_jobs,
        'electrician_lat': float(current_lat),
        'electrician_lng': float(current_lng),
        'has_feed_jobs': len(feed_jobs) > 0,
        'has_emergency': has_emergency,  # ✅ For template
    }
    
    return render(request, 'electrician/dashboard.html', context)

@login_required
def feed(request):
    """Full feed page with all available jobs within 10km"""
    if request.user.role != 'electrician':
        return redirect('home')
    
    profile = get_electrician_profile(request.user)
    
    current_lat = profile.current_lat if profile.current_lat else Decimal('27.7172')
    current_lng = profile.current_lng if profile.current_lng else Decimal('85.3240')
    
    # ✅ Check if electrician has active emergency
    has_emergency = has_active_emergency(request.user)
    
    # Get all pending jobs
    jobs = ServiceRequest.objects.filter(
        status='pending'
    ).select_related('customer').order_by('-created_at')
    
    jobs_with_data = []
    for job in jobs:
        distance = haversine_distance(
            current_lat,
            current_lng,
            job.location_lat,
            job.location_lng
        )
        
        # Only include jobs within 10km
        if distance <= Decimal('10.00'):
            price_data = calculate_price(job.priority)
            
            # ✅ Check if emergency job is locked
            is_emergency_locked = has_emergency and job.priority == 'emergency'
            
            jobs_with_data.append({
                'job': job,
                'distance': float(distance),
                'distance_display': f"{distance} km away" if distance > 0 else "Location not set",
                'price': price_data['price'],
                'price_display': f"Rs. {price_data['price']:,}",
                'priority_score': calculate_job_priority_score(job.priority),
                'is_emergency_locked': is_emergency_locked,  # ✅ For template
            })
    
    # Sort by priority then distance
    jobs_with_data.sort(key=lambda x: (x['priority_score'], x['distance']))
    
    context = {
        'jobs': jobs_with_data,
        'total_available': len(jobs_with_data),
        'electrician_lat': float(current_lat),
        'electrician_lng': float(current_lng),
        'has_emergency': has_emergency,  # ✅ For template
    }
    
    return render(request, 'electrician/feed.html', context)

@login_required
def todo(request):
    """Todo list for assigned jobs with priority-based grouping"""
    if request.user.role != 'electrician':
        return redirect('home')
    
    profile = get_electrician_profile(request.user)
    
    current_lat = profile.current_lat if profile.current_lat else Decimal('27.7172')
    current_lng = profile.current_lng if profile.current_lng else Decimal('85.3240')
    
    filter_type = request.GET.get('filter', 'all')
    
    # Get non-completed/non-cancelled jobs
    jobs = ServiceRequest.objects.filter(
        electrician=request.user
    ).exclude(
        status__in=['completed', 'cancelled']
    ).select_related('customer')
    
    # ✅ Check if electrician has active emergency
    has_emergency = jobs.filter(priority='emergency').exists()
    
    # Apply filter
    if filter_type == 'active':
        jobs = jobs.filter(status__in=['assigned', 'enroute', 'working'])
    
    # Group by priority
    emergency_jobs = []
    urgent_jobs = []
    normal_jobs = []
    
    for job in jobs:
        distance = haversine_distance(
            current_lat,
            current_lng,
            job.location_lat,
            job.location_lng
        )
        
        job_data = {
            'id': job.id,
            'job': job,
            'distance': float(distance),
            'distance_display': f"{distance} km away" if distance > 0 else "Location not set",
            'customer_name': job.customer.username,
            'customer_phone': getattr(job.customer, 'phone', 'No phone'),
            'problem_type': job.problem_type,
            'description': job.description,
            'created_date': job.created_at,
            'status': job.status,
            'status_display': job.get_status_display(),
            'location_lat': float(job.location_lat) if job.location_lat else None,
            'location_lng': float(job.location_lng) if job.location_lng else None,
            'price': job.price,
            'price_display': f"Rs. {job.price:,}" if job.price else "Not set",
            'final_total': job.final_total,
            'final_total_display': f"Rs. {job.final_total:,}" if job.final_total else "Not set",
            'is_emergency': job.priority == 'emergency',  # ✅ For template
        }
        
        if job.priority == 'emergency':
            emergency_jobs.append(job_data)
        elif job.priority == 'urgent':
            urgent_jobs.append(job_data)
        else:
            normal_jobs.append(job_data)
    
    # Sort each group by distance
    emergency_jobs.sort(key=lambda x: x['distance'])
    urgent_jobs.sort(key=lambda x: x['distance'])
    normal_jobs.sort(key=lambda x: x['distance'])
    
    context = {
        'emergency_jobs': emergency_jobs,
        'urgent_jobs': urgent_jobs,
        'normal_jobs': normal_jobs,
        'emergency_count': len(emergency_jobs),
        'urgent_count': len(urgent_jobs),
        'normal_count': len(normal_jobs),
        'filter_type': filter_type,
        'total_active': len(jobs),
        'has_jobs': len(jobs) > 0,
        'has_emergency': has_emergency,  # ✅ For template
    }
    
    return render(request, 'electrician/todo.html', context)

@login_required
def accept_job(request, pk):
    """Accept a pending job within 10km radius"""
    if request.user.role != 'electrician':
        return redirect('home')
    
    profile = get_electrician_profile(request.user)
    job = get_object_or_404(ServiceRequest, id=pk, status='pending')
    
    current_lat = profile.current_lat if profile.current_lat else Decimal('27.7172')
    current_lng = profile.current_lng if profile.current_lng else Decimal('85.3240')
    
    distance = haversine_distance(
        current_lat,
        current_lng,
        job.location_lat,
        job.location_lng
    )
    
    # Check distance limit
    if distance > Decimal('10.00'):
        messages.error(
            request, 
            f'This job is {distance} km away. You can only accept jobs within 10km radius.'
        )
        return redirect('electrician:feed')
    
    # Check if electrician is available
    if not profile.is_available:
        messages.error(request, 'You are currently marked as unavailable. Please toggle availability first.')
        return redirect('electrician:dashboard')
    
    # ✅ NEW: Check if electrician already has an active emergency job
    if job.priority == 'emergency':
        active_emergency_count = ServiceRequest.objects.filter(
            electrician=request.user,
            priority='emergency'
        ).exclude(
            status__in=['completed', 'cancelled']
        ).count()
        
        if active_emergency_count > 0:
            messages.error(
                request, 
                '❌ You already have an active Emergency job! Please complete it before accepting another emergency request.'
            )
            return redirect('electrician:feed')
    
    # Assign job
    price_data = calculate_price(job.priority)
    job.electrician = request.user
    job.status = 'assigned'
    job.assigned_at = timezone.now()
    job.price = price_data['price']
    job.final_total = price_data['price']
    job.save()
    
    # Update profile
    profile.is_busy = True
    profile.save()
    
    # Notify customer
    Notification.objects.create(
        user=job.customer,
        title='Job Accepted',
        message=f'Your request #{job.id} has been accepted by an electrician. They are on the way!'
    )
    
    messages.success(
        request, 
        f'✅ Job #{job.id} accepted!\n'
        f'📍 Distance: {distance} km\n'
        f'💰 Price: Rs. {price_data["price"]:,}'
    )
    return redirect('electrician:todo')

@login_required
def update_status(request, pk):
    """Update job status (enroute, working, completed)"""
    if request.user.role != 'electrician':
        return redirect('home')
    
    job = get_object_or_404(ServiceRequest, id=pk, electrician=request.user)
    
    # Don't allow status update for cancelled/completed jobs
    if job.status in ['completed', 'cancelled']:
        messages.error(request, f'Cannot update status. Job is already {job.status}.')
        return redirect('electrician:todo')
    
    new_status = request.POST.get('status')
    
    if new_status not in ['enroute', 'working', 'completed']:
        messages.error(request, 'Invalid status update.')
        return redirect('electrician:todo')
    
    job.status = new_status
    
    if new_status == 'completed':
        job.completed_at = timezone.now()
        
        # Update electrician earnings
        profile = get_electrician_profile(request.user)
        profile.total_jobs = (profile.total_jobs or 0) + 1
        profile.total_earnings = (profile.total_earnings or Decimal('0.00')) + Decimal(str(job.final_total))
        profile.is_busy = False
        profile.save()
        
        # ✅ If completed job was emergency, free up the lock
        if job.priority == 'emergency':
            other_emergency = ServiceRequest.objects.filter(
                electrician=request.user,
                priority='emergency'
            ).exclude(
                id=job.id
            ).exclude(
                status__in=['completed', 'cancelled']
            ).exists()
            
            if not other_emergency:
                profile.is_busy = False
                profile.save()
        
        # Notify customer
        Notification.objects.create(
            user=job.customer,
            title='Job Completed',
            message=f'Your request #{job.id} has been completed. Please rate the electrician!'
        )
    
    job.save()
    
    messages.success(request, f'✅ Status updated to: {job.get_status_display()}')
    return redirect('electrician:todo')

@login_required
def add_extra_charges(request, pk):
    """Add extra charges to a job (parts and labour)"""
    if request.user.role != 'electrician':
        return redirect('home')
    
    job = get_object_or_404(ServiceRequest, id=pk, electrician=request.user)
    
    if job.status != 'working':
        messages.error(request, 'Can only add charges when job is in "Working" status.')
        return redirect('electrician:todo')
    
    if request.method == 'POST':
        parts_val = request.POST.get('parts_charge', '0').strip() or '0'
        labour_val = request.POST.get('labour_charge', '0').strip() or '0'
        
        try:
            parts_charge = Decimal(parts_val).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            labour_charge = Decimal(labour_val).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        except InvalidOperation:
            messages.error(request, 'Please enter valid numbers for charges.')
            return render(request, 'electrician/add_charges.html', {'job': job})
        
        # Validate charges are not negative
        if parts_charge < 0 or labour_charge < 0:
            messages.error(request, 'Charges cannot be negative.')
            return render(request, 'electrician/add_charges.html', {'job': job})
        
        # Update job with extra charges
        job.extra_parts_charge = parts_charge
        job.extra_labour_charge = labour_charge
        job.extra_description = request.POST.get('description', '').strip()
        
        # Calculate final total
        base_price = Decimal(str(job.price)) if job.price else Decimal('0.00')
        job.final_total = base_price + parts_charge + labour_charge
        
        # Ensure final total is not negative
        if job.final_total < 0:
            job.final_total = Decimal('0.00')
        
        job.save()
        
        extra_total = parts_charge + labour_charge
        
        messages.success(
            request,
            f'✅ Extra charges added successfully!\n'
            f'📦 Base Price: Rs. {base_price:,}\n'
            f'🔧 Extra Charges: Rs. {extra_total:,}\n'
            f'💰 Final Total: Rs. {job.final_total:,}'
        )
        return redirect('electrician:todo')
    
    return render(request, 'electrician/add_charges.html', {'job': job})

@login_required
def toggle_availability(request):
    """Toggle electrician availability status"""
    if request.user.role != 'electrician':
        return redirect('home')
    
    profile = get_electrician_profile(request.user)
    profile.is_available = not profile.is_available
    profile.save()
    
    status = "Available" if profile.is_available else "Unavailable"
    messages.success(request, f'✅ You are now {status}')
    return redirect('electrician:dashboard')

@login_required
def update_location(request):
    """Update electrician's current location"""
    if request.method != 'POST' or request.user.role != 'electrician':
        return redirect('home')
    
    lat = request.POST.get('lat')
    lng = request.POST.get('lng')
    
    if not lat or not lng:
        messages.error(request, 'Please provide both latitude and longitude.')
        return redirect('electrician:dashboard')
    
    try:
        lat_decimal = Decimal(lat)
        lng_decimal = Decimal(lng)
        
        # Validate coordinates
        if not (-90 <= float(lat_decimal) <= 90) or not (-180 <= float(lng_decimal) <= 180):
            messages.error(request, 'Invalid coordinates. Please check your location.')
            return redirect('electrician:dashboard')
        
        profile = get_electrician_profile(request.user)
        profile.current_lat = lat_decimal
        profile.current_lng = lng_decimal
        profile.save()
        
        messages.success(request, f'✅ Location updated successfully! ({lat}, {lng})')
        
    except (ValueError, InvalidOperation):
        messages.error(request, 'Invalid coordinate format. Please check your input.')
    
    return redirect('electrician:dashboard')

@login_required
def earnings(request):
    """View earnings with chart and filters"""
    if request.user.role != 'electrician':
        return redirect('home')
    
    profile = get_electrician_profile(request.user)
    
    # Get completed jobs
    completed_jobs = ServiceRequest.objects.filter(
        electrician=request.user,
        status='completed'
    ).select_related('customer').order_by('-completed_at')
    
    filter_type = request.GET.get('filter', 'all')
    
    # Apply date filter
    today = datetime.now().date()
    if filter_type == 'today':
        completed_jobs = completed_jobs.filter(completed_at__date=today)
    elif filter_type == 'week':
        week_ago = today - timedelta(days=7)
        completed_jobs = completed_jobs.filter(completed_at__date__gte=week_ago)
    elif filter_type == 'month':
        month_ago = today - timedelta(days=30)
        completed_jobs = completed_jobs.filter(completed_at__date__gte=month_ago)
    
    # ========== CHART DATA (LAST 30 DAYS) ==========
    chart_labels = []
    chart_data = []
    
    for i in range(29, -1, -1):
        day_date = today - timedelta(days=i)
        day_label = day_date.strftime('%d %b')
        chart_labels.append(day_label)
        
        # Get total earnings for this day
        daily_total = ServiceRequest.objects.filter(
            electrician=request.user,
            status='completed',
            completed_at__date=day_date
        ).aggregate(total=Sum('final_total'))['total'] or Decimal('0.00')
        
        chart_data.append(float(daily_total))
    
    context = {
        'total_earnings': profile.total_earnings or Decimal('0.00'),
        'total_jobs': profile.total_jobs or 0,
        'rating': profile.rating or Decimal('0.00'),
        'completed_jobs': completed_jobs,
        'filter_type': filter_type,
        'job_count': completed_jobs.count(),
        'chart_labels': chart_labels,
        'chart_data': chart_data,
        'chart_title': 'Daily Earnings (Last 30 Days)',
    }
    
    return render(request, 'electrician/earnings.html', context)

# ==========================================
# COMPLETED JOBS VIEW (UPDATED - NO COMMENT)
# ==========================================

@login_required
def completed_jobs(request):
    """Show completed jobs with ratings"""
    if request.user.role != 'electrician':
        return redirect('home')
    
    profile = get_electrician_profile(request.user)
    
    # Get completed jobs with ratings
    completed_jobs = ServiceRequest.objects.filter(
        electrician=request.user,
        status='completed'
    ).select_related('customer').order_by('-completed_at')
    
    # Annotate with ratings - ✅ Only review field, no comment
    for job in completed_jobs:
        try:
            rating = Rating.objects.get(request=job)
            job.has_rating = True
            job.rating_value = rating.rating
            job.rating_review = rating.review  # ✅ Use review instead of comment
        except Rating.DoesNotExist:
            job.has_rating = False
            job.rating_value = None
            job.rating_review = None
    
    context = {
        'completed_jobs': completed_jobs,
        'total_jobs': completed_jobs.count(),
        'total_earnings': profile.total_earnings or Decimal('0.00'),
        'avg_rating': profile.rating or Decimal('0.00'),
        'has_completed_jobs': completed_jobs.exists(),
    }
    
    return render(request, 'electrician/completed_jobs.html', context)

# ==========================================
# CANCEL JOB VIEW (UPDATED WITH REASON & EMERGENCY CHECK)
# ==========================================

@login_required
def cancel_job(request, pk):
    """
    Cancel an assigned job with compulsory reason
    Only allows cancellation if status is 'assigned'
    """
    if request.user.role != 'electrician':
        messages.error(request, 'Access denied. Electricians only.')
        return redirect('home')
    
    # Get the job assigned to this electrician
    job = get_object_or_404(ServiceRequest, id=pk, electrician=request.user)
    
    # Check if job can be cancelled
    if job.status != 'assigned':
        messages.error(
            request, 
            f'Cannot cancel job in "{job.get_status_display()}" status. '
            'Only "Assigned" jobs can be cancelled.'
        )
        return redirect('electrician:todo')
    
    # Handle POST request (form submission)
    if request.method == 'POST':
        reason = request.POST.get('cancel_reason', '').strip()
        
        # ✅ Compulsory reason validation
        if not reason:
            messages.error(request, '⚠️ Please provide a reason for cancellation.')
            return render(request, 'electrician/cancel_job.html', {'job': job})
        
        # Validate reason length
        if len(reason) < 10:
            messages.error(request, '⚠️ Please provide a detailed reason (at least 10 characters).')
            return render(request, 'electrician/cancel_job.html', {'job': job})
        
        # ✅ If cancelling emergency job, clear the lock
        if job.priority == 'emergency':
            # Check if this is the only emergency job
            other_emergency = ServiceRequest.objects.filter(
                electrician=request.user,
                priority='emergency'
            ).exclude(
                id=job.id
            ).exclude(
                status__in=['completed', 'cancelled']
            ).exists()
            
            # Only free up if no other emergency jobs
            if not other_emergency:
                try:
                    profile = request.user.electrician_profile
                    profile.is_busy = False
                    profile.save()
                except ElectricianProfile.DoesNotExist:
                    pass
        
        # Update job status to 'cancelled'
        job.status = 'cancelled'
        job.cancel_reason = reason
        job.cancelled_at = timezone.now()
        job.save()
        
        # Free up the electrician (if not already)
        try:
            profile = request.user.electrician_profile
            profile.is_busy = False
            profile.save()
        except ElectricianProfile.DoesNotExist:
            pass
        
        # Notify customer about cancellation
        Notification.objects.create(
            user=job.customer,
            title='Job Cancelled by Electrician',
            message=f'Your service request #{job.id} has been cancelled by the electrician.\n\nReason: {reason}\n\nPlease submit a new request if you still need service.'
        )
        
        # Success message
        messages.success(
            request, 
            f'✅ Job #{job.id} has been cancelled successfully.\n'
            f'📝 Reason: {reason[:50]}{"..." if len(reason) > 50 else ""}'
        )
        
        return redirect('electrician:todo')
    
    # GET request - show cancellation form
    context = {
        'job': job,
        'job_id': job.id,
        'customer_name': job.customer.username,
        'problem_type': job.problem_type,
        'status_display': job.get_status_display(),
        'created_at': job.created_at,
        'assigned_at': job.assigned_at,
    }
    
    return render(request, 'electrician/cancel_job.html', context)

@login_required
def view_customer_location(request, pk):
    """View customer location on map"""
    if request.user.role != 'electrician':
        return redirect('home')
    
    job = get_object_or_404(ServiceRequest, id=pk)
    profile = get_electrician_profile(request.user)
    
    current_lat = profile.current_lat if profile.current_lat else Decimal('27.7172')
    current_lng = profile.current_lng if profile.current_lng else Decimal('85.3240')
    
    distance = haversine_distance(
        current_lat,
        current_lng,
        job.location_lat,
        job.location_lng
    )
    
    travel_time = round(float(distance) * 2)  # Approximate travel time in minutes
    
    context = {
        'job': job,
        'distance': float(distance),
        'distance_display': f"{distance} km",
        'travel_time': travel_time,
        'electrician_lat': float(current_lat),
        'electrician_lng': float(current_lng),
        'customer_lat': float(job.location_lat) if job.location_lat else None,
        'customer_lng': float(job.location_lng) if job.location_lng else None,
        'has_location': job.location_lat and job.location_lng,
    }
    
    return render(request, 'electrician/view_location.html', context)