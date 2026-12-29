from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from jobs.models import ServiceRequest, Rating
from jobs.utils import calculate_price
from django.db.models import Avg
from decimal import Decimal
from django.contrib.auth import get_user_model
from accounts.models import ElectricianProfile

User = get_user_model()

@login_required
def dashboard(request):
    if request.user.role != 'customer':
        return redirect('home')
    
    all_requests = ServiceRequest.objects.filter(customer=request.user)
    
    recent_requests = all_requests.order_by('-created_at')[:5]
    
    pending_count = all_requests.filter(status='pending').count()
    completed_count = all_requests.filter(status='completed').count()
    cancelled_count = all_requests.filter(status='cancelled').count()
    total_requests = all_requests.count()
    
    active_count = all_requests.filter(status__in=['assigned', 'enroute', 'working']).count()
    
    return render(request, 'customer/dashboard.html', {
        'requests': recent_requests,
        'pending_count': pending_count,
        'completed_count': completed_count,
        'cancelled_count': cancelled_count,
        'active_count': active_count,
        'total_requests': total_requests,
    })

@login_required
def new_request(request):
    if request.method == 'POST':
        priority = request.POST.get('priority')
        
        try:
            lat = float(request.POST.get('location_lat', 27.7172))
            lng = float(request.POST.get('location_lng', 85.3240))
        except ValueError:
            lat = 27.7172
            lng = 85.3240
        
        price_data = calculate_price(priority)
        
        available_date = None
        available_time_slot = None
        if priority == 'normal':
            date_val = request.POST.get('available_date', '')
            time_val = request.POST.get('available_time_slot', '')
            available_date = date_val if date_val else None
            available_time_slot = time_val if time_val else None
        
        job = ServiceRequest.objects.create(
            customer=request.user,
            priority=priority,
            problem_type=request.POST.get('problem_type'),
            description=request.POST.get('description', ''),
            location_lat=lat,
            location_lng=lng,
            address=request.POST.get('address', ''),
            available_date=available_date,
            available_time_slot=available_time_slot,
            status='pending',
            price=price_data['price'],
            final_total=price_data['price']
        )
        messages.success(request, f'✅ Request #{job.id} created! Price: Rs {price_data["price"]:,}')
        return redirect('customer:my_requests')
    
    return render(request, 'customer/new_request.html')

@login_required
def my_requests(request):
    requests = ServiceRequest.objects.filter(customer=request.user).order_by('-created_at')
    
    for req in requests:
        try:
            rating = Rating.objects.get(request=req)
            req.has_rating = True
            req.rating_value = rating.rating
            req.rating_review = rating.review
        except Rating.DoesNotExist:
            req.has_rating = False
            req.rating_value = None
            req.rating_review = None
    
    status_filter = request.GET.get('status')
    if status_filter == 'pending':
        requests = requests.filter(status='pending')
    elif status_filter == 'completed':
        requests = requests.filter(status='completed')
    elif status_filter == 'cancelled':
        requests = requests.filter(status='cancelled')
    elif status_filter == 'assigned':
        requests = requests.filter(status='assigned')
    elif status_filter == 'working':
        requests = requests.filter(status='working')
    elif status_filter == 'enroute':
        requests = requests.filter(status='enroute')
    
    return render(request, 'customer/my_requests.html', {
        'requests': requests,
        'current_filter': status_filter
    })

@login_required
def request_detail(request, pk):
    """View detailed information about a service request"""
    service_request = get_object_or_404(ServiceRequest, id=pk, customer=request.user)
    
    try:
        rating = Rating.objects.get(request=service_request)
        service_request.has_rating = True
        service_request.rating_value = rating.rating
        service_request.rating_review = rating.review
    except Rating.DoesNotExist:
        service_request.has_rating = False
        service_request.rating_value = None
        service_request.rating_review = None
    
    return render(request, 'customer/request_detail.html', {'request': service_request})

@login_required
def cancel_request(request, pk):
    """Cancel a pending request"""
    service_request = get_object_or_404(ServiceRequest, id=pk, customer=request.user)
    
    if service_request.status == 'pending':
        service_request.status = 'cancelled'
        service_request.cancelled_at = timezone.now()
        service_request.cancel_reason = request.POST.get('cancel_reason', 'Cancelled by customer')
        service_request.save()
        messages.success(request, f'✅ Request #{service_request.id} cancelled successfully.')
    else:
        messages.error(request, '❌ Cannot cancel this request. Only pending requests can be cancelled.')
    
    return redirect('customer:my_requests')

@login_required
def rate_request(request, pk):
    """
    Rate the electrician after job completion OR cancellation
    ✅ Now allows rating for both completed AND cancelled requests
    """
    service_request = get_object_or_404(ServiceRequest, id=pk, customer=request.user)
    
    if service_request.status not in ['completed', 'cancelled']:
        messages.error(request, '❌ You can only rate completed or cancelled requests.')
        return redirect('customer:my_requests')
    
    if not service_request.electrician:
        messages.error(request, '❌ No electrician was assigned to this request.')
        return redirect('customer:my_requests')
    
    # Check if already rated
    if Rating.objects.filter(request=service_request).exists():
        messages.warning(request, '⚠️ You have already rated this request.')
        return redirect('customer:my_requests')
    
    if request.method == 'POST':
        try:
            rating_value = int(request.POST.get('rating', 0))
            review = request.POST.get('review', '').strip()
            
            if rating_value < 1 or rating_value > 5:
                messages.error(request, '❌ Please select a rating between 1 and 5.')
                return render(request, 'customer/rate_request.html', {
                    'request': service_request,
                    'is_cancelled': service_request.status == 'cancelled'
                })
            
            rating = Rating.objects.create(
                request=service_request,
                customer=request.user,
                electrician=service_request.electrician,
                rating=rating_value,
                review=review or ''
            )
            
            if service_request.electrician:
                electrician_profile = service_request.electrician.electrician_profile
                all_ratings = Rating.objects.filter(electrician=service_request.electrician)
                avg_rating = all_ratings.aggregate(Avg('rating'))['rating__avg']
                if avg_rating:
                    electrician_profile.rating = round(avg_rating, 2)
                    electrician_profile.save()
            
            messages.success(
                request, 
                f'✅ Thank you for rating {service_request.electrician.username}! You gave {rating_value} stars.'
            )
            return redirect('customer:my_requests')
            
        except ValueError:
            messages.error(request, '❌ Invalid rating value. Please try again.')
            return render(request, 'customer/rate_request.html', {
                'request': service_request,
                'is_cancelled': service_request.status == 'cancelled'
            })
    
    context = {
        'request': service_request,
        'electrician': service_request.electrician,
        'is_cancelled': service_request.status == 'cancelled',
    }
    
    return render(request, 'customer/rate_request.html', context)

@login_required
def rate_electrician_direct(request, electrician_id):
    """
    Rate an electrician directly (without a specific request)
    """
    if request.user.role != 'customer':
        return redirect('home')
    
    electrician = get_object_or_404(User, id=electrician_id)
    
    try:
        electrician_profile = electrician.electrician_profile
    except ElectricianProfile.DoesNotExist:
        messages.error(request, 'Electrician profile not found.')
        return redirect('customer:my_requests')
    
    if Rating.objects.filter(electrician=electrician, customer=request.user).exists():
        messages.warning(request, '⚠️ You have already rated this electrician.')
        return redirect('customer:electrician_public_profile', electrician_id=electrician_id)
    
    if request.method == 'POST':
        try:
            rating_value = int(request.POST.get('rating', 0))
            review = request.POST.get('review', '').strip()
            
            if rating_value < 1 or rating_value > 5:
                messages.error(request, '❌ Please select a rating between 1 and 5.')
                return render(request, 'customer/rate_electrician.html', {
                    'electrician': electrician,
                })
            
            rating = Rating.objects.create(
                request=None,
                customer=request.user,
                electrician=electrician,
                rating=rating_value,
                review=review or ''
            )
            
            all_ratings = Rating.objects.filter(electrician=electrician)
            avg_rating = all_ratings.aggregate(Avg('rating'))['rating__avg']
            if avg_rating:
                electrician_profile.rating = round(avg_rating, 2)
                electrician_profile.save()
            
            messages.success(
                request, 
                f'✅ Thank you for rating {electrician.username}! You gave {rating_value} stars.'
            )
            return redirect('customer:electrician_public_profile', electrician_id=electrician_id)
            
        except ValueError:
            messages.error(request, '❌ Invalid rating value. Please try again.')
            return render(request, 'customer/rate_electrician.html', {
                'electrician': electrician,
            })
    
    return render(request, 'customer/rate_electrician.html', {
        'electrician': electrician,
    })

@login_required
def electrician_public_profile(request, electrician_id):
    """
    Public view of electrician profile for customers
    Customer can view electrician's rating, reviews, and statistics
    """
    if request.user.role != 'customer':
        return redirect('home')
    
    electrician = get_object_or_404(User, id=electrician_id)
    
    try:
        profile = electrician.electrician_profile
    except ElectricianProfile.DoesNotExist:
        messages.error(request, 'Electrician profile not found.')
        return redirect('customer:dashboard')
    
    all_ratings = Rating.objects.filter(electrician=electrician)
    total_ratings = all_ratings.count()
    avg_rating = all_ratings.aggregate(Avg('rating'))['rating__avg']
    
    recent_reviews = all_ratings.select_related('customer').order_by('-created_at')[:10]
    
    completed_jobs = ServiceRequest.objects.filter(
        electrician=electrician,
        status='completed'
    ).count()
    
    active_jobs = ServiceRequest.objects.filter(
        electrician=electrician
    ).exclude(
        status__in=['completed', 'cancelled']
    ).count()
    
    has_rated = Rating.objects.filter(
        electrician=electrician,
        customer=request.user
    ).exists()
    
    customer_rating = None
    if has_rated:
        customer_rating = Rating.objects.filter(
            electrician=electrician,
            customer=request.user
        ).order_by('-created_at').first()
    
    context = {
        'electrician': electrician,
        'profile': profile,
        'total_ratings': total_ratings,
        'avg_rating': avg_rating or 0,
        'recent_reviews': recent_reviews,
        'completed_jobs': completed_jobs,
        'active_jobs': active_jobs,
        'total_earnings': profile.total_earnings or 0,
        'has_rated': has_rated,
        'is_available': profile.is_available,
        'customer_rating': customer_rating,
    }
    
    return render(request, 'customer/electrician_public_profile.html', context)