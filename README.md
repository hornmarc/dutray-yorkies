# Dutray Yorkies Static Rebuild

Clean static rebuild starter for Dutray Yorkies.

## Current setup
- Static HTML/CSS/JS
- Puppy listings live in `data/puppies.json`
- Admin starter files live in `/admin` for Decap CMS, but GitHub OAuth must be configured before daughter/editor login will work.
- Contact form currently uses a Formspree placeholder in `contact.html`.

## Local preview
Use VS Code Live Server or run:

```bash
python -m http.server 8080
```

Then visit `http://localhost:8080`.

## Cloudflare Pages
Recommended deploy path: GitHub repo connected to Cloudflare Pages.
Build command: leave blank.
Build output directory: `/` or root.

## Puppy photos

In the admin editor, open **Puppy Listings → Puppies** and choose a puppy.
Use **Main Photo** for the first image and the optional **Second Photo** for
another picture of the same puppy, then save/publish as usual. Both pictures
appear in the puppy card, with the second below the first on desktop and mobile.
Leave Second Photo empty to keep the existing single-photo layout.

For direct JSON edits, keep `photo` as the main image path and optionally add
`"photo2": "/images/uploads/your-second-photo.jpg"` to that puppy's record in
`data/puppies.json`. Existing records need no migration.

Check listing compatibility with `node --test tools/test_puppy_photos.js`.
