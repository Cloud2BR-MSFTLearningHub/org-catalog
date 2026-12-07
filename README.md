# Org Catalog (GitHub Pages)

Costa Rica

[![GitHub](https://img.shields.io/badge/--181717?logo=github&logoColor=ffffff)](https://github.com/) [Cloud2BR OSS - Learning Hub](https://github.com/Cloud2BR-MSFTLearningHub)

Last updated: 2026-04-28

----------

> A lightweight org repo catalog ([Cloud2BR Open Source Microsoft Cloud Sandbox - Learning Hub](https://github.com/Cloud2BR-MSFTLearningHub)) designed to be hosted with **GitHub Pages**:
>
> - Public catalog and its card translations are maintained in `docs/catalog.json`.
> - Site is static HTML/CSS/JS served from the `docs/` folder.
> - By default, the **Private** button opens the org's private repo list on GitHub (no OAuth required).
> - Optional: if you want private repos rendered *inside* this catalog UI, you need an OAuth callback handled by a tiny serverless endpoint (see below).

<div align="center">
  <img src="https://github.com/user-attachments/assets/287faf88-7d60-44f8-926f-73fae80214e6" alt="Centered Image" style="border: 2px solid #4CAF50; border-radius: 5px; padding: 5px; width: 1000px;"/>
</div>

## Quick start

1) In **Settings → Pages → Build and deployment**, select **GitHub Actions**.
2) Update `docs/catalog.json` locally when public repositories or translations change.
3) Commit and push the updated catalog to `main`. The **Deploy GitHub Pages (with translations)** workflow validates and deploys the committed `docs/` content. It can also be started manually from the Actions tab.

The workflow does not automatically discover new repositories or update existing entries. Refresh the catalog and translations locally before publishing changes.

## Catalog translations

The **Translate** dropdown supports Spanish, Portuguese, French, Chinese, Japanese, and Korean. Card titles, descriptions, and topics are stored in the `i18n` object of each catalog entry; UI labels are translated by the site. These card translations were generated locally by machine and should be reviewed by a fluent speaker, especially for technical terminology.

For each entry, keep a nonempty translated title and description (when the source description is present) and a translated topics array matching the source topics in length and order for all six languages. The Pages workflow checks these requirements before publishing. Refresh translations when source text or topics change.

GitHub Models was [retired on July 30, 2026](https://github.blog/changelog/2026-07-30-github-models-is-now-retired/). The legacy `scripts/fetch-catalog.mjs` translation integration depends on that retired service and is not used by the Pages workflow.

## Private section (GitHub OAuth)

> - This section is **optional**. You only need it if you want private repos displayed *inside the catalog*.
> - GitHub Pages is static hosting, so the OAuth callback (code → token exchange) must be handled by a tiny serverless endpoint. This repo includes a minimal Cloudflare Worker under `worker/` that:

- Redirects the user to GitHub to sign in
- Exchanges the OAuth code for an access token
- Verifies the user is a member of `Cloud2BR-MSFTLearningHub`
- Redirects back to the catalog

### Configure auth

1) Deploy the worker in `worker/` (see `worker/README.md`)
2) Set `docs/config.json` → `authBaseUrl` to your worker URL (example: `https://org-catalog-auth.<account>.workers.dev`)

> [!NOTE]
>
> - The OAuth token is stored in `sessionStorage` and never committed to the repo.
> - Anyone with the token can act with its permissions until it expires.

## Repo layout

- `docs/` →  GitHub Pages site (static)
- `scripts/fetch-catalog.mjs` →  legacy generator with a retired translation integration
- `.github/workflows/pages-prod.yml` →  validates and deploys the committed catalog

<!-- START BADGE -->
<div align="center">
  <img src="https://img.shields.io/badge/Total%20views-1284-limegreen" alt="Total views">
  <p>Refresh Date: 2026-08-14</p>
</div>
<!-- END BADGE -->
