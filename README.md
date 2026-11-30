# RetraQ project page

Project page for *RetraQ: Manifold-Constrained Critic Guidance for Flow Policies in RL*
([arXiv:2611.32148](https://arxiv.org/abs/2611.32148)), served at
<https://retraq.github.io/>.

Open `index.html` directly in Chrome/Safari to preview. All assets are local: math is
pre-rendered with KaTeX (fonts in `static/katex/`), so there are no CDN dependencies.

## Editing
Edit `src/index.template.html` (write math as `\( ... \)` or `$$ ... $$`), then rebuild:

    npm i katex@0.18.9 && node tools/build.js

Keep KaTeX at 0.18.9 so the generated markup matches `static/katex/katex.min.css`.
The build renders all formulas and inlines `static/data/q_values.json` into `index.html`.
The interactive manifold demo lives in `static/js/playground.js`.

## Updating
- Code button: when the code is public, replace the `<span class="btn soon" id="code-link">`
  in the template with a link to the repository.
- Numbers on the page follow the arXiv version (Tables 1, 10, 13, 15, 16, 17). Update the
  template if the paper changes.
- `static/images/teaser.png` is the paper's Figure 1, rendered from
  `sections/fig1_teaser_v1.pdf` at 2400 px width. It is also the social-preview image.

## Method video
`static/videos/method.mp4` (92 s, 1080p, silent with captions) is drawn from
`tools/method_video/film.html`; its scenes follow the method part of the RetraQ talk slides.
To change wording, timing or drawings, edit the `SC` array in `film.html` and re-render
(setup and usage at the top of `tools/method_video/render.py`):

    python tools/method_video/render.py          # all scenes
    python tools/method_video/render.py 4 8      # only scenes 4 and 8

The script also rewrites `static/images/poster_method.jpg`. Open `film.html` in a browser
and call `setScene(i); seek(t)` in the console to inspect any frame.

## Contents
- `static/videos/third_*.mp4`  third-person rollouts (0-2 online RetraQ success, 3-4 BC failure); the chest logo is blurred
- `static/videos/method.mp4`   method overview video (see above)
- `static/videos/head_*.mp4`   head camera, frame-aligned with the Q-value CSV (drives the synced chart)
- `static/images/`             paper figures rendered from PDF + video posters
- `static/js/playground.js`    exact posterior denoiser on a ring / wave manifold (R = E[A|y], J_R = Cov[A|y]/sigma^2)
