from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, update_session_auth_hash, authenticate
from django.contrib import messages
from .forms import CustomerRegistrationForm, ElectricianRegistrationForm
from .models import User, CustomerProfile, ElectricianProfile
from jobs.models import ServiceRequest, Rating
from django.db.models import Avg

def register_customer(request):
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'customer'
            user.set_password(form.cleaned_data['password1'])
            user.save()
            CustomerProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('customer:dashboard')
    else:
        form = CustomerRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form, 'role': 'Customer'})

def register_electrician(request):
    if request.method == 'POST':
        form = ElectricianRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'electrician'
            user.set_password(form.cleaned_data['password1'])
            user.save()
            
            # ✅ License number सहित profile create गर्नुहोस्
            ElectricianProfile.objects.create(
                user=user,
                license_number=form.cleaned_data['license_number']
            )
            
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('electrician:dashboard')
    else:
        form = ElectricianRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form, 'role': 'Electrician'})

@login_required
def profile(request):
    """User profile page with role-specific information"""
    user = request.user
    
    # Common context
    context = {
        'user': user,
    }
    
    # Electrician specific data
    if user.role == 'electrician':
        try:
            profile = user.electrician_profile
        except ElectricianProfile.DoesNotExist:
            profile = ElectricianProfile.objects.create(user=user)
        
        # Get active jobs count
        active_jobs = ServiceRequest.objects.filter(
            electrician=user
        ).exclude(
            status__in=['completed', 'cancelled']
        ).count()
        
        # Get total ratings and average rating
        all_ratings = Rating.objects.filter(electrician=user)
        total_ratings = all_ratings.count()
        avg_rating = all_ratings.aggregate(Avg('rating'))['rating__avg']
        
        # Get recent reviews (last 5)
        recent_reviews = all_ratings.select_related('customer').order_by('-created_at')[:5]
        
        # Get completed jobs count
        completed_jobs = ServiceRequest.objects.filter(
            electrician=user,
            status='completed'
        ).count()
        
        context.update({
            'profile': profile,
            'active_jobs': active_jobs,
            'total_ratings': total_ratings,
            'avg_rating': avg_rating or 0,
            'recent_reviews': recent_reviews,
            'completed_jobs': completed_jobs,
            'total_earnings': profile.total_earnings or 0,
        })
    
    # Customer specific data
    elif user.role == 'customer':
        try:
            profile = user.customer_profile
        except CustomerProfile.DoesNotExist:
            profile = CustomerProfile.objects.create(user=user)
        
        # Get customer statistics
        total_requests = ServiceRequest.objects.filter(customer=user).count()
        pending_requests = ServiceRequest.objects.filter(customer=user, status='pending').count()
        completed_requests = ServiceRequest.objects.filter(customer=user, status='completed').count()
        cancelled_requests = ServiceRequest.objects.filter(customer=user, status='cancelled').count()
        
        context.update({
            'profile': profile,
            'total_requests': total_requests,
            'pending_requests': pending_requests,
            'completed_requests': completed_requests,
            'cancelled_requests': cancelled_requests,
        })
    
    return render(request, 'accounts/profile.html', context)

@login_required
def edit_profile(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.phone = request.POST.get('phone', '')
        user.address = request.POST.get('address', '')
        user.save()
        messages.success(request, '✅ Profile updated successfully!')
        return redirect('accounts:profile')
    return render(request, 'accounts/edit_profile.html', {'user': request.user})

@login_required
def change_password(request):
    if request.method == 'POST':
        current = request.POST.get('current_password')
        new = request.POST.get('new_password')
        confirm = request.POST.get('confirm_password')
        
        if not request.user.check_password(current):
            messages.error(request, '❌ Current password is incorrect.')
        elif new != confirm:
            messages.error(request, '❌ Passwords do not match.')
        elif len(new) < 8:
            messages.error(request, '❌ Password must be at least 8 characters long.')
        else:
            request.user.set_password(new)
            request.user.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, '✅ Password changed successfully!')
            return redirect('accounts:profile')
    return render(request, 'accounts/change_password.html')

@login_required
def toggle_availability(request):
    """Toggle electrician availability status"""
    if request.user.role != 'electrician':
        messages.error(request, '❌ Access denied.')
        return redirect('home')
    
    try:
        profile = request.user.electrician_profile
        profile.is_available = not profile.is_available
        profile.save()
        
        status = "Available" if profile.is_available else "Unavailable"
        messages.success(request, f'✅ You are now {status}')
    except ElectricianProfile.DoesNotExist:
        messages.error(request, '❌ Profile not found.')
    
    return redirect('accounts:profile')

@login_required
def view_electrician_profile(request, electrician_id):
    """Public view of electrician profile for customers"""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    if request.user.role != 'customer':
        return redirect('home')
    
    electrician = get_object_or_404(User, id=electrician_id)
    
    try:
        profile = electrician.electrician_profile
    except ElectricianProfile.DoesNotExist:
        messages.error(request, 'Electrician profile not found.')
        return redirect('customer:dashboard')
    
    # Get ratings and reviews
    all_ratings = Rating.objects.filter(electrician=electrician)
    total_ratings = all_ratings.count()
    avg_rating = all_ratings.aggregate(Avg('rating'))['rating__avg']
    
    # Get recent reviews
    recent_reviews = all_ratings.select_related('customer').order_by('-created_at')[:10]
    
    # Get completed jobs count
    completed_jobs = ServiceRequest.objects.filter(
        electrician=electrician,
        status='completed'
    ).count()
    
    # Get active jobs
    active_jobs = ServiceRequest.objects.filter(
        electrician=electrician
    ).exclude(
        status__in=['completed', 'cancelled']
    ).count()
    
    # Check if customer has already rated this electrician
    has_rated = Rating.objects.filter(
        electrician=electrician,
        customer=request.user
    ).exists()
    
    # Get customer's rating if exists
    customer_rating = None
    if has_rated:
        try:
            customer_rating = Rating.objects.get(
                electrician=electrician,
                customer=request.user
            )
        except Rating.DoesNotExist:
            pass
    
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
    
    return render(request, 'accounts/electrician_public_profile.html', context)