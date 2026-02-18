# Architecture & Design

This document details the internal architecture, component interactions, and data flow of the **VentureInsights** engine.

## 📌 High-Level Architecture

The system follows a modular pipeline architecture, where data flows sequentially through distinct stages: Ingestion -> Processing -> Embedding -> Storage -> Analysis -> Presentation.

```mermaid
graph TD
    subgraph "External Sources"
        RSS[RSS Feeds]
        GH[GitHub API]
    end

    subgraph "Ingestion Layer"
        Ext[Deep Content Extraction (Trafilatura)]
        NORM[Data Normalizer]
    end

    subgraph "Core Engine"
        EMBED[SentenceTransformers<br/>(all-MiniLM-L6-v2)]
        VEC_DB[(ChromaDB)]
        CLUSTER[HDBSCAN / KMeans]
    end

    subgraph "Intelligence Layer"
        SUM[TrendSummarizer]
        LLM[Groq API (Llama 3)]
    end

    subgraph "User Interface"
        UI[Streamlit Dashboard]
    end

    RSS --> Ext
    GH --> Ext
    Ext --> NORM
    NORM --> EMBED
    EMBED --> VEC_DB
    VEC_DB --> CLUSTER
    CLUSTER --> SUM
    SUM -- Context --> LLM
    LLM -- Trends JSON --> SUM
    SUM --> UI
```

---

## 🧩 Component Breakdown

### 1. Ingestion Layer (`src/ingest/`)
Responsible for fetching raw data from heterogeneous sources.

- **Ingestors**: Extract raw data from external sources.
    - **RSS Ingestor**: Fetches articles from tech news feeds. Uses `requests` and `trafilatura` for deep content extraction.
    - **GitHub Ingestor**: Scrapes trending repositories from GitHub and fetches `README.md` content for context.
- **Deep Extraction**: Ensures analysis is based on full article text/READMEs, not just summaries.
- **Base Class**:
    - `fetch()`: Retrieves raw data.
    - `normalize()`: Converts raw data into the standard schema.

### 2. Processing Layer (`src/process/`)
Ensures data quality and consistency before storage.

- **Standard Schema**:
    ```json
    {
        "id": "md5_hash_of_source_url",
        "title": "Article or Repo Title",
        "summary": "Short description or content snippet",
        "url": "Original Source URL",
        "date": "ISO8601 Timestamp",
        "source": "Source Name (e.g., TechCrunch, GitHub)"
    }
    ```
- **`validate_and_clean_data`**: Removes HTML tags, standardizes whitespace, and filters incomplete records.

### 3. Embedding & Storage (`src/embed/`, `src/store/`)
Transforms text into vector representations for semantic search and clustering.

- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2`
    - **Why?** Excellent balance of speed and performance. Runs efficiently on CPU.
    - **Output**: 384-dimensional dense vectors.
- **Vector Database**: **ChromaDB**
    - **Why?** Embeddable, open-source, no external service dependency.
    - Stores both the vector and the original metadata for retrieval.

### 4. Analysis Layer (`src/analysis/`)
The core intelligence engine.

- **Clustering (`Clusterer`)**:
    - **Primary Algorithm**: **HDBSCAN** (Hierarchical Density-Based Spatial Clustering of Applications with Noise).
        - *Benefit*: Does not require specifying `k` (number of clusters) beforehand. Robust to noise.
    - **Fallback**: **K-Means**. Used if HDBSCAN fails or dataset is too small.
- **Summarization (`TrendSummarizer`)**:
    - **Model**: **Groq API (Llama 3.3 70B)**.
    - **Process**:
        1. Selects representative documents from each cluster.
        2. Constructs a context-rich prompt.
        3. Generates a structured JSON summary (Title, Summary, Takeaways, Audience).

### 5. UI Layer (`src/ui/`)
- Built with **Streamlit** for rapid interactivity.
- **`app.py`**:
    - Triggers the full pipeline execution on demand.
    - Loads generated trend reports from JSON sidecar files.
    - Renders trends in a responsive grid layout.

---

## 🔄 Data Flow

1. **Trigger**: User initiates pipeline via CLI or UI.
2. **Fetch**: Ingestors run in parallel (conceptually) to gather latest data.
3. **Normalize**: Data is mapped to the common schema.
4. **Deduplicate**: System checks mostly by ID (hash of URL) to avoid reprocessing same signals (basic implementation).
5. **Embed**: New text fields are passed through the Transformer model.
6. **Index**: Vectors and metadata are upserted into ChromaDB.
7. **Cluster**: All active vectors are retrieved and clustered.
8. **Synthesize**: Each cluster is sent to the LLM for summarization.
9. **Display**: Results are saved to disk and rendered in the UI.

## 🛡️ Future Considerations

- **Incremental Updates**: Currently, the system re-clusters everything. Future versions could implement incremental clustering.
- **Advanced RAG**: Query specific clusters for more details using a chat interface.
- **Multi-Modal**: Ingest images or video transcripts from sources like YouTube.
- **Deployment**: containerize with Docker for cloud deployment (e.g., Google Cloud Run).
