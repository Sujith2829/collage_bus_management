from django import forms
from django.contrib.auth.models import User
from .models import Bus, Route, Driver, Student, BusPass, FeePayment


class BusForm(forms.ModelForm):
    class Meta:
        model = Bus
        fields = ['registration_number', 'capacity', 'bus_type', 'status', 'assigned_route']
        widgets = {
            'registration_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. KA-01-EQ-9821'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 40'}),
            'bus_type': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'assigned_route': forms.Select(attrs={'class': 'form-select'}),
        }


class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = ['name', 'source', 'destination', 'stops', 'distance', 'timing', 'fare_amount']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Central City Express'}),
            'source': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. City Bus Depot'}),
            'destination': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Campus Tech Park'}),
            'stops': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Station A, Stop B, Crossway C'}),
            'distance': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Distance in KM'}),
            'timing': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 07:15 AM - 05:30 PM'}),
            'fare_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Amount in ₹'}),
        }


class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = ['name', 'phone', 'license_number', 'experience_years', 'assigned_bus']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Driver Full Name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. +91 9876543210'}),
            'license_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'DL-1420110012345'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years of experience'}),
            'assigned_bus': forms.Select(attrs={'class': 'form-select'}),
        }


class StudentSignUpForm(forms.ModelForm):
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Choose Username'}))
    first_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Student Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm Password'}))

    class Meta:
        model = Student
        fields = ['college_id', 'department', 'year_of_study', 'phone', 'boarding_point', 'emergency_contact']
        widgets = {
            'college_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. STU-2026-091'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Computer Science'}),
            'year_of_study': forms.Select(attrs={'class': 'form-select'}, choices=[('1st Year', '1st Year'), ('2nd Year', '2nd Year'), ('3rd Year', '3rd Year'), ('4th Year', '4th Year')]),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mobile Number'}),
            'boarding_point': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Primary Boarding Stop'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Guardian / Emergency Contact'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        return cleaned_data


class PassApplicationForm(forms.ModelForm):
    class Meta:
        model = BusPass
        fields = ['route']
        widgets = {
            'route': forms.Select(attrs={'class': 'form-select'}),
        }


class FeePaymentForm(forms.ModelForm):
    class Meta:
        model = FeePayment
        fields = ['payment_method']
        widgets = {
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
        }
