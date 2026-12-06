from django import forms


def validate_image(value):
    if value.size > 10 * 1024 * 1024:
        raise forms.ValidationError('Please choose an image smaller than 10 MB.')
    return value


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
