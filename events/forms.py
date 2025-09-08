from django import forms
from .models import Event
from django.contrib.auth.forms import UserCreationForm

class EventSearchForm(forms.Form):
    query = forms.CharField(label='Search Events', max_length=100, required=False)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['query'].widget.attrs.update({'placeholder': 'Search by title...'})

class EventCreationForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'date', 'image']
        widgets = {
            'date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('email',)