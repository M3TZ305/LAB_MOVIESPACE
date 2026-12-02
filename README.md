# MovieSpace — Beyond the screen

A complete local Django MVT lab with exactly three first-party apps: **core**, **movies**, **actors**. All request handlers are function-based views. No authentication, accounts, external API keys or build step.

Cinema Canvas: warm ivory, Manrope + editorial serif typography, asymmetrical still-image hero, real posters, monochrome actor portraits, responsive layouts and accessible forms. Original lab brief is preserved in `LAB_BRIEF.md`.

## Run on Windows

```powershell
cd 'C:\Users\moata\OneDrive\Desktop\tuwaiq works\labs\LAB_MOVIESPACE'
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000/ . The existing `.venv`, migrated SQLite database and seed media are prepared locally.

## Fresh setup

Requires Python 3.10+ compatible with the pinned Django release (the verified local environment uses Python 3.14).

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_moviespace
.\.venv\Scripts\python.exe manage.py runserver
```

`seed_moviespace` reads the bundled `movies/seed_data.json`, copies bundled static assets to deterministic `media/seed/` paths using Django storage, and creates seven films, sixteen actors, seven gallery frames and fourteen sample reviews on an empty database. Re-running does not duplicate records/files, reset existing edits, delete unrelated data or require a network connection. Exact seven count describes a fresh seeded database; visitor-created records remain. Deleted seed gallery records are restored when seeding again. Sample reviews are fictional demonstration content, not quotations or real audience submissions.

## Pages and ownership

| Page | Named URL | Route |
|---|---|---|
| Home | core:home | / |
| All Movies | movies:list | /movies/ |
| Movie Details + review POST | movies:detail | /movies/<pk>/ |
| Add Movie | movies:add | /movies/add/ |
| Edit Movie + gallery upload | movies:edit | /movies/<pk>/edit/ |
| Delete Movie confirmation | movies:delete | /movies/<pk>/delete/ |
| All Actors | actors:list | /actors/ |
| Actor Details | actors:detail | /actors/<pk>/ |
| Add Actor | actors:add | /actors/add/ |
| Edit Actor | actors:edit | /actors/<pk>/edit/ |
| Delete Actor confirmation | actors:delete | /actors/<pk>/delete/ |

Gallery removal is a POST-only action at `/movies/<pk>/gallery/<image_pk>/delete/`, scoped to its parent movie. It is not an additional page.

`core` owns the home view and shared image form validation. `movies` owns Movie, Review, MovieImage, movie forms, galleries and seeding. `actors` owns Actor and actor CRUD. Project configuration lives in `moviespace/`. Shared templates, static assets and uploaded media live at project root.

## Lab behavior

- Movie search uses `title__icontains`; actor search uses `name__icontains`. GET parameters `q`, `category`, `age_rating` combine with AND, remain selected after submission, and reset through a clean named list URL. Both lists have empty states.
- Home shows recent films (descending year), actors ranked by movie count, and newest reviews. All cards link to details; cast and filmography share one ManyToMany relationship.
- Model field types and relationships follow the brief exactly. Review scores use integer choices 1–5, form/model validators and a database constraint. Foreign keys cascade when a movie is deleted; deleting an actor preserves movies.
- ModelForms validate text, choices, years and image uploads. Files are limited to 10 MB and validated by Pillow. Every write/delete is POST with CSRF. Redirect-after-POST prevents refresh duplicates. Required uploads on create; existing images persist unless replaced on edit. Gallery accepts one image per submission: upload twice for two frames, then remove an individual frame.
- Every page extends `base.html`, including forms and confirmation pages. Named URL reversing, numeric path parameters, GET query parameters, ORM annotations and related-object loading are used throughout.
- No tracking or preference cookies. Django uses only the CSRF cookie needed for safe forms. All presentation assets are local; the app makes no external requests at runtime.

## Images and metadata

Exactly seven real films: Interstellar (2014), Inception (2010), The Dark Knight (2008), Oppenheimer (2023), Dune: Part Two (2024), The Grand Budapest Hotel (2014), and Harry Potter and the Philosopher's Stone (2001), inserted seventh. Age ratings use US theatrical classifications: PG / PG-13 / R. Additional brief examples such as 16+ are selectable without reclassifying these real films. Categories select one of a film’s genres. Michael Caine, Cillian Murphy and other cast members connect films.

All seed images are retrieved real images, not generated artwork. Posters/backdrops are discovered through Cinemeta/MetaHub; the hero uses direct Dune: Part Two and Interstellar production stills from documented sources; portraits come from Wikipedia/Wikimedia file pages. See `static/images/CREDITS.md` and `static/images/manifest.json` for per-image URLs, photographer credits, usage terms, dimensions and checksums. Posters and film stills remain copyrighted: private educational inclusion does not grant a public or commercial licence. Wikimedia portrait licences and attribution are recorded separately. Manrope is bundled under SIL OFL with its licence in `static/fonts/`. No image licence is invented.

Optional maintenance: `tools/download_seed_images.py` restores static image files from the manifest without touching the database or uploaded media. Bundled assets make this unnecessary for normal setup.

WebP copies are optimized to at most 800×1200 for posters/portraits and 1600×1000 for gallery images; no upscaling. Seed originals used by the lab live in `static/images/`; ImageFields point to storage copies under `MEDIA_ROOT`. New uploads and replacements go directly to `media/`. Removing database records does not erase stored original files, consistent with Django’s default behavior; stale-upload cleanup is intentionally separate from the lab’s record deletion.

## Verification

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test --verbosity 2
```

Tests isolate uploads in temporary media directories and cover all eleven pages, field types, three-app organization, FBVs, navigation/footer inheritance, search/filter/reset combinations and empty states, cast links and home ranking, review publication/latest ordering and invalid scores, image create/replace/keep/invalid handling, two gallery uploads and individual scoped removal, cancel/confirm/cascades, CSRF, safe HTTP methods, 404s and repeat seeding. `VERIFICATION.md` records the completed local checks.

Local development only: `DEBUG` defaults on and the fallback secret is for this lab. To use other settings, configure `DJANGO_DEBUG` and `DJANGO_SECRET_KEY`. No deployment, commit or push is performed.
