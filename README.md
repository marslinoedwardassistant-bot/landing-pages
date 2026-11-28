# landing-pages

Live landing pages for local businesses in Cairo, built by Marslino's assistant. Each one is a small static site, published on GitHub Pages.

<a href="https://marslinoedwardassistant-bot.github.io/landing-pages/"><img src="assets/badge-live.svg" alt="Open the live explorer" width="268"></a>

## Categories

- **[Pharmacies](pharmacies/)** &mdash; branches, opening hours, delivery and contact.
- **[Restaurants](restaurants/)** &mdash; menus, prices and ordering.
- **[Hospitals](hospitals/)** &mdash; departments, reception and emergency.

## How the explorer works

- The root `index.html` reads the repository's folders, so a new category appears on the index without editing the page. Copy and accent colours for known folders live in the `CATALOG` object at the bottom of that file.
- Each category `index.html` holds one row per business, in its `pages` array.
- Each business folder holds its own `index.html`, a README, and &mdash; where the page shows a live Google rating &mdash; `data/ratings.json`, refreshed daily by a GitHub Action.

## Adding a page

1. Create `categories/<category>/<business-slug>/index.html` and its README.
2. Add a row to that category's `pages` array.
3. Push. Pages redeploys on its own.

## Design

The explorer uses its own stylesheet (`assets/css/explorer.css`): warm paper, ink rules, a serif display face and one accent colour per category.
