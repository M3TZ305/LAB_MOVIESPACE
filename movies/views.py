from django.db.models import Avg
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST, require_safe
from .models import Movie, MovieImage
from .forms import MovieForm, ReviewForm, GalleryForm


@require_safe
def movie_list(request):
    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    age_rating = request.GET.get('age_rating', '')
    movies = Movie.objects.annotate(average_score=Avg('reviews__score')).order_by('-release_year', 'title', 'pk')
    if q:
        movies = movies.filter(title__icontains=q)
    if category:
        movies = movies.filter(category=category)
    if age_rating:
        movies = movies.filter(age_rating=age_rating)
    return render(
        request,
        'movies/list.html',
        {
            'movies': movies,
            'q': q,
            'category': category,
            'age_rating': age_rating,
            'categories': Movie.CATEGORY_CHOICES,
            'age_ratings': Movie.AGE_CHOICES,
        },
    )


@require_http_methods(['GET', 'HEAD', 'POST'])
def movie_detail(request, pk):
    movie = get_object_or_404(Movie.objects.annotate(average_score=Avg('reviews__score')).prefetch_related('cast', 'images', 'reviews'), pk=pk)
    form = ReviewForm(request.POST if request.method == "POST" else None)
    if request.method == 'POST' and form.is_valid():
        review = form.save(commit=False)
        review.movie = movie
        review.save()
        return redirect(reverse('movies:detail', args=[pk]) + f'#review-{review.pk}')
    return render(request, 'movies/detail.html', {'movie': movie, 'form': form})


@require_http_methods(['GET', 'HEAD', 'POST'])
def movie_create(request):
    form = MovieForm(request.POST if request.method == "POST" else None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        return redirect(form.save())
    return render(
        request,
        'movies/form.html',
        {
            'form': form,
            'heading': 'Add a movie',
            'gallery_form': GalleryForm(),
        },
    )


@require_http_methods(['GET', 'HEAD', 'POST'])
def movie_edit(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    form = MovieForm(instance=movie)
    gallery_form = GalleryForm()
    if request.method == 'POST':
        if request.POST.get('action') == 'gallery_add':
            gallery_form = GalleryForm(request.POST, request.FILES)
            if movie.images.count() >= 4:
                gallery_form.add_error(None, 'The gallery holds four images. Remove one before adding another.')
            elif gallery_form.is_valid():
                image = gallery_form.save(commit=False)
                image.movie = movie
                image.save()
                return redirect(reverse('movies:edit', args=[pk]) + '#gallery')
        else:
            form = MovieForm(request.POST, request.FILES, instance=movie)
            if form.is_valid():
                return redirect(form.save())
    return render(
        request,
        'movies/form.html',
        {
            'form': form,
            'movie': movie,
            'heading': 'Edit movie',
            'gallery_form': gallery_form,
        },
    )


@require_POST
def gallery_delete(request, pk, image_pk):
    image = get_object_or_404(MovieImage, pk=image_pk, movie_id=pk)
    image.delete()
    return redirect(reverse('movies:edit', args=[pk]) + '#gallery')


@require_http_methods(['GET', 'HEAD', 'POST'])
def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == 'POST':
        movie.delete()
        return redirect('movies:list')
    return render(request, 'shared/confirm_delete.html', {'object': movie, 'kind': 'movie'})
