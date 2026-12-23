# Rogues Gallery

A pocket-book web edition for a poetry anthology: open the cover, turn the leaves, read it on a phone or a laptop. One self-contained `index.html`. No framework, no build step, no dependencies, no server.

Volume one is *a poetics of sex* by Bradley Royes.

**Read it:** https://bradleycr.github.io/a-poetics-of-sex/

**Why some of it still says "a poetics of sex":** Rogues Gallery is the project name; *A Poetics of Sex* is the volume's title, so the cover, spine, PDFs, and repo slug keep the volume title. See [CHANGELOG.md](CHANGELOG.md) for the naming note and edition history.

This repository is both the live edition and the template for the next one. It is marked as a GitHub template: click **Use this template → Create a new repository** to start a clean copy. Everything you need to make another web edition is in the single `index.html`: the type, the paper, the cover, the turning pages, and the poems. Replace those things. Publish the folder.

## Start another edition

1. Copy the repository without the old history. On GitHub, **Use this template → Create a new repository** creates a clean copy; otherwise clone:

   ```bash
   git clone https://github.com/bradleycr/a-poetics-of-sex.git my-anthology
   cd my-anthology
   rm -rf .git
   git init -b main
   ```

   Or download the ZIP from GitHub and work in that folder. If you are making the next volume for this same project, just copy `index.html` into a new repository.

2. Empty the edition. Search `index.html` for every occurrence of the old title, author, year, and poems, and replace or remove them:

   | What | Where to look |
   | --- | --- |
   | Browser tab title | `<title>` in `<head>` |
   | Social/link preview text | update the existing `<meta name="description">`, `og:*`, and `twitter:*` in `<head>` |
   | Spine text | `.spine span` |
   | Cover | `#cover-src` (`cv-kicker`, `cv-title`, `cv-author`, `cv-foot`) |
   | Half-title page | the first `.leaf` in `#pages`, inside `.ht` |
   | Visible contents page | `.contents` inside the first recto leaf |
   | Tappable Contents drawer | `#toc-data` |
   | Poem pages | the children of `#pages` |
   | Colophon | the `.leaf.recto.col` at the end, inside `.col-block` |
   | Print companions | the PDFs in the repository root |

   This edition already carries description and social-preview tags; replace them along with the `<title>` when you make yours.

3. Replace the pages. Every direct child of `<div id="pages" hidden>` is one leaf of the book. The reader numbers, pairs, and turns them from that order. Keep the order alternating right-hand (`recto`) and left-hand (`verso`), beginning with a recto.

4. Replace the contents. There are two lists, and they must agree:

   - the visible Contents leaf: `<div class="contents"><ol>…</ol></div>`
   - the hidden, tappable list: `#toc-data` (`<li data-folio="5">Title</li>`)

   The folio numbers are handwritten, not calculated. Every poem page has its own displayed page number in `<div class="folio">`. If you add, cut, or reorder a leaf, renumber the folios and both contents lists. Untitled pieces use an italic incipit: add `class="inc"` to the `.ct` span in the visible list and wrap the title in `<i>` in `#toc-data`.

5. Replace the PDFs or delete them. `a-poetics-of-sex.pdf` and `a-poetics-of-sex-us-paperback.pdf` are separate print exports, not built by `index.html` and not linked from the web reader. A web-only edition needs only `index.html` (and optionally `robots.txt`).

6. Preview it. Open `index.html` directly, or serve the folder:

   ```bash
   python3 -m http.server 8000
   # http://localhost:8000
   ```

7. Publish it. On GitHub, open **Settings → Pages** and serve from the `main` branch, root folder. The edition appears at:

   ```text
   https://<your-user>.github.io/<your-repo>/
   ```

   There is nothing to build. Any static host can serve the same folder. There are no API keys, cookies, analytics, or external requests; the font, styles, and script are all inside `index.html`.

## How a leaf works

The markup in `#pages` is ordinary HTML. The reader clones each leaf into the book, so a leaf's classes and inline style travel with it.

A poem page looks like this:

```html
<article class="leaf poem-page recto" style="--lead:4.5021cqw;--scale:1">
  <div class="block">
    <div class="poem" style="font-size:calc(3.1582cqw * var(--scale));line-height:var(--lead);">
      <h2 style="font-size:calc(3.427cqw * var(--scale));">Title</h2>
      <div class="verse">
        <div class="st">
          <p>first line</p>
          <p>second line</p>
        </div>
        <div class="st">
          <p>next stanza</p>
        </div>
      </div>
    </div>
  </div>
  <div class="folio">5</div>
</article>
```

- `recto` / `verso` sets the side and the mirrored margins. Change it with the leaf's position, not independently of the page order.
- `<div class="st">` is a stanza; `<p>` is a line. A long line wraps naturally. There is no blank-line parsing and no markdown pass — the HTML is the manuscript.
- An untitled poem has no `<h2>`, and its leaf gets `centre`, which centres the block and poem on the page. (`mid` appears on many leaves as a historical alignment marker; it has no CSS rule of its own, so keep it or leave it off.)
- Other available treatments: `letter` (right-aligned title and sign-off), `formula` (equations in a table and notes), `cols` on `.poem` (two-column verse), and `coda` (centred closing piece, no folio). For a long poem, split it across consecutive leaves and repeat the title/continuation as this edition does.
- Blank leaves are `<div class="leaf verso blank"></div>` (or `recto blank`). They are real leaves and keep the spread rhythm.
- `--scale` shrinks type for a tight page; `--lead` sets the line height in `cqw`. Keep the default unless a page genuinely needs the adjustment, and check the result on a narrow screen and a wide one.

Front matter uses the same leaf system:

```html
<div class="leaf recto half">…</div>   <!-- half-title -->
<div class="leaf verso blank"></div>   <!-- blank -->
<div class="leaf recto">…</div>        <!-- visible Contents -->
```

The cover is separate: `#cover-src` is hidden in the document and copied into the cover at boot. Change the cover by editing that block, then give `.spine span` the same short title.

## The rest of the file

- **Styles** live in the single `<style>` block. The design is built around a `105 / 148` leaf ratio, container-relative type (`cqw`), EB Garamond (embedded as base64), and the room/paper/ink palette in `:root` (`--room`, `--room2`, `--paper`, `--ink`, `--rust`). Changing those colours is the quickest way to give a new edition its own weather. Changing the leaf ratio means checking the type scale and the page-turn geometry.
- **Behaviour** lives in the single `<script>` at the bottom. It is plain JavaScript: open the cover, arrow/space/PageUp/PageDown, click left or right side, swipe on touch, `Contents`, `Escape` to close, `#pN` deep links to a page, and automatically switches to a one-leaf view on narrow or portrait screens. There are no external libraries to update.
- **Print** is not generated by the script. The PDFs sit alongside the web edition as exports; regenerate or replace them on their own if you want paperback companions.
- **`scripts/check.py`** is a standard-library structural check; run it before publishing. It needs no install step.
- **`robots.txt`** is simply `Allow: /`.

## Before you publish

- Search `index.html` for the old title, author, volume, year, and every old poem.
- Run `python3 scripts/check.py`. It checks that the edition stays self-contained, leaves alternate recto/verso and start/end correctly, `#toc-data` matches the visible Contents page, and every contents folio exists on a poem page.
- Check the cover, spine, half-title, Contents page, colophon, and `<title>` all carry the new edition's wording.
- Check `#toc-data` has one entry per poem and every `data-folio` matches the visible contents and the page's `.folio`.
- Check the first leaf is `recto`, leaves alternate, and the last blank/colophon leaves still land on the correct side.
- Open on a phone-sized viewport: the one-leaf mode should not clip a long poem. Open on a desktop: the two-page spread should fit without scrolling.
- Test arrow keys, on-page clicks, the Contents drawer, and closing the cover.
- Delete or replace the old PDFs before pushing.

## Reuse

The reader shell, styles, and script are MIT-licensed — see [LICENSE](LICENSE). They are meant to be copied and changed for your own anthology; a link back is welcome. Replace the poems, cover text, and PDFs with your own work; please do not republish this edition's poems as your own.

The poems, cover, and PDFs in this repository remain © Bradley Royes, all rights reserved — see [POEMS-COPYRIGHT.md](POEMS-COPYRIGHT.md). EB Garamond is by Georg Duffner and the EB Garamond Project Authors, under the SIL Open Font License; the font is embedded in `index.html` and its license metadata is kept in the embedded font.
