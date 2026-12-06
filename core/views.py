from django.db.models import Avg, Count
from django.shortcuts import render
from django.views.decorators.http import require_safe
from movies.models import Movie, Review
from actors.models import Actor


@require_safe
def home(request):
    movies = Movie.objects.annotate(average_score=Avg('reviews__score')).order_by('-release_year', 'title')[:4]
    actors = Actor.objects.annotate(movie_count=Count('movies')).order_by('-movie_count', 'name')[:4]
    collection = Movie.objects.prefetch_related('images')
    hero = collection.filter(title="Harry Potter and the Philosopher's Stone").first() or collection.first()
    remaining = collection.exclude(pk=hero.pk) if hero else collection.none()
    secondary = remaining.filter(title='Interstellar').first() or remaining.first()
    return render(
        request,
        'core/home.html',
        {
            'movies': movies,
            'actors': actors,
            'reviews': Review.objects.select_related('movie')[:3],
            'hero': hero,
            'secondary': secondary,
            'movie_count': Movie.objects.count(),
        },
    )
