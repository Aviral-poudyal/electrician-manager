from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, ElectricianProfile

class CustomerRegistrationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=30, 
        required=True, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=30, 
        required=True, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    phone = forms.CharField(
        max_length=10, 
        required=True, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '98XXXXXXXX'})
    )
    email = forms.EmailField(
        required=True, 
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@example.com'})
    )
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm Password'})
    )
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'phone', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        user.phone = self.cleaned_data['phone']
        if commit:
            user.save()
        return user


class ElectricianRegistrationForm(UserCreationForm):
    # ✅ Full Name Fields
    first_name = forms.CharField(
        max_length=30, 
        required=True, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=30, 
        required=True, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    
    # ✅ Contact Fields
    phone = forms.CharField(
        max_length=10, 
        required=True, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '98XXXXXXXX'})
    )
    email = forms.EmailField(
        required=True, 
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@example.com'})
    )
    
    # ✅ Username
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    
    # ✅ Password
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm Password'})
    )
    
    # ✅ License Number (Required)
    license_number = forms.CharField(
        max_length=50, 
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'License Number (e.g., EL-2024-001)'
        }),
        help_text='Your official electrician license number'
    )
    
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'username', 'email', 'phone', 
            'license_number', 'password1', 'password2'
        ]
    
    def clean_license_number(self):
        """Validate license number is unique"""
        license_number = self.cleaned_data.get('license_number')
        if not license_number:
            raise forms.ValidationError('License number is required.')
        
        # Check if license number already exists
        if ElectricianProfile.objects.filter(license_number=license_number).exists():
            raise forms.ValidationError('This license number is already registered.')
        
        return license_number
    
    def clean_phone(self):
        """Validate phone number"""
        phone = self.cleaned_data.get('phone')
        if not phone:
            raise forms.ValidationError('Phone number is required.')
        
        # Check if phone already exists
        if User.objects.filter(phone=phone).exists():
            raise forms.ValidationError('This phone number is already registered.')
        
        return phone
    
    def clean_email(self):
        """Validate email"""
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError('Email is required.')
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered.')
        
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        user.phone = self.cleaned_data['phone']
        
        if commit:
            user.save()
            # ✅ Directly create profile with license number (not update)
            ElectricianProfile.objects.create(
                user=user,
                license_number=self.cleaned_data['license_number']
            )
        return user