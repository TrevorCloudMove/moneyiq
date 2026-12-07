# TP Money IQ

A single-page UK personal finance site organised by time horizon:

- **Short-term (cash):** best savings rates, after-tax interest and gilt calculator, cash-by-timeline guide
- **Medium-term (3+ years):** investment ideas with risk levels
- **Long-term (financial modelling):** retirement plan modeller (CSV import, PDF report) and a rental income tax calculator for landlords (2025/26 to 2027/28)

- `site/index.html`: the whole site (HTML, CSS and JavaScript in one file)
- `site/data.json`: all rates, dates and sources the page shows. Update this file to refresh the site; the page also has the same figures built in as a fallback.
- `site/staticwebapp.config.json`: Azure Static Web Apps settings (no caching on data.json, security headers)
- `.github/workflows/azure-static-web-apps.yml`: deploys `site/` on every push to `main`

## Deploy to Azure Static Web Apps

1. Create the Static Web App (Free plan) with the Azure CLI:

   ```bash
   az group create -n rg-cash-and-ideas -l uksouth
   az staticwebapp create -n swa-cash-and-ideas -g rg-cash-and-ideas -l westeurope --sku Free
   az staticwebapp secrets list -n swa-cash-and-ideas -g rg-cash-and-ideas --query "properties.apiKey" -o tsv
   ```

   Static Web Apps isn't offered in UK regions; West Europe is the nearest. The resource group can still be in UK South.

2. In GitHub: **Settings → Secrets and variables → Actions → New repository secret**, name `AZURE_STATIC_WEB_APPS_API_TOKEN`, value = the key from step 1.
3. Push to `main` (or run the workflow from the Actions tab). The site URL is shown in the Azure portal under the Static Web App's Overview.

Optional: add a custom domain with `az staticwebapp hostname set -n swa-cash-and-ideas -g rg-cash-and-ideas --hostname money.example.co.uk` after creating the DNS CNAME.

## Updating rates

Edit `site/data.json` (keep the same keys), commit and push. The workflow checks the JSON is valid before deploying. The page shows a warning banner when `updated` is more than 14 days old.

Not financial advice.

## Privacy

The site contains no personal data. Example figures in the planner, calculators and CSV template are made up. Anything a visitor enters is stored only in their own browser (localStorage) and is never sent to a server.

## Accounts for downloads (optional)

Everyone can use the site. Downloads (PDF report, CSV template, CSV export) can be limited to registered users. Only the email address is stored, in your Microsoft Entra External ID tenant; no figures are ever sent to a server.

The gate is controlled by `site/auth.json`. While `"enabled": false`, everyone can download. In the Claude preview the gate is always off.

### Turn it on

1. **Create an External ID tenant**: Microsoft Entra admin centre → Entra ID → Overview → Manage tenants → Create → **External**. Note the tenant subdomain (for example `moneyiq`) and tenant ID.
2. **Create a sign-up and sign-in user flow** (External Identities → User flows): identity provider **Email with password** or **Email one-time passcode**; collect **Email Address**. Optionally add company branding.
3. **Register an app** in the external tenant (App registrations → New registration):
   - Redirect URI (Web): `https://moneyiq.wearecloudmove.com/.auth/login/externalid/callback`
   - Under Token configuration, add the optional claim **email** to the ID token.
   - Create a client secret.
   - Add the app to the user flow (User flows → your flow → Applications → Add application).
4. **Upgrade the Static Web App to Standard** (custom sign-in providers need it):
   ```bash
   az staticwebapp update -n swa-cash-and-ideas -g rg-cash-and-ideas --sku Standard
   ```
5. **Add the app settings**:
   ```bash
   az staticwebapp appsettings set -n swa-cash-and-ideas -g rg-cash-and-ideas \
     --setting-names EXTERNALID_CLIENT_ID=<application-client-id> EXTERNALID_CLIENT_SECRET=<client-secret>
   ```
6. **Switch on sign-in in the config**: copy `staticwebapp.config.with-signin.json` over `site/staticwebapp.config.json`, replacing `YOUR-SUBDOMAIN` and `YOUR-TENANT-ID` in `wellKnownOpenIdConfiguration`.
7. **Turn the gate on**: set `"enabled": true` in `site/auth.json`.
8. Commit and push. Test in a private window: downloads should ask you to register; after signing in your email shows in the menu and downloads work.

Before going live, update the privacy notice and check whether you need to pay the ICO data protection fee (storing email addresses is processing personal data).

## Site layout (v2.2.0)

- **Home**: what the site does, the three time horizons, Tax calculators, "Match cash to your dates" and the site index.
- **Save**: Best rates, Interest after tax, Key dates.
- **Invest**: Ideas, Scenario builder (with "Add to My plan"), Fund returns.
- **Plan**: 1 Interview, 2 Your plan, 3 Report.
- **Tax**: Income tax, Pension relief, Landlord tax.

Every page ends with Next step links. "About you" (age, retirement age, salary, pension %, tax band) is entered once and shared across the tools, stored only in the browser under `ci-me`.

## Privacy and security (v2.4.0)

The site stores no personal information. Everything a visitor types is kept in their own browser (`localStorage`, keys starting `ci-`), and the home page has a button to delete it all. There are no analytics, no tracking cookies and no third-party scripts: the fonts and jsPDF are served from `site/vendor/`.

Protection that is built in:

- **Content-Security-Policy** with a SHA-256 hash for every inline script, so the browser runs only the site's own code. `tools/csp.py` writes the hashes into `site/staticwebapp.config.json`; the deploy workflow runs it on every push, so they can't go stale. Run `python3 tools/csp.py --check` locally to confirm.
- **Other headers**: HSTS, `X-Frame-Options: DENY` and `frame-ancestors 'none'` (no clickjacking), `nosniff`, `Referrer-Policy: no-referrer`, a `Permissions-Policy` that blocks camera, microphone, location and payment, and cross-origin isolation headers.
- **Nothing to attack on the server**: no database, no API, no forms that post data. Azure Static Web Apps includes Azure's platform DDoS protection.

Recommended account hygiene: phishing-resistant MFA on GitHub and Azure, a branch protection rule on `main`, and rotating the deployment token (`az staticwebapp secrets reset-api-key -n swa-cash-and-ideas -g rg-cash-and-ideas`, then update the `AZURE_STATIC_WEB_APPS_API_TOKEN` secret) if it's ever exposed.
