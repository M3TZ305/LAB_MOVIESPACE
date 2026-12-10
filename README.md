# MovieSpace

MovieSpace is a Django movie catalogue. Visitors can browse films and cast profiles, filter the collection and read audience reviews. Signed-in users can rate films and publish reviews.

## Run locally on Windows

From the directory containing `manage.py`, run these commands in PowerShell. The project has been tested with Python 3.14.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_moviespace
.\.venv\Scripts\python.exe manage.py runserver
```

The dependency versions in `requirements.txt` are pinned from the project virtual environment using `pip freeze`.

Open [MovieSpace locally](http://127.0.0.1:8000/). For subsequent sessions, run just the final command.

On a fresh database, `seed_moviespace` loads **10 movies, 28 actors, 20 gallery images and 44 sample reviews linked to 10 fictional reviewers** using the bundled assets. Running it again can restore deleted sample entries. Newly seeded reviewers have no usable password. Local records live in `db.sqlite3` and uploads in `media/`.

The film and actor indexes show six entries per page. The film index supports title search, multiple categories (matching any selected category) and Saudi age ratings. Film cards and detail pages show the average review score.

## Accounts and reviews

Open the avatar menu in the navigation bar. Guests see **Sign In** and **Create Account**. Signed-in users see **My Profile** and **Sign Out**.

Registration requires first name, last name, email, username and password. A biography and portrait are optional. Sign in with the username and password. Public profiles show the membership date, review history, review count and average score. Reviews link to the author's profile and display their name, username and avatar. Email stays private. A signed-in reviewer gives a film a score from 1 to 5. Django assigns the review to the current user and film on the server. Historical reviews with no known author display **Legacy review**.

## Database transactions

- **New registrations.** `RegistrationForm.save()` in `core/forms.py` uses `transaction.atomic()` to save the Django user and its one-to-one profile together. Both database records commit on success. If profile creation raises an exception, Django rolls back the user insert. The registration test exercises this failure through the registration page.
- **Existing accounts.** Opening a public profile calls `get_or_create(user=member)`. The one-to-one constraint keeps a single profile per user. Existing credentials and review links stay valid. The navbar and review list can display a fallback avatar before a profile exists.
- **Sample data.** The `seed_moviespace` command wraps its database writes in one transaction. A failure rolls back the database changes from that run. Uploaded files are managed separately by Django storage.

## Django Admin and permissions

Create the initial administrator from the project directory and sign in at [Django Admin](http://127.0.0.1:8000/admin/).

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

| Role | Access |
| --- | --- |
| Visitor | Browse films, cast, public profiles and reviews. |
| Registered member | Publish reviews and ratings under their own account. |
| Active staff | Sign in to Django Admin. Model permissions determine which records and actions appear. |
| Editors group | View, add, change and delete movies and actors. Gallery images and reviews have separate permissions. |
| Moderators group | Delete individual reviews from the site or admin, including unflagged reviews. The role cannot edit reviews. |
| Superuser | Manage all records, users, groups and permissions. |

Migration `movies.0005_catalogue_roles` configures both groups. Assign users under **Users → Groups**. Group permissions apply on the public site. Enable **Staff status** separately for accounts that need Django Admin. Django combines permissions from all assigned groups and individual grants. Signed-in members can still post their own reviews. Gallery uploads and removals require movie editing access and the matching image permission.

## Sessions

The local development server keeps sessions in memory. Restarting `runserver` requires every account to sign in again, including administrators. Site and admin share the same login and logout within a running server. Browser sessions expire on normal browser exit and after 30 minutes without a request. With browser storage and JavaScript available, closing the last MovieSpace tab also ends access on the next request after a ten-second navigation grace period. Browser crashes or session restore can suppress close events; the server-side timeout still applies. This policy includes Django Admin.

## Project layout

- `core/` contains the home page, shared image validation and acceptance tests.
- `movies/` handles movies, cast selection, reviews, gallery images and sample data.
- `actors/` handles actor profiles and filmographies.
- `moviespace/` contains Django settings and project URLs.
- `templates/` and `static/` contain the shared layout, styles, scripts and bundled assets.

## Checks

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```

The tests use a separate database and temporary uploads. They cover registration rollback, legacy profiles, permissions, navigation, search, filters, reviews, image management, editing, deletion and sample data.

See the [image credits](static/images/CREDITS.md) and [font licence](static/fonts/OFL.txt).
