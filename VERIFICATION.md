# MovieSpace verification

Verified locally on 2026-12-02 (Asia/Riyadh), Python 3.14.8, Django 5.2.20 and Pillow 13.0.0.

## Django checks

- `manage.py check`: no issues.
- `manage.py makemigrations --check --dry-run`: no changes detected.
- Initial migrations applied successfully to SQLite.
- `manage.py test --verbosity 1`: **11 tests passed**, final run 2.116 seconds. Tests contain multiple acceptance cases and use isolated temporary upload storage.
- `git diff --check`: passed.

## Acceptance scenarios

- All 11 required page types return 200 and extend the same base navigation/footer; all views are functions.
- Exact required model field types, relationships, choices, cascade behavior and three first-party apps checked.
- Partial case-insensitive movie/actor searches, independent and combined filters, retained selection, reset links and empty states checked.
- Movie → shared cast member → second movie traversal checked; home recent movies, actor ranking and latest review ordering checked.
- Review POST, movie association, home visibility, invalid scores including fractions/out-of-range values and database score constraint checked.
- Movie/actor create, edit, valid image upload, replacement, retaining existing images and rejection of invalid image contents checked.
- Two separate gallery image uploads, detail-page rendering, individual removal, parent ownership checks, invalid uploads and POST-only removal checked.
- Movie/actor confirmation pages name records and expose cancel links; GET is non-destructive; POST deletion, movie review/gallery cascades and actor detachment checked.
- Missing/valid CSRF behavior, unsafe method rejection and unknown-ID 404 responses checked.
- Fresh seed: exactly 7 movies, 16 actors, 14 fictional demo reviews, 7 gallery frames. Running seed twice preserves counts and edits; all ImageField files resolve under temporary MEDIA_ROOT with matching static sources.

## Browser review

- Desktop home, film cards, actor portraits and editorial layout visually inspected.
- Mobile home, listing, film details, actor details and edit form inspected at 390×844; no horizontal overflow on home (375px layout width and scroll width; scrollbar consumes remaining space).
- Real images loaded without missing images on inspected home. Real production stills used for the hero, rather than generated or composite mockups.
- Combined browser search `nIGht` + Action + PG-13 produced exactly The Dark Knight and retained selections; Reset restored 7 films.
- Browser navigation The Dark Knight → Michael Caine → Inception succeeded; movie edit form displays existing cast, poster and individual gallery controls.
- Final refinements corrected the actual variable font asset, limited review radio choices to 1–5, improved fieldset semantics and made aggregated movie-list ordering explicit. Automated acceptance tests were re-run after these changes. A fresh browser tab confirmed the final variable font and five score options.

## Assets and repository

- 30 externally sourced real images (7 posters, 7 gallery images, 16 portraits), locally optimized to approximately 4.22 MB total. No generated imagery.
- `static/images/manifest.json` documents source/final URLs, image kind, dimensions, usage terms and checksums; `CREDITS.md` includes per-image attribution and transformation notes. Font licence bundled.
- Original README lab brief preserved as `LAB_BRIEF.md`; original .gitignore extended with local runtime exclusions.
- No unrelated files overwritten, no commit, no push, no public deployment. `.venv`, SQLite database and media are local and ignored by Git.

## Limits

This is the requested local development lab without authentication. Film artwork remains copyrighted and private educational inclusion is not a licence for public redistribution. Browser QA supplements automated acceptance coverage; it is not an exhaustive cross-browser/accessibility audit. Django's default record deletion retains stored files; cleanup of orphaned media is separate from database deletion.

