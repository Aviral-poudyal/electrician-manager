from django.urls import path
from . import views

app_name = 'electrician'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('feed/', views.feed, name='feed'),
    path('todo/', views.todo, name='todo'),
    path('accept/<int:pk>/', views.accept_job, name='accept_job'),
    path('update-status/<int:pk>/', views.update_status, name='update_status'),
    path('add-charges/<int:pk>/', views.add_extra_charges, name='add_charges'),
    path('toggle-availability/', views.toggle_availability, name='toggle_availability'),
    path('update-location/', views.update_location, name='update_location'),
    path('view-location/<int:pk>/', views.view_customer_location, name='view_location'),
    path('earnings/', views.earnings, name='earnings'),
    path('completed-jobs/', views.completed_jobs, name='completed_jobs'),
    path('cancel-job/<int:pk>/', views.cancel_job, name='cancel_job'),
]