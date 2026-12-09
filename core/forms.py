import unicodedata

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from .models import Profile


def validate_image(value):
    if value.size > 10 * 1024 * 1024:
        raise forms.ValidationError('This image is too large. Choose one that’s 10 MB or smaller.')
    return value


def validate_personal_name(value):
    # Marks must belong to a letter. A separator must have a name part on both sides.
    has_letter = False
    for char in value:
        category = unicodedata.category(char)
        if category.startswith('L'):
            has_letter = True
        elif has_letter and category.startswith('M'):
            continue
        elif has_letter and char in " -‐‑'’":
            has_letter = False
        else:
            break
    else:
        if has_letter:
            return
    raise forms.ValidationError("Use letters, with spaces, hyphens or apostrophes between name parts.")


class RegistrationForm(UserCreationForm):
    about = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3}))
    avatar = Profile._meta.get_field('avatar').formfield(required=False, validators=[
        *Profile._meta.get_field('avatar').validators, validate_image,
    ])
    field_order = ('first_name', 'last_name', 'username', 'email', 'password1', 'password2', 'about', 'avatar')

    class Meta(UserCreationForm.Meta):
        fields = ('first_name', 'last_name', 'email', 'username')
        widgets = {
            'first_name': forms.TextInput(attrs={'autocomplete': 'given-name'}),
            'last_name': forms.TextInput(attrs={'autocomplete': 'family-name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
        }
        help_texts = {'last_name': 'Your first and last name appear on your reviews.'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ('first_name', 'last_name', 'email'):
            self.fields[name].required = True
        for name in ('first_name', 'last_name'):
            self.fields[name].validators.append(validate_personal_name)
        self.fields['first_name'].widget.attrs['autofocus'] = True
        self.fields['username'].widget.attrs.pop('autofocus', None)

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            Profile.objects.create(user=user, about=self.cleaned_data['about'], avatar=self.cleaned_data['avatar'])
        return user


class ImageValidationMixin:
    def clean(self):
        data = super().clean()
        for field in ('featured_image', 'avatar', 'image'):
            value = data.get(field)
            if value and hasattr(value, 'size'):
                try:
                    validate_image(value)
                except forms.ValidationError as error:
                    self.add_error(field, error)
        return data
