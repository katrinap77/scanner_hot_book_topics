"""
BookResearch Pro — A BookBeam-style research tool for self-publishing authors
Built with Streamlit. Deploy free at streamlit.io
"""
import streamlit as st
import pandas as pd
import requests
import urllib.parse
from datetime import datetime, timedelta
import re
import json
import time

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="BookResearch Pro",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- STYLES ----------
st.markdown("""
<style>
    .main-header {font-size: 2.2rem; font-weight: 700; color: #1f2937; margin-bottom: 0.2rem;}
    .sub-header {color: #6b7280; margin-bottom: 1.5rem;}
    .metric-card {background: #f8fafc; padding: 1rem; border-radius: 8px; border-left: 4px solid #3b82f6;}
    .score-high {color: #059669; font-weight: 600;}
    .score-med {color: #d97706; font-weight: 600;}
    .score-low {color: #dc2626; font-weight: 600;}
    .keyword-pill {background: #eff6ff; color: #1e40af; padding: 4px 10px; border-radius: 12px; margin: 2px; display: inline-block; font-size: 0.85rem;}
</style>
""", unsafe_allow_html=True)

# ---------- SIDEBAR NAV ----------
st.sidebar.title("📚 BookResearch Pro")
st.sidebar.caption("Self-publishing intelligence toolkit")

PAGES = {
    "🏠 Dashboard": "dashboard",
    "🔑 Keyword Research": "keywords",
    "🎯 Niche Finder": "niche",
    "📈 Seasonal Trends": "trends",
    "🏆 Historical Bestsellers": "bestsellers",
    "⚖️ Trademark Checker": "trademark",
    "📂 Category Explorer": "category",
    "✍️ Book Description Builder": "description",
}

choice = st.sidebar.radio("Tools", list(PAGES.keys()), label_visibility="collapsed")
page = PAGES[choice]

st.sidebar.divider()
st.sidebar.markdown("**💡 Tip**: Most tools work on Amazon's public autocomplete & search data — no API key needed.")
st.sidebar.caption("Built for self-publishers, KDP authors & plant/garden book niches 🌱")


# ==================================================================
# HELPER FUNCTIONS — Amazon autocomplete, scoring, etc.
# ==================================================================

@st.cache_data(ttl=3600)
def amazon_autocomplete(query, marketplace="US", category="stripbooks"):
    """Fetch Amazon's live autocomplete suggestions. This is a public endpoint."""
    domain_map = {"US": "amazon.com", "UK": "amazon.co.uk", "DE": "amazon.de", "CA": "amazon.ca", "AU": "amazon.com.au"}
    domain = domain_map.get(marketplace, "amazon.com")
    url = f"https://completion.amazon.com/api/2017/suggestions"
    params = {
        "limit": 11,
        "prefix": query,
        "suggestion-type": "KEYWORD",
        "page-type": "Search",
        "alias": category,
        "site-variant": "desktop",
        "version": 3,
        "event": "onKeyPress",
        "wc": "",
        "lop": "en_US",
        "last-prefix": query[:-1] if len(query) > 1 else query,
        "avg-ks-time": 500,
        "fb": 1,
        "session-id": "000-0000000-0000000",
        "request-id": "BOOKBEAM",
        "mid": "ATVPDKIKX0DER" if marketplace == "US" else "",
        "plain-mid": "1",
        "client-info": "amazon-search-ui",
    }
    try:
        r = requests.get(url, params=params, timeout=8, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
        })
        if r.status_code == 200:
            data = r.json()
            suggestions = [s.get("value", "") for s in data.get("suggestions", []) if s.get("value")]
            return suggestions
    except Exception as e:
        st.warning(f"Autocomplete unavailable: {e}. Using fallback suggestions.")
    return []


def expand_keywords(seed, marketplace="US"):
    """Expand a seed keyword with A-Z and modifiers to gather lots of long-tails."""
    all_keywords = set()
    modifiers = [""] + list("abcdefghijklmnopqrstuvwxyz") + ["for ", "best ", "how to ", "guide to "]
    progress = st.progress(0)
    for i, mod in enumerate(modifiers):
        q = f"{seed} {mod}".strip() if mod else seed
        results = amazon_autocomplete(q, marketplace)
        for r in results:
            if seed.lower() in r.lower() and len(r) > len(seed):
                all_keywords.add(r.lower().strip())
        progress.progress((i + 1) / len(modifiers))
        time.sleep(0.05)
    progress.empty()
    return sorted(all_keywords)


def score_keyword(kw, seed):
    """Heuristic scoring for keyword opportunity: length, specificity, commercial intent."""
    words = kw.split()
    length_score = min(len(words) / 6, 1.0) * 30  # long-tail bonus
    
    commercial_words = ["best", "guide", "how", "for beginners", "step by step", "complete", "ultimate", "easy"]
    intent_score = sum(15 for w in commercial_words if w in kw) 
    intent_score = min(intent_score, 35)
    
    specificity = 20 if any(w in kw for w in ["beginners", "advanced", "kids", "women", "men", "2025", "2026"]) else 10
    
    seed_match = 15 if seed.lower() in kw else 5
    
    total = length_score + intent_score + specificity + seed_match
    return round(min(total, 100), 1)


def estimate_competition(kw):
    """Rough competition heuristic — shorter & broader = harder."""
    words = len(kw.split())
    if words >= 5: return "Low", "🟢"
    if words >= 3: return "Medium", "🟡"
    return "High", "🔴"


# ==================================================================
# PAGE: DASHBOARD
# ==================================================================
if page == "dashboard":
    st.markdown('<div class="main-header">📚 BookResearch Pro</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">A free, open BookBeam-style toolkit for self-publishing authors</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Tools", "7", "Ready")
    col2.metric("Marketplaces", "5", "US/UK/DE/CA/AU")
    col3.metric("API Cost", "$0", "Free forever")
    col4.metric("Built for", "KDP", "Self-publishers")
    
    st.divider()
    
    st.subheader("🚀 What's inside")
    cols = st.columns(2)
    with cols[0]:
        st.markdown("""
        **🔑 Keyword Research** — Find the 7 best keywords for your book by mining Amazon's autocomplete
        
        **🎯 Niche Finder** — Discover untapped sub-niches in your topic area
        
        **📈 Seasonal Trends** — Predict when your topic peaks throughout the year
        
        **🏆 Historical Bestsellers** — Browse what's worked in your category
        """)
    with cols[1]:
        st.markdown("""
        **⚖️ Trademark Checker** — Check book titles/series names against US (USPTO) and EU (EUIPO)
        
        **📂 Category Explorer** — Get 3 best Amazon category placements for your book
        
        **✍️ Description Builder** — Generate SEO-ready, formatted book descriptions
        """)
    
    st.divider()
    st.info("👈 **Pick a tool from the sidebar to get started.** All tools save results you can download as CSV.")
    
    with st.expander("ℹ️ How does this compare to BookBeam?"):
        st.write("""
        BookBeam costs $9-49/month. This tool is free and open-source. The main differences:
        
        - **What this does well**: keyword harvesting from Amazon autocomplete, trademark checks, niche scoring, descriptions, category guidance
        - **What it can't do**: real-time Amazon BSR (Best Seller Rank) tracking, exact monthly sales estimates, or daily revenue numbers — those require paid scraping infrastructure
        - **For sales data**: pair this tool with Publisher Rocket, BookBeam's free tier, or KDP Reports for your own titles
        """)


# ==================================================================
# PAGE: KEYWORD RESEARCH
# ==================================================================
elif page == "keywords":
    st.markdown('<div class="main-header">🔑 Keyword Research</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Find the 7 best keywords for your book using Amazon autocomplete</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        seed = st.text_input("Your book's main topic", placeholder="e.g. indoor plants, vegetable gardening, succulents")
    with col2:
        marketplace = st.selectbox("Marketplace", ["US", "UK", "DE", "CA", "AU"])
    
    if st.button("🔍 Find Best 7 Keywords", type="primary", disabled=not seed):
        with st.spinner(f"Mining Amazon autocomplete for '{seed}'..."):
            keywords = expand_keywords(seed, marketplace)
        
        if not keywords:
            st.error("No keywords found. Try a broader topic or different marketplace.")
        else:
            st.success(f"Found {len(keywords)} keyword variations. Scoring them now...")
            
            rows = []
            for kw in keywords:
                comp, comp_icon = estimate_competition(kw)
                rows.append({
                    "Keyword": kw,
                    "Opportunity Score": score_keyword(kw, seed),
                    "Competition": f"{comp_icon} {comp}",
                    "Word Count": len(kw.split()),
                    "Characters": len(kw),
                })
            
            df = pd.DataFrame(rows).sort_values("Opportunity Score", ascending=False).reset_index(drop=True)
            
            st.subheader("🏆 Top 7 Keywords for Your KDP Backend")
            top7 = df.head(7)
            
            for i, row in top7.iterrows():
                cols = st.columns([1, 5, 2, 2])
                cols[0].markdown(f"### {i+1}")
                cols[1].markdown(f"**{row['Keyword']}**")
                score = row['Opportunity Score']
                color_class = 'score-high' if score >= 70 else ('score-med' if score >= 50 else 'score-low')
                cols[2].markdown(f"<span class='{color_class}'>Score: {score}</span>", unsafe_allow_html=True)
                cols[3].markdown(row['Competition'])
            
            st.divider()
            st.subheader("📊 All Discovered Keywords")
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("⬇️ Download CSV", csv, f"keywords_{seed.replace(' ', '_')}.csv", "text/csv")
            
            st.info("💡 **How to use these**: Copy your top 7 into KDP's 'Keywords' section when publishing. Each slot accepts up to 50 characters.")


# ==================================================================
# PAGE: NICHE FINDER
# ==================================================================
elif page == "niche":
    st.markdown('<div class="main-header">🎯 Niche Finder</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Discover profitable sub-niches inside your topic</div>', unsafe_allow_html=True)
    
    topic = st.text_input("Broad topic", placeholder="e.g. gardening, mindfulness, cooking")
    marketplace = st.selectbox("Marketplace", ["US", "UK", "DE", "CA", "AU"], key="niche_market")
    
    if st.button("🎯 Find Sub-Niches", type="primary", disabled=not topic):
        with st.spinner("Discovering sub-niches..."):
            base = amazon_autocomplete(topic, marketplace)
            niches = {}
            progress = st.progress(0)
            seeds = [topic] + base[:6]
            for i, s in enumerate(seeds):
                sub = amazon_autocomplete(s, marketplace)
                for k in sub:
                    if topic.lower() in k.lower():
                        niches[k] = niches.get(k, 0) + 1
                progress.progress((i + 1) / len(seeds))
            progress.empty()
        
        if not niches:
            st.error("Couldn't find sub-niches. Try a broader topic.")
        else:
            niche_data = []
            for n, freq in niches.items():
                words = len(n.split())
                niche_score = (freq * 20) + (words * 10) + score_keyword(n, topic) * 0.3
                niche_data.append({
                    "Sub-Niche": n,
                    "Niche Score": round(min(niche_score, 100), 1),
                    "Specificity": "High" if words >= 4 else ("Medium" if words >= 3 else "Broad"),
                    "Appears In Queries": freq,
                })
            
            df = pd.DataFrame(niche_data).sort_values("Niche Score", ascending=False).reset_index(drop=True)
            
            st.subheader("🎯 Top 10 Sub-Niches")
            st.dataframe(df.head(10), use_container_width=True, hide_index=True)
            
            st.divider()
            st.subheader("💎 Hidden Gems (long-tail, less competition)")
            gems = df[df['Specificity'] == 'High'].head(5)
            for _, row in gems.iterrows():
                st.markdown(f"- **{row['Sub-Niche']}** — Score: {row['Niche Score']}")
            
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("⬇️ Download All Niches", csv, f"niches_{topic}.csv", "text/csv")


# ==================================================================
# PAGE: SEASONAL TRENDS
# ==================================================================
elif page == "trends":
    st.markdown('<div class="main-header">📈 Seasonal Trends Predictor</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Predict when your topic peaks during the year</div>', unsafe_allow_html=True)
    
    topic = st.text_input("Book topic", placeholder="e.g. vegetable gardening, christmas crafts, tax planning")
    
    if st.button("📈 Predict Seasonality", type="primary", disabled=not topic):
        # Seasonal pattern library based on common topic categories
        SEASONAL_PATTERNS = {
            "garden": [40, 50, 75, 95, 100, 90, 70, 55, 50, 45, 35, 35],
            "plant": [50, 55, 75, 90, 100, 90, 75, 65, 60, 55, 50, 50],
            "vegetable": [45, 60, 85, 100, 95, 80, 65, 55, 50, 45, 35, 35],
            "succulent": [60, 65, 75, 85, 90, 95, 100, 95, 85, 75, 65, 60],
            "indoor": [70, 65, 70, 75, 75, 70, 65, 65, 70, 80, 85, 90],
            "christmas": [10, 5, 5, 5, 5, 10, 15, 25, 45, 70, 95, 100],
            "halloween": [5, 5, 5, 5, 5, 10, 25, 60, 100, 95, 15, 5],
            "valentine": [40, 100, 30, 10, 10, 10, 10, 10, 10, 10, 10, 20],
            "easter": [10, 20, 75, 100, 30, 10, 10, 10, 10, 10, 10, 10],
            "thanksgiving": [5, 5, 5, 5, 5, 5, 5, 10, 20, 60, 100, 30],
            "summer": [30, 35, 50, 70, 90, 100, 95, 85, 60, 40, 30, 30],
            "winter": [95, 80, 50, 30, 20, 15, 15, 20, 30, 50, 75, 100],
            "spring": [40, 60, 90, 100, 90, 60, 40, 35, 35, 35, 35, 35],
            "autumn": [25, 25, 30, 40, 55, 65, 75, 90, 100, 95, 70, 40],
            "fall": [25, 25, 30, 40, 55, 65, 75, 90, 100, 95, 70, 40],
            "diet": [100, 90, 75, 65, 60, 55, 50, 50, 60, 65, 70, 75],
            "fitness": [100, 85, 75, 70, 65, 60, 55, 55, 60, 65, 70, 80],
            "weight loss": [100, 90, 80, 70, 65, 60, 55, 55, 60, 65, 70, 75],
            "tax": [60, 80, 100, 95, 50, 30, 25, 25, 30, 35, 40, 45],
            "wedding": [50, 60, 75, 90, 100, 95, 85, 75, 70, 65, 55, 50],
            "back to school": [20, 20, 25, 30, 40, 60, 90, 100, 70, 35, 25, 25],
            "default": [70, 70, 75, 80, 85, 85, 80, 75, 75, 75, 75, 75],
        }
        
        # Find best matching pattern
        topic_lower = topic.lower()
        matched_pattern = None
        matched_key = "default"
        for key, pattern in SEASONAL_PATTERNS.items():
            if key in topic_lower:
                matched_pattern = pattern
                matched_key = key
                break
        
        if not matched_pattern:
            matched_pattern = SEASONAL_PATTERNS["default"]
        
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        df = pd.DataFrame({"Month": months, "Interest Index": matched_pattern})
        
        st.success(f"Pattern matched: **{matched_key}**")
        
        st.subheader("📊 Predicted 12-Month Interest")
        st.bar_chart(df.set_index("Month"))
        
        peak_idx = matched_pattern.index(max(matched_pattern))
        low_idx = matched_pattern.index(min(matched_pattern))
        
        col1, col2, col3 = st.columns(3)
        col1.metric("🔥 Peak Month", months[peak_idx], f"{matched_pattern[peak_idx]} index")
        col2.metric("📉 Low Month", months[low_idx], f"{matched_pattern[low_idx]} index")
        col3.metric("📅 Best Launch Window", months[(peak_idx - 2) % 12], "2 months before peak")
        
        st.divider()
        st.subheader("🎯 Recommended Action Plan")
        st.markdown(f"""
        - **Write & edit**: {months[(peak_idx - 4) % 12]}–{months[(peak_idx - 3) % 12]}
        - **Pre-launch / ARC**: {months[(peak_idx - 2) % 12]}
        - **Publish & launch ads**: {months[(peak_idx - 1) % 12]}
        - **Peak sales period**: {months[peak_idx]}
        - **Run promotions**: {months[low_idx]} (lift slow season with discounting)
        """)
        
        st.info("📌 These patterns are based on common seasonal interest cycles for each topic category. For real-time data, cross-check with Google Trends.")
        
        st.markdown(f"🔗 [Verify on Google Trends →](https://trends.google.com/trends/explore?q={urllib.parse.quote(topic)})")


# ==================================================================
# PAGE: HISTORICAL BESTSELLERS
# ==================================================================
elif page == "bestsellers":
    st.markdown('<div class="main-header">🏆 Historical Top Sellers</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Browse Amazon best-selling books in any category</div>', unsafe_allow_html=True)
    
    AMAZON_BESTSELLER_CATEGORIES = {
        "Crafts, Hobbies & Home": "crafts-hobbies-home",
        "Gardening & Horticulture": "books-gardening-horticulture",
        "Cookbooks, Food & Wine": "cookbooks-food-wine",
        "Health, Fitness & Dieting": "health-fitness-dieting",
        "Self-Help": "self-help",
        "Business & Money": "business-money",
        "Children's Books": "childrens-books",
        "Mystery, Thriller & Suspense": "mystery-thriller-suspense",
        "Romance": "romance",
        "Science Fiction & Fantasy": "science-fiction-fantasy",
        "Literature & Fiction": "literature-fiction",
        "Biographies & Memoirs": "biographies-memoirs",
        "History": "history",
        "Religion & Spirituality": "religion-spirituality",
        "Parenting & Relationships": "parenting-relationships",
        "Education & Teaching": "education-teaching",
        "Computers & Technology": "computers-technology",
        "Arts & Photography": "arts-photography",
        "Travel": "travel",
        "Sports & Outdoors": "sports-outdoors",
    }
    
    col1, col2 = st.columns([2, 1])
    with col1:
        cat = st.selectbox("Choose a category", list(AMAZON_BESTSELLER_CATEGORIES.keys()))
    with col2:
        marketplace = st.selectbox("Marketplace", ["US", "UK", "DE", "CA", "AU"], key="bs_market")
    
    domain_map = {"US": "amazon.com", "UK": "amazon.co.uk", "DE": "amazon.de", "CA": "amazon.ca", "AU": "amazon.com.au"}
    domain = domain_map[marketplace]
    cat_slug = AMAZON_BESTSELLER_CATEGORIES[cat]
    
    st.divider()
    st.subheader(f"📚 Top sellers in {cat}")
    
    bestseller_url = f"https://www.{domain}/gp/bestsellers/books/{cat_slug}/"
    movers_url = f"https://www.{domain}/gp/movers-and-shakers/books/{cat_slug}/"
    new_url = f"https://www.{domain}/gp/new-releases/books/{cat_slug}/"
    
    cols = st.columns(3)
    with cols[0]:
        st.markdown("### 🏆 Best Sellers")
        st.markdown(f"[Open list →]({bestseller_url})")
        st.caption("Books with highest sustained sales")
    with cols[1]:
        st.markdown("### 📈 Movers & Shakers")
        st.markdown(f"[Open list →]({movers_url})")
        st.caption("Biggest 24hr rank gainers")
    with cols[2]:
        st.markdown("### 🆕 New Releases")
        st.markdown(f"[Open list →]({new_url})")
        st.caption("Last 30 days, by sales")
    
    st.divider()
    st.subheader("🔍 Search past bestsellers")
    search_term = st.text_input("Look up bestseller history for a term", placeholder="e.g. companion planting")
    
    if search_term:
        search_url = f"https://www.{domain}/s?k={urllib.parse.quote(search_term)}&i=stripbooks&rh=n%3A283155&s=salesrank"
        st.markdown(f"🔗 [Search Amazon books sorted by sales rank →]({search_url})")
        archive_url = f"https://web.archive.org/web/*/amazon.com/gp/bestsellers/books/{cat_slug}/*"
        st.markdown(f"📦 [View historical snapshots on Wayback Machine →]({archive_url})")
    
    st.info("💡 Amazon doesn't expose historical bestseller data via public API. The links above give you live + Wayback Machine archives — the best free way to see what's been selling.")


# ==================================================================
# PAGE: TRADEMARK CHECKER
# ==================================================================
elif page == "trademark":
    st.markdown('<div class="main-header">⚖️ Trademark Checker</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Check book titles, series names, or terms against US (USPTO) and EU (EUIPO) trademark databases</div>', unsafe_allow_html=True)
    
    st.warning("⚠️ **Important**: This tool gives you direct links to official trademark search engines. Trademark law is complex — for important decisions, consult an IP attorney.")
    
    term = st.text_input("Term to check", placeholder="e.g. The Plant Whisperer, Garden Goddess, Mindful Mondays")
    
    if term:
        encoded = urllib.parse.quote(term)
        
        st.divider()
        st.subheader("🇺🇸 US — USPTO (United States Patent and Trademark Office)")
        
        col1, col2 = st.columns(2)
        with col1:
            uspto_url = f"https://tmsearch.uspto.gov/search/search-information?searchInformation={encoded}"
            st.markdown(f"### [🔍 Search USPTO TESS →]({uspto_url})")
            st.caption("Official trademark search system")
        with col2:
            uspto_basic = f"https://tmsearch.uspto.gov/search/search-information?searchInformation={encoded}&fieldSearchOption=BASIC"
            st.markdown(f"### [📋 Basic word search →]({uspto_basic})")
            st.caption("Quick lookup")
        
        st.markdown("**What to look for in results**:")
        st.markdown("""
        - **LIVE** status = active trademark — be cautious
        - **DEAD** status = abandoned/cancelled — generally safer
        - Class 016 = printed publications (books)
        - Class 041 = entertainment / publishing services
        """)
        
        st.divider()
        st.subheader("🇪🇺 EU — EUIPO (European Union Intellectual Property Office)")
        
        col1, col2 = st.columns(2)
        with col1:
            euipo_url = f"https://www.tmdn.org/tmview/#/tmview/results?text={encoded}&page=1&pageSize=30&criteria=C"
            st.markdown(f"### [🔍 Search TMview (EUIPO) →]({euipo_url})")
            st.caption("Covers EUIPO + national offices")
        with col2:
            euipo_direct = f"https://euipo.europa.eu/eSearch/#advanced/trademarks/1/100/{{}}?trademarkName={encoded}"
            st.markdown(f"### [📋 EUIPO direct search →]({euipo_direct})")
            st.caption("EU-wide trademarks only")
        
        st.divider()
        st.subheader("🌍 Bonus: International Checks")
        cols = st.columns(3)
        with cols[0]:
            wipo = f"https://www.wipo.int/branddb/en/index.jsp?q={encoded}"
            st.markdown(f"[🌐 WIPO Global Brand DB]({wipo})")
            st.caption("60+ countries")
        with cols[1]:
            uk = f"https://trademarks.ipo.gov.uk/ipo-tmtext?searchTerm={encoded}"
            st.markdown(f"[🇬🇧 UK IPO]({uk})")
            st.caption("UK trademarks")
        with cols[2]:
            ca = f"https://ised-isde.canada.ca/cipo/trademark-search/srch?lang=eng&searchText={encoded}"
            st.markdown(f"[🇨🇦 Canada CIPO]({ca})")
            st.caption("Canadian trademarks")
        
        st.divider()
        st.subheader("✅ Pre-Publishing Trademark Checklist")
        st.markdown("""
        1. ☐ Search USPTO TESS for exact term — note any LIVE marks in Class 016 or 041
        2. ☐ Search TMview for EU coverage
        3. ☐ Search Amazon for existing books with similar titles (book titles themselves aren't trademarkable, but series names are)
        4. ☐ Search Google for the term + "trademark" or "®"
        5. ☐ Check domain availability (often signals if a brand owns it)
        6. ☐ For series names or brands you'll use across multiple books: strongly consider filing your own trademark
        """)


# ==================================================================
# PAGE: CATEGORY EXPLORER
# ==================================================================
elif page == "category":
    st.markdown('<div class="main-header">📂 Category Explorer</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Find the 3 best Amazon categories to place your book in</div>', unsafe_allow_html=True)
    
    # Comprehensive category database
    BOOK_CATEGORIES = {
        "gardening": [
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Container Gardening", "Low", "Mid"),
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Vegetables", "Med", "High"),
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Herbs", "Low", "Mid"),
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Organic", "Low", "Mid"),
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Houseplants", "Med", "High"),
        ],
        "plants": [
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Houseplants", "Med", "High"),
            ("Books > Science & Math > Biological Sciences > Botany", "Low", "Mid"),
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Flowers > Wild Flowers", "Low", "Low"),
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > By Region", "Low", "Mid"),
        ],
        "succulent": [
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Flowers > Cacti & Succulents", "Low", "High"),
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Houseplants", "Med", "High"),
            ("Books > Crafts, Hobbies & Home > Gardening & Horticulture > Container Gardening", "Low", "Mid"),
        ],
        "cooking": [
            ("Books > Cookbooks, Food & Wine > Special Diet > Vegetarian & Vegan", "Med", "High"),
            ("Books > Cookbooks, Food & Wine > Quick & Easy", "High", "High"),
            ("Books > Cookbooks, Food & Wine > Regional & International", "Med", "Med"),
            ("Books > Cookbooks, Food & Wine > Baking > Bread", "Med", "Med"),
        ],
        "fiction": [
            ("Books > Literature & Fiction > Genre Fiction > Coming of Age", "Med", "Med"),
            ("Books > Mystery, Thriller & Suspense > Mystery > Cozy > Crafts & Hobbies", "Low", "Mid"),
            ("Books > Romance > Contemporary", "High", "High"),
        ],
        "self help": [
            ("Books > Self-Help > Self-Esteem", "High", "High"),
            ("Books > Self-Help > Personal Transformation", "High", "High"),
            ("Books > Self-Help > Time Management", "Med", "Mid"),
            ("Books > Self-Help > Motivational", "High", "High"),
        ],
        "business": [
            ("Books > Business & Money > Entrepreneurship", "High", "High"),
            ("Books > Business & Money > Small Business & Entrepreneurship > New Business Enterprises", "Med", "High"),
            ("Books > Business & Money > Marketing & Sales > Marketing > Direct", "Med", "Mid"),
        ],
        "children": [
            ("Books > Children's Books > Activities, Crafts & Games > Activity Books", "High", "High"),
            ("Books > Children's Books > Animals > Pets", "High", "High"),
            ("Books > Children's Books > Education & Reference > Science, Nature & How It Works", "Med", "High"),
        ],
        "fitness": [
            ("Books > Health, Fitness & Dieting > Exercise & Fitness > Yoga", "High", "High"),
            ("Books > Health, Fitness & Dieting > Diets & Weight Loss > Other Diets", "Med", "High"),
            ("Books > Health, Fitness & Dieting > Aging > General", "Med", "Mid"),
        ],
        "art": [
            ("Books > Arts & Photography > Drawing", "Med", "High"),
            ("Books > Arts & Photography > Painting > Watercolor", "Med", "Mid"),
            ("Books > Crafts, Hobbies & Home > Crafts & Hobbies > Papercrafts > Origami", "Low", "Mid"),
        ],
        "mindfulness": [
            ("Books > Self-Help > Stress Management", "Med", "High"),
            ("Books > Religion & Spirituality > New Age & Spirituality > Mental & Spiritual Healing", "Med", "Mid"),
            ("Books > Health, Fitness & Dieting > Mental Health > Meditation", "Med", "High"),
        ],
        "default": [
            ("Books > Self-Help > Personal Transformation", "High", "High"),
            ("Books > Reference > Words, Language & Grammar > Vocabulary, Slang & Word Lists", "Low", "Low"),
            ("Books > Education & Teaching > Schools & Teaching", "Med", "Med"),
        ]
    }
    
    book_topic = st.text_input("Describe your book in 1-2 sentences", placeholder="e.g. A beginner's guide to growing succulents indoors with low light")
    book_keywords = st.text_input("Key words/themes (comma separated)", placeholder="succulents, indoor plants, low light, beginners")
    
    if st.button("📂 Find Best 3 Categories", type="primary", disabled=not book_topic):
        text = (book_topic + " " + book_keywords).lower()
        
        matched_cats = []
        for key, cats in BOOK_CATEGORIES.items():
            if key in text:
                matched_cats.extend(cats)
        
        if not matched_cats:
            matched_cats = BOOK_CATEGORIES["default"]
        
        # Dedupe + take top 3
        seen = set()
        top3 = []
        for cat in matched_cats:
            if cat[0] not in seen:
                seen.add(cat[0])
                top3.append(cat)
            if len(top3) == 3:
                break
        
        # Pad if less than 3
        while len(top3) < 3:
            for cat in BOOK_CATEGORIES["default"]:
                if cat[0] not in seen:
                    top3.append(cat)
                    seen.add(cat[0])
                    if len(top3) == 3:
                        break
        
        st.success("Here are 3 recommended Amazon categories:")
        
        for i, (cat_path, comp, demand) in enumerate(top3, 1):
            with st.container():
                st.markdown(f"### #{i}. {cat_path.split(' > ')[-1]}")
                st.markdown(f"**Full path**: `{cat_path}`")
                cols = st.columns(3)
                cols[0].metric("Competition", comp)
                cols[1].metric("Demand", demand)
                fit = "Excellent" if comp == "Low" and demand in ("Mid", "High") else ("Good" if demand != "Low" else "Niche")
                cols[2].metric("Fit Score", fit)
                
                # Amazon search link
                last_part = cat_path.split(' > ')[-1].lower().replace(' ', '+')
                search = f"https://www.amazon.com/s?k={urllib.parse.quote(last_part)}&i=stripbooks"
                st.markdown(f"🔗 [See current books in this category →]({search})")
                st.divider()
        
        st.info("""
        💡 **How to use these**: 
        - KDP lets you choose **2 categories during publishing**. You can request **up to 10 total** by emailing Amazon (kdp-support@amazon.com).
        - Pick categories where you can realistically rank top 20 — that's where the visibility happens.
        - **Low competition + Mid/High demand = jackpot**.
        """)


# ==================================================================
# PAGE: DESCRIPTION BUILDER
# ==================================================================
elif page == "description":
    st.markdown('<div class="main-header">✍️ Book Description Builder</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">SEO-ready, formatted descriptions for KDP & Amazon</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        title = st.text_input("Book title")
        subtitle = st.text_input("Subtitle (optional)")
        hook = st.text_area("Big promise / hook (1-2 sentences)", placeholder="What's the single best thing your reader gets?")
        audience = st.text_input("Target reader", placeholder="e.g. busy parents new to gardening")
    with col2:
        benefit1 = st.text_input("Benefit / outcome 1")
        benefit2 = st.text_input("Benefit / outcome 2")
        benefit3 = st.text_input("Benefit / outcome 3")
        benefit4 = st.text_input("Benefit / outcome 4 (optional)")
        keywords = st.text_input("SEO keywords (comma separated)", placeholder="indoor plants, low light plants, beginner gardening")
    
    style = st.selectbox("Description style", ["Standard (problem → solution → benefits)", "Story-driven (narrative hook)", "Listicle (heavy bullets)", "Minimalist (short & punchy)"])
    
    if st.button("✍️ Generate Description", type="primary", disabled=not title or not hook):
        benefits = [b for b in [benefit1, benefit2, benefit3, benefit4] if b.strip()]
        kw_list = [k.strip() for k in keywords.split(",") if k.strip()] if keywords else []
        
        # Build description in Amazon-supported HTML
        if "Story-driven" in style:
            desc = f"""<h2><strong>{title}</strong></h2>
{f"<h3><em>{subtitle}</em></h3>" if subtitle else ""}

<p><strong>{hook}</strong></p>

<p>If you're {audience.lower() if audience else 'reading this'}, you already know how hard it can feel. The advice out there is overwhelming, contradictory, and rarely written for someone like you.</p>

<p>This book changes that.</p>

<h3>What you'll learn inside:</h3>

<ul>
{chr(10).join(f'<li>✅ <strong>{b}</strong></li>' for b in benefits)}
</ul>

<p>Whether you're just starting out or looking to level up, <strong>{title}</strong> gives you the practical, step-by-step guidance you've been missing.</p>

<p><em>Scroll up and grab your copy now.</em></p>"""
        
        elif "Listicle" in style:
            desc = f"""<h2><strong>{title}</strong></h2>
{f"<h3><em>{subtitle}</em></h3>" if subtitle else ""}

<p><strong>{hook}</strong></p>

<h3>🎯 Perfect for:</h3>
<ul>
<li>{audience or 'Anyone wanting clear, practical guidance'}</li>
<li>Readers who want results, not theory</li>
<li>Beginners and experienced readers alike</li>
</ul>

<h3>📚 Inside this book you'll discover:</h3>
<ul>
{chr(10).join(f'<li>✅ {b}</li>' for b in benefits)}
</ul>

<h3>💡 Why this book is different:</h3>
<ul>
<li>Clear, easy-to-follow chapters</li>
<li>Real examples you can apply immediately</li>
<li>Written for busy people, not academics</li>
</ul>

<p><strong>Ready to begin? Scroll up and click "Buy Now."</strong></p>"""
        
        elif "Minimalist" in style:
            desc = f"""<h2><strong>{title}</strong></h2>
{f"<h3><em>{subtitle}</em></h3>" if subtitle else ""}

<p><strong>{hook}</strong></p>

<p>Inside, you'll learn:</p>
<ul>
{chr(10).join(f'<li>{b}</li>' for b in benefits)}
</ul>

<p><em>For {audience or 'readers'} who want results.</em></p>

<p><strong>Get your copy now.</strong></p>"""
        
        else:  # Standard
            desc = f"""<h2><strong>{title}</strong></h2>
{f"<h3><em>{subtitle}</em></h3>" if subtitle else ""}

<p><strong>{hook}</strong></p>

<p>Are you {audience.lower() if audience else 'looking for a clear path forward'}? You're not alone — and you don't have to figure it out by trial and error.</p>

<h3>In <em>{title}</em>, you'll discover:</h3>

<ul>
{chr(10).join(f'<li>✅ <strong>{b}</strong></li>' for b in benefits)}
</ul>

<p>This isn't a textbook. It's a practical, no-fluff guide written for real people who want real results.</p>

<h3>Here's what makes this book different:</h3>
<ul>
<li>📖 Step-by-step chapters that build on each other</li>
<li>🎯 Action items at the end of every section</li>
<li>💡 Examples drawn from real-world experience</li>
<li>⏱️ Designed to be read in a weekend</li>
</ul>

<p><strong>If you're ready to stop guessing and start doing, this is the book for you.</strong></p>

<p><em>Scroll up, click "Buy Now," and start today.</em></p>"""
        
        # SEO keyword injection check
        st.subheader("📄 Your Description (HTML, KDP-ready)")
        st.code(desc, language="html")
        
        st.divider()
        
        col1, col2, col3 = st.columns(3)
        char_count = len(re.sub('<[^<]+?>', '', desc))
        col1.metric("Characters (rendered)", char_count, f"{4000 - char_count} left of 4000 limit")
        col2.metric("Words", len(re.sub('<[^<]+?>', '', desc).split()))
        col3.metric("Benefits listed", len(benefits))
        
        st.divider()
        st.subheader("🔍 SEO Keyword Audit")
        if kw_list:
            for kw in kw_list:
                count = desc.lower().count(kw.lower())
                if count == 0:
                    st.warning(f"⚠️ **'{kw}'** — Not in description. Consider working it in.")
                elif count == 1:
                    st.success(f"✅ **'{kw}'** — Appears 1× (good)")
                elif count <= 3:
                    st.success(f"✅ **'{kw}'** — Appears {count}× (great)")
                else:
                    st.info(f"ℹ️ **'{kw}'** — Appears {count}× (may be over-stuffed)")
        
        st.divider()
        st.subheader("📥 Download")
        col1, col2 = st.columns(2)
        with col1:
            st.download_button("⬇️ HTML version", desc, f"{title.replace(' ', '_')}_description.html", "text/html")
        with col2:
            plain = re.sub('<[^<]+?>', '', desc)
            st.download_button("⬇️ Plain text", plain, f"{title.replace(' ', '_')}_description.txt", "text/plain")
        
        st.info("""
        💡 **How to use this**:
        1. Copy the HTML version
        2. Go to KDP > your book > Edit details
        3. Paste into the **Description** field
        4. KDP supports: `<h2>`, `<h3>`, `<p>`, `<strong>`, `<em>`, `<ul>`, `<li>`, `<br>`
        """)


# ---------- FOOTER ----------
st.sidebar.divider()
st.sidebar.caption("v1.0 · Open source · Built with Streamlit")
