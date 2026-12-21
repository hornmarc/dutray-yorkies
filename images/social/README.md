# Social sharing image

`dutray-yorkies.jpg` is a 1200 × 630 JPEG made from the existing authentic
`images/uploads/hero/frontpage-slider.jpg`. The entire original photograph and
Dutray Yorkies script are retained, proportionally resized and framed with the
website's cream, rose and brown colors. No generated photography is used in the
committed asset. All nine public pages reference this same dedicated image.

Recreate from the repository root with ImageMagick:

```sh
convert images/uploads/hero/frontpage-slider.jpg -resize 1160x590 -background '#fff8f3' -gravity center -extent 1172x602 -bordercolor '#d9a7a0' -border 3 -background '#4f3832' -extent 1200x630 -strip -quality 92 images/social/dutray-yorkies.jpg
```

Metadata lives directly in each HTML head; there is no client-side metadata
injection or build requirement. Page titles and descriptions match each page's
existing SEO copy. Canonicals use the production domain and sitemap paths,
with `/` as the homepage canonical (including visits through `/index.html`).
The CMS administration page is outside the public marketing pages.

## Verification

Start `node serve.js` and run `python tools/test_social_metadata.py`.
The standard-library-only check fetches all public pages and the image as
Twitter, Facebook and LinkedIn crawlers without running JavaScript. It checks
unique titles/descriptions, canonical URLs, complete cards, robots permission,
HTTP status, MIME type, and actual JPEG dimensions and size.

Use `SOCIAL_TEST_BASE_URL=https://PREVIEW_HOST python tools/test_social_metadata.py`
to repeat against a public branch preview when available. Production image URLs
remain absolute HTTPS URLs even on previews; the test maps their paths to the
host under test. Before production deployment, the new image URL on the
production domain is expected to be unavailable. After the approved deployment,
run the same check with `SOCIAL_TEST_BASE_URL=https://dutrayyorkies.com` and refresh
cached shares using the social platforms' debuggers. Local crawler checks cannot
prove that a hosting-level firewall or bot challenge permits real social crawlers.
