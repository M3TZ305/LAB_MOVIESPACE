# MovieSpace

MovieSpace is a Django movie catalogue. Visitors can search movies by title, category and age rating, explore an actor's filmography, and post reviews scored from 1 to 5. They can also add, edit and delete movies and actors, upload posters and portraits, and manage movie galleries. All pages are public.

## Run locally on Windows

From the directory containing `manage.py`, run these commands in PowerShell. The project has been tested with Python 3.14.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_moviespace
.\.venv\Scripts\python.exe manage.py runserver
```

Open [MovieSpace locally](http://127.0.0.1:8000/). For subsequent sessions, run just the final command.

On a fresh database, `seed_moviespace` loads **10 movies, 28 actors, 20 gallery images and 44 sample reviews** using the bundled assets. Running it again can restore deleted sample entries. Local records live in `db.sqlite3` and uploads in `media/`.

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

The tests use a separate database and temporary uploads. They cover navigation, search, filters, reviews, image management, editing, deletion and sample data.

See the [image credits](static/images/CREDITS.md) and [font licence](static/fonts/OFL.txt).
