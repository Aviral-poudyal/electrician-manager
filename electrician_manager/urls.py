from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from accounts import views as accounts_views

def dashboard_redirect(request):
    if request.user.is_authenticated:
        if request.user.role == 'customer':
            return redirect('customer:dashboard')
        elif request.user.role == 'electrician':
            return redirect('electrician:dashboard')
        elif request.user.role == 'admin':
            return redirect('/admin/')
    return redirect('home')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    path('dashboard/', dashboard_redirect, name='dashboard'),
    path('login/', LoginView.as_view(template_name='accounts/login.html', redirect_authenticated_user=True, next_page='dashboard'), name='login'),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('register/', accounts_views.register_customer, name='register'),
    path('register/electrician/', accounts_views.register_electrician, name='register_electrician'),
    path('accounts/', include('accounts.urls')),
    path('customer/', include('customer.urls')),
    path('electrician/', include('electrician.urls')),
    path('chatbot/', include('chatbot.urls')),  
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)