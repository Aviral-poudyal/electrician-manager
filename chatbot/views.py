from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from .models import ChatMessage
from .intent_handler import ChatbotIntentHandler
import json
import uuid

intent_handler = ChatbotIntentHandler()

def chatbot_view(request):
    """Main chatbot page - No login required"""
    context = {
        'user_role': request.user.role if request.user.is_authenticated else 'guest',
        'is_electrician': request.user.is_authenticated and request.user.role == 'electrician',
        'is_customer': request.user.is_authenticated and request.user.role == 'customer',
    }
    return render(request, 'chatbot/widget.html', context)


@csrf_exempt
def chatbot_api(request):
    """API endpoint for chatbot messages"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '')
        session_id = data.get('session_id', None)
        message_type = data.get('message_type', 'text')
        
        if not user_message:
            return JsonResponse({'error': 'No message provided'}, status=400)
        
        # Get or create session ID for guest users
        if not request.user.is_authenticated and not session_id:
            session_id = str(uuid.uuid4())
        
        # Get response based on user role
        if request.user.is_authenticated:
            user_role = request.user.role
            bot_response = intent_handler.get_response(user_message, request.user)
        else:
            user_role = 'guest'
            bot_response = intent_handler.get_response(user_message)
        
        # Detect intent
        intent = intent_handler.detect_intent(user_message) if hasattr(intent_handler, 'detect_intent') else None
        
        # Save chat message
        chat_message = ChatMessage.objects.create(
            user=request.user if request.user.is_authenticated else None,
            session_id=session_id,
            message=user_message,
            response=bot_response,
            user_role=user_role,
            intent=intent,
            message_type=message_type
        )
        
        # Get quick replies based on user role
        if request.user.is_authenticated:
            quick_replies = intent_handler.get_quick_replies(request.user)
        else:
            quick_replies = intent_handler.get_quick_replies()
        
        return JsonResponse({
            'success': True,
            'response': bot_response,
            'quick_replies': quick_replies,
            'user_role': user_role,
            'session_id': session_id,
            'message_id': chat_message.id
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        print(f"Chatbot API Error: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
def chatbot_history(request):
    """Chat history page - Login required"""
    messages = ChatMessage.objects.filter(user=request.user).order_by('-created_at')[:50]
    return render(request, 'chatbot/history.html', {'messages': messages})


@login_required
def chatbot_clear_history(request):
    """Clear chat history - Login required"""
    if request.method == 'POST':
        ChatMessage.objects.filter(user=request.user).delete()
        return JsonResponse({'success': True})
    return JsonResponse({'error': 'Invalid method'}, status=400)


@login_required
def get_unread_count(request):
    """Get unread chat count - Login required"""
    count = ChatMessage.objects.filter(user=request.user, is_read=False).count()
    return JsonResponse({'count': count})


@csrf_exempt
@login_required
def chatbot_feedback(request):
    """Save user feedback on chatbot response"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        message_id = data.get('message_id')
        is_helpful = data.get('is_helpful')
        rating = data.get('rating')
        
        if not message_id:
            return JsonResponse({'error': 'Message ID required'}, status=400)
        
        chat_message = get_object_or_404(ChatMessage, id=message_id)
        
        # Check if user owns this message
        if chat_message.user and chat_message.user != request.user:
            return JsonResponse({'error': 'Permission denied'}, status=403)
        
        if is_helpful is not None:
            chat_message.is_helpful = is_helpful
        if rating:
            chat_message.rating = rating
        
        chat_message.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Feedback saved successfully'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def chatbot_session(request):
    """Create or validate chat session"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        session_id = data.get('session_id')
        
        if not session_id:
            session_id = str(uuid.uuid4())
        
        return JsonResponse({
            'success': True,
            'session_id': session_id,
            'is_authenticated': request.user.is_authenticated,
            'user_role': request.user.role if request.user.is_authenticated else 'guest'
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)