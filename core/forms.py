from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Seeker, Company, Job

class UserRegisterForm(UserCreationForm):
    """ Seeker ra Company duitai ko lagi user registration form """
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter email'}))
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super(UserRegisterForm, self).__init__(*args, **kwargs)
        # CSS class haru add garau (ramro UI ko lagi)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            if field_name == 'username':
                field.widget.attrs['placeholder'] = 'Enter username'
            elif field_name == 'password1':
                field.widget.attrs['placeholder'] = 'Enter password (min 8 characters)'
            elif field_name == 'password2':
                field.widget.attrs['placeholder'] = 'Confirm password'

class SeekerProfileForm(forms.ModelForm):
    """ Seeker ko additional profile data """
    class Meta:
        model = Seeker
        fields = ['phone', 'skills', 'resume']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter phone number'}),
            'skills': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter your skills (e.g. Python, Django)', 'rows': 3}),
            'resume': forms.FileInput(attrs={'class': 'form-control'}),
        }

class CompanyRegisterForm(forms.ModelForm):
    """ Company ko registration data """
    class Meta:
        model = Company
        fields = ['company_name', 'description', 'location', 'website']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Google'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Describe your company', 'rows': 3}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Kathmandu, Nepal'}),
            'website': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com'}),
        }

class JobForm(forms.ModelForm):
    """ Company le job post/edit garne form """
    class Meta:
        model = Job
        fields = ['title', 'location', 'salary', 'description', 'requirements', 'deadline']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Software Engineer'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Kathmandu'}),
            'salary': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Rs. 50,000 - 80,000'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Job description', 'rows': 4}),
            'requirements': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Requirements', 'rows': 3}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }