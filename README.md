# pbajjuri.github.io

Personal site and learning journal, built with [Hugo](https://gohugo.io) and the [Blowfish](https://blowfish.page) theme (v3.11.0, git submodule).

**Requires Hugo extended 0.167.0–0.170.1** (Blowfish v3.11.0's supported range). Newer Hugo versions build with a compatibility warning; CI pins a supported version.

## Writing workflow

```bash
hugo new metalmind/<topic-slug>.md   # creates a draft from archetypes/metalmind.md
hugo server -D                     # preview at http://localhost:1313 (includes drafts)
# fill in `summary:` (required: shown on cards and as the meta description), set draft: false, then:
git add . && git commit -m "metalmind: <topic>" && git push
```

> This repo is public, and so are drafts committed to it. Keep raw work notes outside this repo.

## Where things live

| What | File |
|---|---|
| Name, headline, bio, social links | `config/_default/languages.en.toml` |
| Menu | `config/_default/menus.en.toml` |
| Theme options (colors, layout, homepage) | `config/_default/params.toml` |
| Homepage intro text | `content/_index.md` |
| About page | `content/about.md` |
| Projects page (hidden: `draft: true`) and its menu entry | `content/projects.md` |
| Metalmind (learning journal) entries | `content/metalmind/` |
| Style overrides | `assets/css/custom.css` |
| Homepage background | `assets/img/backgrounds/mistnight.jpg` (regenerate with `tools/mistnight.py`, see its docstring; needs `rsvg-convert`) |
| Tab icon | `tools/favicon.svg` (regenerate `static/` icons with `python3 tools/favicon.py`; needs `rsvg-convert`) |
| Homepage "Recent" block (hidden until a post exists; re-check on theme updates) | `layouts/partials/recent-articles/main.html` |
| Root RSS feed (Metalmind entries only) | `layouts/index.rss.xml` |

## Clone with theme

```bash
git clone --recurse-submodules https://github.com/pbajjuri/pbajjuri.github.io.git
```

## Updating the theme

Pin to a release tag rather than tracking Blowfish's default branch:

```bash
git -C themes/blowfish fetch --depth=1 origin tag vX.Y.Z
git -C themes/blowfish checkout vX.Y.Z
grep -A3 hugoVersion themes/blowfish/config.toml   # check supported Hugo range; update CI's HUGO_VERSION if needed
git add themes/blowfish && git commit -m "Bump Blowfish to vX.Y.Z"
```
