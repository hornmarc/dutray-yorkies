# Dutray Yorkies — Cloudflare Pages Deployment Guide

This document explains how the Dutray Yorkies website is hosted, deployed, and maintained on **Cloudflare Pages**.

The site is a **static website** (HTML5, CSS3, JavaScript). It uses **no WordPress, no PHP, and no database**. Content (puppies, testimonials, parent dogs) lives in simple JSON files that can be edited through the Decap CMS admin panel.

---

## How It All Works (the big picture)

```
   Tracy edits content in the admin panel   (or a developer edits files)
                    |
                    v
        Change is committed to GitHub
                    |
                    v
     Cloudflare Pages detects the new commit
                    |
                    v
    Cloudflare rebuilds & publishes the site   (~1-2 minutes)
                    |
                    v
        Live at https://dutrayyorkies.com
```

Everything flows through GitHub. Cloudflare watches the GitHub repository and automatically publishes any change. There is no manual file upload step.

---

## Requirements / Accounts Needed

| Service | Purpose | Cost |
|---------|---------|------|
| **GitHub account** | Stores the website code and content | Free |
| **Cloudflare account** | Hosts and serves the website | Free |
| **Domain (dutrayyorkies.com)** | The web address | ~$10-20/year (renewal) |
| **Form service (e.g., Formspree)** | Handles contact/waiting-list form submissions | Free tier available |
| **Google Search Console** | SEO recovery + ongoing search visibility | Free |

---

## Repository

- **GitHub repo:** `https://github.com/hornmarc/dutray-yorkies`
- **Branch deployed:** `main`

Any commit pushed to `main` triggers an automatic deployment.

---

## One-Time Setup: Connect the Repo to Cloudflare Pages

1. Log in to the [Cloudflare dashboard](https://dash.cloudflare.com/).
2. Go to **Workers & Pages** > **Create application** > **Pages** > **Connect to Git**.
3. Authorize Cloudflare to access GitHub and select the `dutray-yorkies` repository.
4. Configure the build settings:
   - **Production branch:** `main`
   - **Framework preset:** `None`
   - **Build command:** *(leave blank — this is a static site with no build step)*
   - **Build output directory:** `/` *(the root, since the HTML files live at the top level)*
5. Click **Save and Deploy**.

Cloudflare will publish the site and give it a temporary preview URL like:

```
https://dutray-yorkies.pages.dev
```

**This preview URL is what we share with Tracy** to review the new site before switching the real domain.

---

## Connecting the Real Domain (Going Live)

Once Tracy approves the preview:

1. In the Cloudflare Pages project, go to **Custom domains** > **Set up a custom domain**.
2. Enter `dutrayyorkies.com` (and `www.dutrayyorkies.com`).
3. Cloudflare provides the DNS records that need to be set.

**DNS change:** The domain's DNS must point to Cloudflare. Depending on where the domain is registered:
- **Easiest:** Transfer the domain's nameservers to Cloudflare (Cloudflare guides you through this). Then Cloudflare manages DNS directly and the custom domain connects automatically.
- **Alternative:** Keep DNS where it is and add the CNAME/A records Cloudflare provides.

> **Note:** DNS changes take a few minutes to enter and up to 24-48 hours to fully propagate worldwide (usually much faster). The preview URL stays live throughout, so there is no downtime — we only flip the domain once the new site is confirmed working.

HTTPS/SSL is automatic and free with Cloudflare. No certificate setup required.

---

## Content Management (Decap CMS)

The `/admin/` folder contains the Decap CMS admin panel. Tracy uses this to manage:

- **Puppies** — name, gender, birthdate, status, description, photo, and video (YouTube/Facebook link or uploaded clip)
- **Testimonials** — family name, testimonial text, photo
- **Dams + Sires** — parent dog profiles with photo, color, weight, registration

### How editing works
1. Tracy visits `https://dutrayyorkies.com/admin/`
2. She logs in (see authentication note below)
3. She edits content in simple forms and clicks **Publish**
4. Decap commits the change to GitHub → Cloudflare redeploys → site updates in ~1-2 minutes

### Authentication setup (required for the live admin panel)
Decap CMS needs GitHub authentication so only authorized people can edit. Options:
- **Cloudflare-hosted OAuth** — deploy a small OAuth handler (there are free, one-click options) and point Decap at it.
- **Netlify Identity** — even when hosting on Cloudflare, a free Netlify account can be used purely for the login/auth step.

> Until auth is configured, content can still be updated by editing the JSON files in `/data/` and pushing to GitHub.

### Local content editing (for developers)
For local testing without GitHub auth, `admin/config.yml` contains `local_backend: true`. Run:
```
npx decap-server
```
in one terminal, and the local dev server in another, then visit `http://localhost:3000/admin/`.

> **Before going live**, `local_backend: true` should be removed from `admin/config.yml`.

---

## Local Development

Requirements: **Node.js** installed.

Start the local static server:
```
node serve.js
```
Then open `http://localhost:3000`.

`serve.js` is a zero-dependency static file server used only for local previewing. Cloudflare does not use it.

---

## Project Structure

```
/                       (web root — deployed as-is)
├── index.html          Home
├── about.html
├── puppies.html
├── adults.html
├── dams-sires.html
├── faqs.html
├── waiting-list.html
├── testimonials.html
├── contact.html
├── robots.txt          SEO: blocks old WordPress/spam paths
├── sitemap.xml         SEO: lists all pages for Google
├── css/
│   └── styles.css      All site styling (theme colors defined at top)
├── js/
│   └── main.js         Loads puppies/testimonials/dams-sires, holiday banner, mobile menu
├── data/
│   ├── puppies.json
│   ├── testimonials.json
│   ├── dams-sires.json
│   └── holiday.json    Optional holiday banner (set "active": false to hide)
├── images/
│   └── uploads/        All photos (CMS uploads land here)
├── admin/              Decap CMS content editor
│   ├── index.html
│   └── config.yml
└── serve.js            Local dev server only (not used by Cloudflare)
```

All pages use absolute paths (e.g., `/css/styles.css`), so the folder structure must be preserved at the web root.

---

## Forms (Contact + Waiting List)

The contact and waiting-list forms post to a third-party form service (e.g., Formspree). No server-side email handling is needed.

**Before launch:** replace the placeholder form endpoint (`REPLACE_WITH_FORM_ID`) in `contact.html` and `waiting-list.html` with the real endpoint from the form service account.

---

## SEO Recovery (Post-Launch Checklist)

The previous site was hacked and dropped from Google. After the clean site is live:

1. Set up **Google Search Console** and verify domain ownership.
2. Submit `sitemap.xml`.
3. If Google flagged a security/hacked issue, submit a **security review / reconsideration request** stating the site was compromised and is now clean.
4. Request **re-indexing** of key pages.
5. Use the **URL removal** tool to clear old spam URLs from results.

`robots.txt` already blocks the old WordPress/spam paths to speed this up.

---

## Ongoing Costs Summary

- **Hosting (Cloudflare Pages):** $0 — includes unlimited bandwidth and visitors.
- **Domain renewal:** ~$10-20/year (applies with any host).
- **Optional advanced features later** (on-site payments, custom login, etc.): ~$5/month only if added.

As traffic and photo content grow, hosting stays free.
