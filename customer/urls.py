from django.urls import path
from . import views

app_name = 'customer'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('new-request/', views.new_request, name='new_request'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('request-detail/<int:pk>/', views.request_detail, name='request_detail'),
    path('cancel/<int:pk>/', views.cancel_request, name='cancel_request'),
    path('rate/<int:pk>/', views.rate_request, name='rate_request'),
    path('rate-electrician-direct/<int:electrician_id>/', views.rate_electrician_direct, name='rate_electrician_direct'),
    path('electrician-profile/<int:electrician_id>/', views.electrician_public_profile, name='electrician_public_profile'),
]