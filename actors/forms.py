from django import forms
from core.forms import ImageValidationMixin
from .models import Actor
class ActorForm(ImageValidationMixin, forms.ModelForm):
    class Meta:
        model = Actor
        fields = ['name', 'bio', 'avatar']
        widgets = {'bio': forms.Textarea(attrs={'rows': 6})}
        help_texts = {'avatar': 'Upload a real portrait (up to 10 MB). Leave unchanged to keep the current portrait.'}
