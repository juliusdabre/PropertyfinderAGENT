# WA Property Finder (Streamlit + Playwright)

Find properties on realestate.com.au in **Western Australia** within your price range (default $500k–$700k).

## Setup
```
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

## Run Streamlit app
```
streamlit run app.py
```

## Run CLI scraper
```
python agent.py --min 500000 --max 700000 --pages 5 --out wa_500_700.json
```

**Notes:** Respect the site's ToS and rate limits.