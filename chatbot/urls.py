# chatbot/urls.py

from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    # Main chatbot page
    path('', views.chatbot_view, name='chatbot'),
    
    # API endpoints
    path('api/', views.chatbot_api, name='chatbot_api'),
    path('api/message/', views.chatbot_api, name='chatbot_api_old'),  # Backward compatibility
    
    # Feedback
    path('feedback/', views.chatbot_feedback, name='chatbot_feedback'),
    
    # Session
    path('session/', views.chatbot_session, name='chatbot_session'),
    
    # History
    path('history/', views.chatbot_history, name='chatbot_history'),
    path('clear/', views.chatbot_clear_history, name='chatbot_clear'),
    path('unread/', views.get_unread_count, name='unread_count'),
]