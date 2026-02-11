from django import forms
from server.models import Notification, ServiceRequest, User

class AdminNotificationForm(forms.ModelForm):
    target_user = forms.ModelChoiceField(
        queryset=User.objects.all(), 
        required=False, 
        label="Send to Specific User (Leave empty for All)",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Notification
        fields = ['title', 'message', 'category_option', 'target_user', 'valid_until']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'category_option': forms.Select(attrs={'class': 'form-select'}),
            'valid_until': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

class ServiceStatusForm(forms.ModelForm):
    class Meta:
        model = ServiceRequest
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'})
        }
