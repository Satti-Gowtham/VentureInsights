# VentureInsights 🚀

**VentureInsights** is an AI-powered engine designed to surface emerging technology trends by ingesting, clustering, and summarizing signals from multiple high-signal sources.

Built for venture capital analysts, technical researchers, and innovation teams, it automates the discovery of "what's next" by transforming raw data into structured, actionable intelligence.

---

## 🌟 Key Features

### 1. Multi-Source Deep Ingestion
- **RSS Feeds**: Fetches headlines from TechCrunch, Hacker News, The Verge, etc.
- **Deep Content Extraction**: Uses **Trafilatura** to crawl article links and extract full text content for richer analysis.
- **GitHub Trending**: Scrapes trending repositories and fetches **README.md** content to understand project capabilities.
- **Unified Schema**: Normalizes all data into a consistent format (Title, Summary, Full Content, URL, Date, Source).
- **Extensible Architecture**: Easy-to-add new ingestors (e.g., ProductHunt, ArXiv) via a base `Ingestor` class.

### 2. Semantic Understanding
- **Vector Embeddings**: Uses `SentenceTransformers` (`all-MiniLM-L6-v2`) to convert raw text into high-dimensional vectors, capturing semantic meaning beyond keyword matching.
- **Vector Database**: specific high-performance storage using **ChromaDB** for fast similarity search and retrieval.

### 3. Intelligent Trend Discovery
- **Unsupervised Clustering**: Utilizes **HDBSCAN** (with KMeans fallback) to group semantically similar signals into cohesive clusters.
- **Noise Reduction**: Automatically identifies and discards outliers/noise to focus only on strong signals.

### 4. Generative AI Summarization
- **LLM Integration**: Leverages **Groq API** (Llama 3.3 70B) to analyze clusters and generate comprehensive trend reports.
- **Structured Outputs**: Produces JSON-formatted insights including Titles, Summaries, Key Takeaways, Audience, and Relevance Scores.

### 5. Interactive Dashboard
- **Streamlit UI**: A clean, responsive web interface to trigger pipelines and explore generated trend reports.
- **Drill-down**: View source signals and URLs for every identifying trend.

---

## 🛠️ Tech Stack

| Component | Technology / Library | Key Characteristic |
|---|---|---|
| **Language** | Python 3.9+ | Rich ecosystem for AI/ML and data engineering. |
| **Ingestion** | `feedparser`, `requests`, `beautifulsoup4`, `trafilatura` | Robust fetching, deep content extraction, and HTML parsing. |
| **Embeddings** | `sentence-transformers` | State-of-the-art local text embeddings (free, fast). |
| **Vector DB** | ChromaDB | Open-source, local, lightweight vector store. |
| **Clustering** | HDBSCAN / Scikit-Learn | Density-based clustering best suited for unknown topic counts. |
| **LLM** | Groq API (Llama 3) | High-performance inference, extremely fast and cost-effective. |
| **UI** | Streamlit | Rapid prototyping and data visualization. |

---

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.9 or higher
- A Groq API Key (Get key [here](https://console.groq.com/keys))

### Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/yourusername/VentureInsights.git
   cd VentureInsights
   ```

2. **Set Up Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   *Note: This may take a few minutes as it downloads PyTorch and other ML libraries.*

4. **Configure Environment**
   Create a `.env` file in the root directory:
   ```env
   GROQ_API_KEY=your_actual_api_key_here
   # Optional overrides
   # CHROMA_DB_PATH=data/chroma_db
   ```

### Running the Engine

**Option A: Full Pipeline (CLI)**
Run the entire ingestion-to-insight workflow:
```bash
python -m src.main
```
*This will fetch data, generate embeddings, cluster trends, and save `data/trend_reports.json`.*

**Option B: Interactive UI**
Launch the dashboard to run pipelines and view results:
```bash
streamlit run src/ui/app.py
```

---
