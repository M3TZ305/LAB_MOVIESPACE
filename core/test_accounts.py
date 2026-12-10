from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import Client, TestCase
from django.urls import reverse

from movies.models import Movie, MovieImage, Review


class AccountTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.password = 'Quiet-Orbit!7305'
        cls.viewer = get_user_model().objects.create_user('reader', password=cls.password, first_name='Noura',
                                                     last_name='Saleh', email='noura@example.org')
        cls.staff = get_user_model().objects.create_user('editor', is_staff=True)
        cls.movie = Movie.objects.create(title='Screen Test', release_year=2024, category='Drama',
                                         age_rating='PG', featured_image='movies/test.jpg')
        cls.image = MovieImage.objects.create(movie=cls.movie, image='galleries/test.jpg')

    def test_registration_and_password_validation(self):
        url = reverse('core:register')
        data = {'first_name': 'Hana', 'last_name': 'Ali', 'email': 'hana@example.org',
                'username': 'new-reader', 'password1': self.password, 'password2': self.password,
                'is_superuser': 'on', 'is_staff': 'on', 'next': self.movie.get_absolute_url()}
        response = self.client.post(url, data, follow=True)
        self.assertEqual(response.request['PATH_INFO'], reverse('core:login'))
        self.assertContains(response, 'Account created')
        account = get_user_model().objects.get(username='new-reader')
        self.assertEqual((account.first_name, account.last_name, account.email), ('Hana', 'Ali', 'hana@example.org'))
        self.assertTrue(account.check_password(self.password))
        self.assertFalse(account.is_staff or account.is_superuser)
        self.assertIn('username', self.client.post(url, data).context['form'].errors)
        for password, confirmation in [('123', '123'), (self.password, 'different')]:
            response = self.client.post(url, {**data, 'username': 'another', 'password1': password, 'password2': confirmation})
            self.assertIn('password2', response.context['form'].errors)
        for name, value in [('email', 'invalid'), ('email', ''), ('first_name', '  '), ('last_name', '')]:
            response = self.client.post(url, {**data, 'username': 'another', name: value})
            self.assertIn(name, response.context['form'].errors)
        self.assertFalse(get_user_model().objects.filter(username='another').exists())
        login = self.client.post(reverse('core:login'), {'username': account.username, 'password': self.password})
        self.assertRedirects(login, '/')
        self.assertEqual(self.client.session['_auth_user_id'], str(account.pk))

    def test_login_destination_and_logout(self):
        url = reverse('core:login')
        credentials = {'username': self.viewer.username, 'password': self.password}
        invalid = self.client.post(url, {**credentials, 'password': 'incorrect'})
        self.assertTrue(invalid.context['form'].non_field_errors())
        for destination, expected in [(self.movie.get_absolute_url(), self.movie.get_absolute_url()),
                                      ('https://example.org/', '/'), ('//example.org/', '/')]:
            self.assertRedirects(self.client.post(url, {**credentials, 'next': destination}), expected)
            self.assertContains(self.client.get('/'), self.viewer.username)
            self.assertEqual(self.client.get(reverse('core:logout')).status_code, 405)
            self.assertRedirects(self.client.post(reverse('core:logout')), '/')
            self.assertNotIn('_auth_user_id', self.client.session)
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.viewer)
        self.assertEqual(strict.post(reverse('core:logout')).status_code, 403)

    def test_site_and_admin_session_expiry(self):
        from django.conf import settings
        self.staff.set_password(self.password)
        self.staff.save(update_fields=['password'])
        for user, login_url in [(self.viewer, reverse('core:login')), (self.staff, reverse('admin:login'))]:
            client = Client()
            client.post(login_url, {'username': user.username, 'password': self.password, 'next': '/'})
            session = client.session
            self.assertEqual(session['_auth_user_id'], str(user.pk))
            self.assertTrue(session.get_expire_at_browser_close())
            self.assertEqual(session.get_expiry_age(), 1800)
            self.assertFalse(client.cookies[settings.SESSION_COOKIE_NAME]['max-age'])
            client.cookies['moviespace_closed'] = '1'
            client.cookies['moviespace_navigating'] = '1'
            self.assertContains(client.get('/'), 'Sign Out')
            del client.cookies['moviespace_navigating']
            self.assertNotContains(client.get('/'), 'Sign Out')
            self.assertNotIn('_auth_user_id', client.session)

    def test_local_session_restart_and_logout(self):
        from django.contrib.auth import SESSION_KEY
        from django.core.cache import caches

        admin = get_user_model().objects.create_superuser('restart-admin', password=self.password)
        with self.settings(SESSION_ENGINE='django.contrib.sessions.backends.cache',
                           SESSION_COOKIE_NAME='moviespace_dev_session'):
            for account, endpoint in [(self.viewer, 'core:login'), (admin, 'admin:login')]:
                client = Client()
                credentials = {'username': account.username, 'password': self.password}
                client.post(reverse(endpoint), credentials)
                for page in ['/', reverse('movies:list'), reverse('actors:list')]:
                    response = client.get(page)
                    self.assertContains(response, 'Sign Out')
                    self.assertIn('no-store', response.headers['Cache-Control'])
                caches['default'].clear()  # A restarted process has an empty local cache.
                self.assertNotContains(client.get('/'), 'Sign Out')
                self.assertNotIn(SESSION_KEY, client.session)
                client.post(reverse(endpoint), credentials)
                previous_cookie = client.cookies['moviespace_dev_session'].value
                client.post(reverse('core:logout'))
                client.cookies['moviespace_dev_session'] = previous_cookie
                self.assertNotContains(client.get(reverse('movies:list')), 'Sign Out')
                self.assertRedirects(client.get('/admin/'), '/admin/login/?next=/admin/')
                self.assertNotIn(SESSION_KEY, client.session)

    def test_review_ownership_and_legacy_display(self):
        url = self.movie.get_absolute_url()
        Review.objects.create(movie=self.movie, text='Historical review', score=3)
        guest = self.client.get(url)
        self.assertContains(guest, 'Join MovieSpace to share your perspective.')
        self.assertNotContains(guest, 'class="review-form"')
        self.assertContains(guest, 'Legacy review')
        data = {'text': 'My review', 'score': 4, 'author': self.staff.pk}
        self.assertRedirects(self.client.post(url, data), reverse('core:login') + '?next=' + url)
        self.assertEqual(self.movie.reviews.count(), 1)
        self.client.force_login(self.viewer)
        self.assertTrue(self.client.post(url, {**data, 'score': 6}).context['form'].errors)
        published = self.client.post(url, data, follow=True)
        review = Review.objects.get(text='My review')
        self.assertEqual(review.author, self.viewer)
        self.assertContains(published, 'Your review was published.')
        self.client.logout()
        for path in (url, '/'):
            response = self.client.get(path)
            self.assertContains(response, 'Noura Saleh')
            self.assertContains(response, '@reader')
            self.assertNotContains(response, self.viewer.email)
        self.viewer.first_name = self.viewer.last_name = ''
        self.viewer.save(update_fields=['first_name', 'last_name'])
        self.assertContains(self.client.get(url), '<strong>reader</strong>', html=True)
        self.assertEqual(self.movie.reviews.count(), 2)

    def test_movie_permissions_on_direct_requests(self):
        add = reverse('movies:add')
        edit = reverse('movies:edit', args=[self.movie.pk])
        delete = reverse('movies:delete', args=[self.movie.pk])
        gallery = reverse('movies:gallery_delete', args=[self.movie.pk, self.image.pk])
        change = Permission.objects.get(content_type__app_label='movies', codename='change_movie')
        self.viewer.user_permissions.add(change)
        for user, status in [(None, 302), (self.viewer, 403), (self.staff, 403)]:
            if user:
                self.client.force_login(user)
            for url in [add, edit, delete, gallery]:
                for method in (self.client.get, self.client.post):
                    response = method(url)
                    self.assertEqual(response.status_code, status)
                    if user is None:
                        self.assertTrue(response.url.startswith(reverse('core:login') + '?next='))
            self.assertEqual(self.client.post(edit, {'action': 'gallery_add'}).status_code, status)
            self.assertNotContains(self.client.get(self.movie.get_absolute_url()), 'Manage gallery')
        self.staff.user_permissions.add(change)
        self.assertEqual(self.client.get(edit).status_code, 200)
        self.assertNotContains(self.client.get(self.movie.get_absolute_url()), 'Manage gallery')
        self.assertEqual(self.client.post(gallery).status_code, 403)
        self.staff.user_permissions.add(Permission.objects.get(codename='delete_movieimage'))
        self.assertContains(self.client.get(self.movie.get_absolute_url()), 'Manage gallery')
        self.assertEqual(self.client.get(add).status_code, 403)
        self.assertEqual(self.client.post(delete).status_code, 403)
        self.assertEqual(self.client.post(gallery).status_code, 302)
        self.assertTrue(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_admin_review_author_is_assigned_and_read_only(self):
        admin = get_user_model().objects.create_superuser('administrator')
        self.client.force_login(admin)
        payload = {'movie': self.movie.pk, 'score': 4, 'text': 'Editorial review', 'author': self.viewer.pk}
        url = reverse('admin:movies_review_add')
        self.assertNotIn('author', self.client.get(url).context['adminform'].form.fields)
        self.assertEqual(self.client.post(url, payload).status_code, 302)
        review = Review.objects.get(text='Editorial review')
        self.assertEqual(review.author, admin)
        self.assertEqual(self.client.post(reverse('admin:movies_review_change', args=[review.pk]),
                                          {**payload, 'text': 'Updated review'}).status_code, 302)
        review.refresh_from_db()
        self.assertEqual(review.author, admin)
