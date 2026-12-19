# 3R · Geoeconomic Architects website

Static, bilingual (English / French) website. No build step and no external services:
fonts, images and video are all in `assets/`.

## Structure

| Path | What it is |
|---|---|
| `index.html` | Home page (welcome film, house, heritage, services, advisory, reach, publications, contact) |
| `perspectives/2027-perspectives.html` | Web edition of *2027 Perspectives* |
| `assets/css/site.css` | All styles (colours and fonts are set at the top under "Tokens") |
| `assets/js/site.js` | Language switch, menu, welcome film player, scroll animations |
| `assets/video/` | Welcome film: `welcome-{en,fr}[-portrait].{mp4,webm}` + poster images |
| `assets/docs/` | Downloadable PDFs |
| `assets/img/` | Logo (vector), crest, portrait, photos |
| `video-source/` | Source of the welcome film (edit, then re-render) |

## Editing text

Every sentence exists twice, once per language:

```html
<p data-l="en">English text</p>
<p data-l="fr">Texte français</p>
```

Change both. The visitor's language is picked from their browser, can be switched with
the EN/FR buttons, and can be forced with `?lang=fr` in the address.

## Adding a publication

1. Put the PDF in `assets/docs/`.
2. In `index.html`, find the comment `More publications` and copy one `<a class="pub">…</a>` block.
3. Update the title, date, summary (EN and FR) and the link.
4. Optional: for a web edition, copy `perspectives/2027-perspectives.html` and replace its content.

## Re-rendering the welcome film

Needs Node.js, Playwright and ffmpeg:

```bash
cd video-source
node render.js                      # renders the 4 MP4s + posters
for f in ../assets/video/*.mp4; do ffmpeg -y -i "$f" -c:v libvpx-vp9 -b:v 0 -crf 38 -an "${f%.mp4}.webm"; done
```

Texts are at the top of `video-source/intro.html` (`T.en` / `T.fr`). Open the file in a browser
to preview it live (`intro.html?lang=fr&w=1920&h=1080`).

## Publishing

Any static host works (GitHub Pages, Netlify, Cloudflare Pages, Squarespace is **not** needed).
For GitHub Pages: put the contents of this folder at the root of a repository, then
Settings → Pages → Deploy from branch → `main` / root. To use your own domain later, add it under
Settings → Pages → Custom domain and create the DNS records GitHub shows you (in Squarespace Domains).
Google Workspace e-mail (MX records) is not affected by pointing the website to GitHub.
