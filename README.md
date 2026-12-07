# Org Catalog (GitHub Pages)

Costa Rica

[![GitHub](https://img.shields.io/badge/--181717?logo=github&logoColor=ffffff)](https://github.com/) [Cloud2BR OSS - Learning Hub](https://github.com/Cloud2BR-MSFTLearningHub)

Last updated: 2026-04-28

----------

> A lightweight org repo catalog ([Cloud2BR Open Source Microsoft Cloud Sandbox - Learning Hub](https://github.com/Cloud2BR-MSFTLearningHub)) designed to be hosted with **GitHub Pages**:
>
> - The Pages workflow refreshes the public catalog and embeds card translations at build time.
> - Site is static HTML/CSS/JS served from the `docs/` folder.
> - By default, the **Private** button opens the org's private repo list on GitHub (no OAuth required).
> - Optional: if you want private repos rendered *inside* this catalog UI, you need an OAuth callback handled by a tiny serverless endpoint (see below).

<div align="center">
  <img src="https://github.com/user-attachments/assets/287faf88-7d60-44f8-926f-73fae80214e6" alt="Centered Image" style="border: 2px solid #4CAF50; border-radius: 5px; padding: 5px; width: 1000px;"/>
</div>

## Quick start

1) In **Settings → Pages → Build and deployment**, select **GitHub Actions**.
2) Run **Deploy GitHub Pages (with translations)** from the Actions tab, or push to `main`. The workflow also runs daily.
3) The workflow fetches public repository metadata, translates new or changed text, validates the catalog, and publishes the generated site. The generated catalog is deployed as an artifact; it is not automatically committed to `main`.

## Catalog translations

The **Translate** dropdown supports Spanish, Portuguese, French, Chinese, Japanese, and Korean. Card titles, descriptions, and topics are stored in the `i18n` object of each catalog entry; UI labels are translated by the site. The workflow reuses translations for unchanged source text and translates new or changed text using offline models on the GitHub-hosted runner. Model files are downloaded and checked against pinned hashes; no translation API key is required.

Translations are machine-generated and should be reviewed by a fluent speaker, especially for technical terminology. To correct a translation, edit the corresponding source text and `i18n` values in `docs/catalog.json` and commit the change. Committed translations take precedence when their source text matches the current metadata. Translations for other current entries are reused from the published catalog.

The workflow tests the translation logic and validates repository names, required fields, translation coverage, encoding, and topic alignment before deployment. These checks do **not** verify the factual accuracy of repository documentation or guarantee translation quality. A failed refresh or validation fails the workflow and leaves the previously published site in place.

GitHub Models was [retired on July 30, 2026](https://github.blog/changelog/2026-07-30-github-models-is-now-retired/). The workflow uses `CATALOG_SOURCE_ONLY=true` to bypass the generator's legacy Models integration. Scheduled GitHub Actions and model downloads use runner time and storage; check applicable GitHub usage limits.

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
- `scripts/fetch-catalog.mjs` →  public repository metadata generator
- `scripts/catalog_translation.py` →  offline translations and content validation
- `.github/workflows/pages-prod.yml` →  refreshes, validates, and deploys the catalog

<!-- START BADGE -->
<div align="center">
  <img src="https://img.shields.io/badge/Total%20views-1284-limegreen" alt="Total views">
  <p>Refresh Date: 2026-08-14</p>
</div>
<!-- END BADGE -->
