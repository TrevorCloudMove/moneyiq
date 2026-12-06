# MoneyIQ (Cash and Ideas)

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
