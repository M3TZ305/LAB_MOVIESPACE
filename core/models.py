from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    about = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='profiles/', blank=True,
                               validators=[FileExtensionValidator(['png', 'jpg', 'jpeg', 'webp', 'gif'])])

    def __str__(self):
        return self.user.get_username()
