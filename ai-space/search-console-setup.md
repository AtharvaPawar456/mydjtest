# Search Console, Bing & GA4 setup (Task 18)

The site renders these tags only when the matching environment variable is set on Render.
Nothing is sent to Google until a visitor accepts the cookie banner (GA4 uses Consent Mode v2, default "denied").

| Render env var | What it renders | Where the value comes from |
|---|---|---|
| `GOOGLE_SITE_VERIFICATION` | `<meta name="google-site-verification" content="…">` | Google Search Console → HTML tag method |
| `BING_SITE_VERIFICATION` | `<meta name="msvalidate.01" content="…">` | Bing Webmaster Tools (optional — importing from GSC is easier) |
| `GA4_MEASUREMENT_ID` | GA4 gtag.js, loaded only after cookie consent | Google Analytics → Admin → Data streams → `G-XXXXXXX` |

## 1. Google Search Console

1. Open https://search.google.com/search-console → **Add property** → **URL prefix** → `https://mydjtest.onrender.com/`.
2. Choose **HTML tag**. Copy only the `content="…"` value (not the whole tag).
3. Render dashboard → service **handmadeprojects** → **Environment** → set `GOOGLE_SITE_VERIFICATION` to that value → **Save** (Render redeploys).
4. After the deploy, check the tag: view source of https://mydjtest.onrender.com/ and search for `google-site-verification`.
5. Back in Search Console click **Verify**.
6. **Sitemaps** → submit `https://mydjtest.onrender.com/sitemap.xml`.
7. Optional: **URL inspection** → request indexing for the home page, `/productlist/`, `/college/`, `/school/`, `/workshops/`.

If you later move to a custom domain (e.g. handmadeprojects.in), add it as a new property (a **Domain** property via DNS TXT is best) and submit its sitemap too.

## 2. Bing Webmaster Tools

1. Open https://www.bing.com/webmasters → **Import your sites from Google Search Console** → sign in with the same Google account. Done — no tag needed.
2. Only if you don't import: choose the meta-tag method and set `BING_SITE_VERIFICATION` on Render.

## 3. Google Analytics 4 (optional)

1. https://analytics.google.com → **Admin → Create property** → add a **Web** data stream for `https://mydjtest.onrender.com`.
2. Copy the **Measurement ID** (`G-…`) → set `GA4_MEASUREMENT_ID` on Render.
3. Test: open the site in a private window, accept the cookie banner, then check **Reports → Realtime**.
   Before you accept, no request goes to googletagmanager.com.

## Notes

- Leaving a variable empty removes its tag — safe to deploy without them.
- `/dashboard/` is `noindex` and not in the sitemap; empty sections (accessories, AI content, videos, earn tasks) are hidden from the sitemap and show a `noindex` "coming soon" page until content is added.
