# 📚 BookResearch Pro

A free, BookBeam-style research toolkit for self-publishing authors. Built with Streamlit.

## Features

1. **🔑 Keyword Research** — Find the 7 best keywords for your book by mining Amazon's autocomplete (A-Z expansion)
2. **🎯 Niche Finder** — Discover profitable sub-niches in your topic
3. **📈 Seasonal Trends** — Predict 12-month interest curves for your topic
4. **🏆 Historical Bestsellers** — Browse Amazon's best-selling categories + Wayback Machine archives
5. **⚖️ Trademark Checker** — Direct links to US (USPTO TESS), EU (TMview/EUIPO), WIPO, UK IPO, Canada CIPO
6. **📂 Category Explorer** — Get 3 recommended Amazon categories based on your book's topic
7. **✍️ Description Builder** — Generate SEO-ready, KDP-formatted HTML descriptions

## Deploy to Streamlit Cloud (free, 5 minutes)

1. **Create a GitHub repo** and upload these 3 files:
   - `app.py`
   - `requirements.txt`
   - `README.md`

2. **Go to** [share.streamlit.io](https://share.streamlit.io)
3. **Sign in with GitHub** and click "New app"
4. **Select your repo**, set main file to `app.py`, click Deploy
5. Your app will be live at `https://YOUR-APP-NAME.streamlit.app` in ~2 minutes

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Opens at `http://localhost:8501`

## How it works (transparency)

- **Keyword/Niche tools**: Query Amazon's public autocomplete endpoint (the same one that powers their search box). No API key needed.
- **Trademark tools**: Build search URLs that point to official government databases. You click through and verify on the official sites.
- **Seasonality**: Pattern-matched against ~25 common seasonal categories (gardening, holidays, fitness etc.). Cross-check with Google Trends link provided in-app.
- **Categories**: Curated map of book topic → Amazon's category tree.
- **Descriptions**: Template-driven, but customized to your inputs. Output is valid KDP HTML.

## What it can't do (yet)

- Real-time Amazon BSR (Best Seller Rank) tracking — needs paid scraping infra
- Exact monthly sales/revenue estimates — pair with Publisher Rocket or KDP Reports
- Live trademark "available/not available" verdicts — final call is always on the official registries

## Customization ideas for plant/garden niches

Since your focus is plant-related products, the tool already has dedicated logic for:
- Gardening, houseplants, succulents, vegetables, herbs categories
- Spring/summer seasonal patterns for outdoor topics
- Indoor plant patterns (autumn/winter peak when people garden indoors)

To add more niche-specific knowledge, edit the `BOOK_CATEGORIES` and `SEASONAL_PATTERNS` dicts in `app.py`.

## License

MIT — use it, modify it, ship it.
