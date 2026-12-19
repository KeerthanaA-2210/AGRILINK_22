# AgriLink — Karnataka Farmer Market Linkage Platform

A Karnataka-focused Flask + SQLite prototype for farmer/FPO, buyer and administrator workflows.

## Features in this build

### Market intelligence and decision support
- Imports the bundled 410-record Karnataka mandi CSV into SQLite without duplicating rows on restart.
- Market Intelligence page supports commodity, district and market filters, pagination, observation dates and source/freshness messaging.
- Admins can manually request a refresh from the data.gov.in mandi resource when an API key is configured.
- Smart Market Recommendation compares the latest stored modal-price observation for each distinct market for a selected crop. Farmers enter separate transport and storage/handling costs for each market; AgriLink calculates saleable quantity after expected loss, ranks estimated net return, and highlights a winner only when at least two market observations are no more than 7 days old.
- Net return uses saleable quantity after the loss percentage; it does not deduct the same loss twice.

### Farmer and FPO tools
- Farmer/FPO dashboards, produce listings and offer tracking.
- Buyer demand board and a ranked buyer-match view using crop, quality, quantity and location signals. Buyer verification status is displayed as a separate trust signal.
- FPO/producer group creation, joining, member contributions and publication of an aggregated crop lot to the marketplace.
- Net-return calculator and smart market recommendation page, with min/modal/max comparison and a plain-language “Why this market?” explanation based on entered costs.

### Buyer tools
- Browse available produce, send offers and post buying requirements.
- Submit business details for admin verification. The admin can mark a buyer pending, verified or rejected.
- Accepted offers reserve the offered quantity; completed transactions reduce the remaining listing quantity.

### Admin and coordination
- Approve/disable accounts, review buyer verification requests, refresh market data and resolve reports.
- Transaction stages must be completed in sequence; the farmer confirms final completion.
- Price alerts: farmers can set crop/district target prices and see whether the latest stored market observations meet the threshold when they open the alerts page. These are in-app checks only; there are no SMS, push or background notifications.
- Sales history: lists completed offers, quantities, agreed rates and recorded offer value. This is not proof of payment.
- Transport estimator: calculates an estimate from user-entered distance, vehicle-kilometre rate, trips and handling. It does not fetch routes or carrier quotations.
- Produce lot details: variety, harvest date, expected delivery date, packaging and an optional public photo URL can be added to listings. The photo URL must be publicly accessible; image upload storage is not included.
- Existing help/report workflow can be used for delivery, quality, quantity or payment disputes. AgriLink records reports; it does not adjudicate or settle disputes.

### User experience
- Responsive desktop/mobile layout, an in-app English/Kannada localization layer covering page headings, explanatory text, form labels, buttons, table headings, status text, alerts, validation messages, common crop names and Karnataka district names, plus Kannada read-aloud and browser-based voice search. The Google Website Translator widget and its cookie integration have been removed. Personal names, market/APMC names, source names and free-text details supplied by users remain unchanged as proper names or user-entered content.


## Welcome screen and account access

- The public home URL (`/`) shows a short AgriLink welcome screen with links to sign in or register. Existing signed-in users who open `/` are sent directly to their dashboard. The direct `/login` and `/register` routes remain available.
- The login page no longer displays demo usernames or passwords. Existing seeded demo accounts have not been deleted or changed; they remain in the database for testing.
- Registration continues to accept Farmer/FPO and Buyer accounts only. The server checks the name, email format and minimum 8-character password. Newly registered accounts are stored as `pending`; an administrator must approve them before login. This approval rule is unchanged.
- The Paddy crop card now uses a photograph of rice plants in a paddy field rather than the previous generic image. The image is loaded from an external image host, so it requires an internet connection.

## Run locally (Windows)

1. Extract the ZIP into one folder.
2. Open PowerShell in that folder.
3. Install dependencies and start the app:

   ```powershell
   py -m pip install -r requirements.txt
   py app.py
   ```

4. Open `http://127.0.0.1:5000` in Chrome or Edge.

Keep `agrilink.db` and `karnataka_mandi_data.csv` beside `app.py`. The database is created/updated automatically. Existing database files receive additive schema migrations when the app starts.

## Configure data.gov.in API refresh (optional)

The bundled CSV works without an API key. To enable manual refresh:

1. Obtain and verify an API key from your data.gov.in account.
2. In the local PowerShell session, set the key before starting the app:

   ```powershell
   $env:DATA_GOV_API_KEY="YOUR_OWN_API_KEY"
   py app.py
   ```

3. For Render, add `DATA_GOV_API_KEY` under the service's Environment settings. Do not put the key in `app.py`, README, GitHub, or a public screenshot.
4. Sign in as admin and use **Market data refresh**.

The integration calls the Karnataka-filtered data.gov.in resource configured by `DATA_GOV_RESOURCE_ID` (default resource ID: `9ef84268-d588-465a-a308-a864a43d0070`). If the portal changes its response fields, API access is not approved, or the request fails, the app keeps the existing CSV/database records and reports the failure. An API refresh is a manual action in this build; it is not a scheduled background job.

## Important data and calculation limitations

- The supplied CSV is a snapshot with records dated 14/12/2026. It does not contain a time series, so historical trend charts, seasonal forecasts and reliable sell-now/wait predictions are not included.
- The API provides the latest published records available from the resource, not second-by-second live trading prices. Always display and check the observation date.
- Market price units and grade conventions must be confirmed against the official dataset metadata before making a real sale decision. The prototype currently labels marketplace and price entries in ₹/quintal.
- Transport and storage/handling values in the recommendation tool are separate user-entered estimates for each market. The ranking is only as reliable as those estimates and the source observations. The separate transport estimator also relies entirely on user-entered distance and carrier rates. Replace estimates with market-specific quotations before relying on a recommendation.
- Price alerts check the latest stored observation per market when the farmer opens the page. They do not run in the background and do not send notifications. If the dataset is old, the alert result is old too.
- Buyer matches are rule-based suggestions, not AI predictions or confirmed orders. Verification means an administrator reviewed the submitted business details; it is not government certification.
- FPO aggregation records contributions and creates a marketplace lot. It does not verify legal FPO registration, ownership, quality or physical stock.
- Transactions are coordination records. AgriLink does not process payments, arrange vehicles, certify produce quality or guarantee delivery.
- The in-app Kannada translation covers the application interface across Farmer, Buyer and Admin pages, including long help text, forms, tables, validation messages, status labels, common crop names and Karnataka district names. Proper names (such as AgriLink, people, APMC/market names and data-source names) and free-text values entered by users are intentionally preserved. Numeric values, dates, prices and standard symbols/units are preserved. Review the Kannada wording with a fluent Kannada speaker before a public production launch. Speech support depends on the browser/device and microphone permissions.

## Deploy on Render

The ZIP includes `Procfile` and `render.yaml`. Push the extracted project to GitHub and create a Render Blueprint from that repository. The Blueprint configures Gunicorn and a persistent disk for SQLite. For a manual deployment:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Set a strong `SECRET_KEY` and `DATABASE_PATH=/var/data/agrilink.db` when the persistent disk is mounted at `/var/data`.
- Optionally set `DATA_GOV_API_KEY` to enable the manual data refresh.

A free web service with an ephemeral filesystem can lose SQLite data on restart/redeploy. Use persistent storage when registrations, listings and offers must be retained.

## Project scope

AgriLink is an academic market-linkage prototype for Karnataka. It supports price discovery, farmer/buyer discovery, collective lot creation and transaction coordination. It does not guarantee price, earnings, buyers, transport or payment. Verify market rates, quality, quantities, units, fees, logistics and buyer terms before trading.

## Navigation and recommendation usability update
- The sidebar toggle remains fixed and visible while navigating or collapsing the sidebar.
- Sidebar icons are protected from automatic translation to reduce duplicated emoji rendering in Kannada translation mode. The language selector applies phrase-based in-app translations without loading the Google Website Translator overlay.
- Smart Market Recommendation now asks for transport and handling rates once, instead of separate cost entry for every market.
- It uses approximate district-centre distances for inter-district comparisons and asks the farmer for an approximate local-market distance within the same district.
- No transport or handling rates are silently assumed. The farmer must enter actual estimates or quotes.
- Approximate distance is not a live road route. Confirm actual distance, carrier quote, current mandi price and other charges before acting.


## Centralized English/Kannada translations

- All UI translation entries are maintained in `translations.py` under `TRANSLATIONS["kn"]`.
- The shared page template receives this dictionary from Flask; the browser language switch uses the same central source.
- For new interface text, add an exact English-phrase key and its Kannada value to `TRANSLATIONS["kn"]`.
- New Jinja templates can use `{{ t('English phrase') }}` for server-rendered labels.
- Unknown phrases remain in English by design; user-entered names/descriptions and numeric values are not machine-translated.
- The selected language is retained in the Flask session as well as the browser preference.
