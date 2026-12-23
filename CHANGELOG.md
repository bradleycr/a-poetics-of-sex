# Changelog

## Why some parts still say "a poetics of sex"

Two names are doing two different jobs:

- **Rogues Gallery** is the web-edition project name — the label the portfolio uses and the name this repository is presented under.
- **A Poetics of Sex** is the title of volume one.

The volume's own surfaces keep the volume's title: the cover, spine, half-title, colophon, the page `<title>`, the PDF filenames, and the repository slug `a-poetics-of-sex` all still say *a poetics of sex*. That is intentional, not a missed rename. The slug also keeps existing links to the edition stable.

If the volume itself is ever retitled, update those book surfaces together. If only the project or series name changes, leave the volume title and the `a-poetics-of-sex` URL alone.

## 2026-12-23

### Fixed

- A turning page is no longer clipped by the resting-leaf crop or the spread. The sheet stays whole while it turns, including the corners that lift past the book. Later editions copied from this file inherit the same turn.

### Added

- Description, author, Open Graph, and Twitter card meta tags in the edition `<head>`, so shared links show the project name, volume title, and author.
- `scripts/check.py`, a standard-library structural check for leaf alternation, Contents agreement, folios, and self-containment. The README now points to the check and to GitHub's **Use this template** button.

## 2026-12-22

### Added

- `README.md` — how to read the edition, clone it, replace the poems and cover, and publish another anthology (`9ee526b`).
- `CHANGELOG.md` — this file, plus the naming note above.

## 2026-12-05

### Added

- Initial web edition of *A Poetics of Sex, volume one*: a self-contained `index.html` pocket-book reader (cover, turnable leaves, contents, keyboard/swipe navigation, responsive single-leaf mode), two PDF exports, and `robots.txt` (`b065f4f`).
- "Safari" added to the edition: 36 pages, with longer short poems spaced (`7b11548`).

### Changed

- Reader rewrite: type now follows the printed page, the closed book sits centred, the fold is softer, and the toolbar is sans-serif. The page `<title>` stayed; the description and social-preview meta tags were removed in this pass (`6c10a6c`).
- Safari spread balanced across pages 18–19 (`015327c`).
- Safari split balanced 20/16 (`622d43b`).
- Lowercase pass on Safari, Self-Broken Heart, When they told me, and beach: unearned capitals removed, with five corrections (`ced67c4`).
- Both PDF exports rebuilt alongside the Safari page and typography changes (`7b11548`, `015327c`, `ced67c4`).
