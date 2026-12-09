from unittest.mock import patch

from bs4 import BeautifulSoup
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from movies.models import Movie, Review
from .forms import RegistrationForm
from .models import Profile
from .tests import upload


@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.InMemoryStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class ProfileTests(TestCase):
    def setUp(self):
        self.data = dict(username='demo.reader', email='reader@example.org', first_name='  نُورة  ',
                         last_name="O’Neill-Smith", password1='Test-Orbit#8042', password2='Test-Orbit#8042')

    def test_unicode_names_and_invalid_characters(self):
        for name in ["Jean-Luc", "Anne Marie", "D'Arcy", " Jose\u0301 ", "عبد الرحمن", "श्रेया", "李"]:
            form = RegistrationForm({**self.data, 'first_name': name})
            self.assertTrue(form.is_valid(), form.errors)
            self.assertEqual(form.cleaned_data['first_name'], name.strip())
        for field in ('first_name', 'last_name'):
            for value in ['', '   ', 'R2D2', 'Ali🙂', 'A/B', '---', '-Ana', "O''Brien", '1'*151, 'A'*151]:
                form = RegistrationForm({**self.data, field: value})
                self.assertIn(field, form.errors)
            data = self.data.copy()
            del data[field]
            self.assertIn(field, RegistrationForm(data).errors)

    def test_create_profile_with_photo_and_atomic_rollback(self):
        url = reverse('core:register')
        bad = self.client.post(url, {**self.data, 'avatar': SimpleUploadedFile('avatar.jpg', b'invalid')})
        self.assertIn('avatar', bad.context['form'].errors)
        with patch('core.forms.Profile.objects.create', side_effect=RuntimeError), self.assertRaises(RuntimeError):
            self.client.post(url, self.data)
        self.assertFalse(get_user_model().objects.filter(username=self.data['username']).exists())
        self.assertRedirects(self.client.post(url, {**self.data, 'avatar': upload(), 'about': 'Film fan.'}),
                             reverse('core:login'))
        member = get_user_model().objects.get(username=self.data['username'])
        self.assertEqual(member.get_full_name(), 'نُورة O’Neill-Smith')
        self.assertEqual(member.profile.about, 'Film fan.')
        self.assertTrue(member.profile.avatar.storage.exists(member.profile.avatar.name))
        response = self.client.get(reverse('core:profile', args=[member.username]))
        for value in [member.get_full_name(), member.profile.avatar.url, 'Film fan.']:
            self.assertContains(response, value)
        self.assertNotContains(response, member.email)
        self.assertEqual(Profile.objects.count(), 1)

    def test_review_and_nav_links_without_creating_profiles(self):
        user = get_user_model().objects.create_user('old.user', first_name='Noura', last_name='Saleh')
        movie = Movie.objects.create(title='Film', release_year=2024, featured_image=upload())
        for i, score in enumerate([1, 3, 4, 4]):
            Review.objects.create(movie=movie, author=user, score=score, text=f'Review number {i}')
        self.client.force_login(user)
        url = reverse('core:profile', args=[user.username])
        self.assertEqual(url, '/profile/old.user/')
        for page in ['/', movie.get_absolute_url()]:
            soup = BeautifulSoup(self.client.get(page).content, 'html.parser')
            menu = soup.select_one('.account-menu')
            self.assertFalse(menu.has_attr('open'))
            self.assertIn(user.get_full_name(), menu.summary['aria-label'])
            self.assertEqual(menu.img['src'], '/media/defaults/avatar.svg')
            self.assertEqual(menu.a['href'], url)
            self.assertEqual(menu.a.text, 'My Profile')
            self.assertEqual(menu.form['method'], 'post')
            self.assertEqual(menu.button.text, 'Sign Out')
            for link in soup.select('.review-author a'):
                self.assertEqual(link['href'], url)
                self.assertEqual(link.strong.text, user.get_full_name())
                self.assertEqual(link.small.text, '@old.user')
                self.assertTrue(link.img['src'].endswith('/media/defaults/avatar.svg'))
        self.assertFalse(Profile.objects.exists())
        self.client.logout()
        response = self.client.get(url)
        self.assertContains(response, 'Noura Saleh')
        self.assertContains(response, 'Average score 3.0/5')
        for i in range(4):
            self.assertContains(response, f'Review number {i}')
        self.client.get(url)
        self.assertEqual(Profile.objects.count(), 1)
        for field in ['first_name', 'last_name']:
            setattr(user, field, '')
            user.save(update_fields=[field])
            response = self.client.get(url)
            self.assertContains(response, '<h1>old.user</h1>', html=True)
            setattr(user, field, 'Restored')
            user.save(update_fields=[field])

    def test_names_are_read_only_on_public_profiles(self):
        user = get_user_model().objects.create_user('member', first_name='First', last_name='Last')
        other = get_user_model().objects.create_user('visitor')
        for actor in (user, other):
            self.client.force_login(actor)
            response = self.client.post(reverse('core:profile', args=[user.username]), {'first_name': 'Changed'})
            self.assertEqual(response.status_code, 405)
        user.refresh_from_db()
        self.assertEqual(user.get_full_name(), 'First Last')
        self.assertFalse(Profile.objects.exists())
        native = admin.site.get_model_admin(get_user_model())
        self.assertTrue({'username','first_name','last_name'}.issubset(native.search_fields))
