from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse


class Movie(models.Model):
    CATEGORY_CHOICES = [('Action', 'Action'), ('Adventure', 'Adventure'), ('Comedy', 'Comedy'), ('Drama', 'Drama'), ('Fantasy', 'Fantasy'), ('Horror', 'Horror'), ('Sci-Fi', 'Science fiction'), ('Thriller', 'Thriller')]
    AGE_CHOICES = [('G', 'G'), ('PG', 'PG'), ('PG-13', 'PG-13'), ('16+', '16+'), ('R', 'R'), ('18+', '18+')]
    title = models.CharField(max_length=220)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField(validators=[MinValueValidator(1888), MaxValueValidator(2100)])
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    age_rating = models.CharField(max_length=10, choices=AGE_CHOICES)
    cast = models.ManyToManyField('actors.Actor', related_name='movies', blank=True)
    featured_image = models.ImageField(upload_to='movies/')

    class Meta:
        ordering = ['-release_year', 'title', 'pk']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('movies:detail', args=[self.pk])


class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=[(n, str(n)) for n in range(1, 6)], validators=[MinValueValidator(1), MaxValueValidator(5)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']
        constraints = [models.CheckConstraint(condition=models.Q(score__gte=1, score__lte=5), name='review_score_1_to_5')]


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='galleries/')

    class Meta:
        ordering = ['pk']
