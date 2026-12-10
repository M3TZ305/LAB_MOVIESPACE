from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from actors.models import Actor
from movies.models import Movie, MovieImage, Review


class CatalogueRoleTests(TestCase):
    def setUp(self):
        self.member = get_user_model().objects.create_user('member')
        self.movie = Movie.objects.create(title='Role test', release_year=2024, featured_image='poster.jpg')
        self.actor = Actor.objects.create(name='Cast member', avatar='portrait.jpg')
        self.review = Review.objects.create(movie=self.movie, score=3, text='A regular review')
        self.image = MovieImage.objects.create(movie=self.movie, image='still.jpg')
        self.delete = reverse('movies:review_delete', args=[self.movie.pk, self.review.pk])

    def use_role(self, role):
        self.member.groups.set([Group.objects.get(name=role)])
        self.client.force_login(self.member)

    def test_editor(self):
        self.use_role('Editors')
        self.assertEqual(self.member.get_group_permissions(), {
            f'{app}.{action}_{model}' for app, model in [('movies', 'movie'), ('actors', 'actor')]
            for action in ('view', 'add', 'change', 'delete')
        })
        page = self.client.get(self.movie.get_absolute_url())
        for label in ('Edit movie', 'Delete movie'):
            self.assertContains(page, label)
        for label in ('Delete review', 'Manage gallery'):
            self.assertNotContains(page, label)
        self.assertContains(self.client.get(self.actor.get_absolute_url()), 'Edit actor')
        for action in ('add', 'edit', 'delete'):
            for app, obj in [('movies', self.movie), ('actors', self.actor)]:
                url = reverse(f'{app}:{action}', args=[] if action == 'add' else [obj.pk])
                self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.post(self.delete).status_code, 403)
        self.assertEqual(self.client.post(reverse('movies:edit', args=[self.movie.pk]),
                                          {'action': 'gallery_add'}).status_code, 403)
        self.assertEqual(self.client.post(reverse('movies:gallery_delete',
                                                  args=[self.movie.pk, self.image.pk])).status_code, 403)
        self.member.is_staff = True
        self.member.save(update_fields=['is_staff'])
        self.assertEqual(self.client.get(reverse('admin:movies_review_changelist')).status_code, 403)
        url = reverse('admin:movies_movie_delete', args=[self.movie.pk])
        self.assertEqual(self.client.post(url, {'post': 'yes'}).status_code, 302)
        self.assertFalse(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_moderator(self):
        self.use_role('Moderators')
        self.assertEqual(self.member.get_group_permissions(), {'movies.delete_review'})
        page = self.client.get(self.movie.get_absolute_url())
        self.assertContains(page, self.delete)
        self.assertNotContains(page, 'Edit movie')
        self.assertEqual(self.client.post(reverse('movies:delete', args=[self.movie.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse('actors:delete', args=[self.actor.pk])).status_code, 403)
        self.assertEqual(self.client.get(self.delete).status_code, 200)
        self.member.is_staff = True
        self.member.save(update_fields=['is_staff'])
        self.assertContains(self.client.get(reverse('admin:movies_review_changelist')), self.review.text)
        self.assertEqual(self.client.post(reverse('admin:movies_review_change', args=[self.review.pk]),
                                          {'text': 'Edited'}).status_code, 403)
        self.review.refresh_from_db()
        self.assertEqual(self.review.text, 'A regular review')
        second = Review.objects.create(movie=self.movie, score=4, text='Another review')
        self.assertEqual(self.client.post(reverse('admin:movies_review_delete', args=[second.pk]),
                                          {'post': 'yes'}).status_code, 302)
        self.assertEqual(self.client.post(self.delete).status_code, 302)
        self.assertFalse(Review.objects.filter(movie=self.movie).exists())

    def test_regular_member(self):
        self.client.force_login(self.member)
        self.assertNotContains(self.client.get(self.movie.get_absolute_url()), self.delete)
        self.assertEqual(self.client.post(self.delete).status_code, 403)
