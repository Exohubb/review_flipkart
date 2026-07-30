<div align="center">

# ⚡ FlipScrape

### Flipkart Review Intelligence & Resilient Web Scraper

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.1%2B-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.org/)
[![Beautiful Soup](https://img.shields.io/badge/BeautifulSoup-4.13-4B8BBE?style=for-the-badge)](https://www.crummy.com/software/BeautifulSoup/)
[![License](https://img.shields.io/badge/License-MIT-green.style=for-the-badge)](LICENSE)

*A high-performance, offline-first web scraping intelligence platform for Flipkart product reviews featuring DOM anchor-based parsing, local JSON/CSV caching, star rating breakdown analytics, and interactive client-side filters.*

---

</div>

## 📌 Overview

Traditional Flipkart review scrapers often break because Flipkart frequently updates its CSS class obfuscation strings (`_16PBlm`, `cPHxWn`, `DOjaWF`). When legacy regex scrapers fail, they often output duplicate or corrupted single-review data.

**FlipScrape** solves this with a **Multi-Strategy Scraper Engine** that anchors onto immutable structural text markers (`Verified Purchase`, `Certified Buyer`) to reliably traverse parent DOM containers. It extracts 10 to 20+ authentic, verified customer reviews per product, computes sentiment metrics, caches results locally for instant offline loading, and provides a sleek modern dark-mode dashboard.

---

## ✨ Key Features

- 🛡️ **Resilient Multi-Strategy Scraper**:
  - **DOM Anchor Traversal**: Locates review cards via text markers (`Verified Purchase`, `Certified Buyer`), rendering the scraper immune to Flipkart class name updates.
  - **Modern Class Fallbacks**: Supports recent and legacy CSS class selectors (`css-g5y9jx`, `r-eu3ka`, `_16PBlm`).
  - **Noise Suppression**: Automatically filters out pagination numbers, dates, locations, and site footers.
- ⚡ **Offline-First Sub-Second Caching**:
  - Automatically saves scraped data to local JSON and CSV files in the `data/` directory.
  - Subsequent queries load instantly (< 0.05s) without making outbound HTTP requests.
  - **Corrupt Cache Invalidation**: Detects invalid single-item cache entries and automatically triggers live re-scraping.
- 📊 **Rating Analytics & Breakdown**:
  - Calculates Average Rating Score, Total Review Count, and Positive Sentiment %.
  - Visual 1–5 Star Rating Distribution Progress Bars.
- 🎯 **Interactive Filtering & Search**:
  - Clickable rating chips: Filter by `All`, `5 Stars`, `4 Stars`, `3 Stars`, `2 Stars`, or `1 Star`.
  - Real-time client-side text search across reviewer names, headings, and comments.
- 🚀 **REST API & Data Export**:
  - Export review datasets directly to `.csv` format.
  - Public JSON API endpoint (`/api/reviews?q=<query>`) with force-refresh support (`&refresh=1`).
- 🔌 **Optional MongoDB Support**:
  - Flexible storage abstraction that uses lightweight local file storage by default, with automatic fallback sync if MongoDB environment variables are configured.

---

## 🛠️ Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Backend Framework** | [Flask 3.1](https://flask.palletsprojects.org/) |
| **Parsing Engine** | [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) + [Requests](https://requests.readthedocs.io/) |
| **Storage Engine** | Native File I/O (JSON + CSV) + [PyMongo](https://pymongo.readthedocs.io/) |
| **Frontend UI** | HTML5, Modern Vanilla CSS3 (Glassmorphic Dark Mode) |
| **Iconography & Fonts** | FontAwesome 6, Google Fonts (Inter) |

---

## 📁 Repository Structure

```text
review_flipkart/
├── application.py          # Core Flask app, routing & multi-strategy scraper
├── storage.py              # Offline JSON/CSV storage manager & cache controls
├── test_app.py             # Automated unit test suite
├── requirements.txt        # Python package dependencies
├── .gitignore              # Git ignore rules
├── static/
│   └── css/
│       └── style.css       # Design system, progress bars & responsive styles
├── templates/
│   ├── base.html           # Base HTML layout template
│   ├── index.html          # Main search page & recent cache history
│   └── results.html        # Analytics dashboard & review cards layout
└── data/                   # Local directory storing JSON & CSV review caches
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.8+** installed on your system.
- `pip` package manager.

### Installation

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/Exohubb/review_flipkart.git
   cd review_flipkart
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   ```bash
   python application.py
   ```
   The Flask server will start at `http://127.0.0.1:8000`.

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/` | `GET` | Home search page & cached queries history |
| `/review` | `GET` / `POST` | Scrapes/loads product reviews and renders dashboard (`content=query`) |
| `/api/reviews` | `GET` | REST API returning JSON (`?q=query&refresh=1`) |
| `/download/<query>`| `GET` | Downloads scraped CSV dataset for query |
| `/clear_cache` | `GET` | Clears all cached JSON and CSV files |
| `/health` | `GET` | Returns system health status and cached items count |

---

## 🧪 Running Unit Tests

Execute the test suite to verify routing, storage manager, scraper fallbacks, and caching speed:

```bash
python test_app.py
```

Expected Output:
```text
Ran 5 tests in 0.034s
OK
```

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.
