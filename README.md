# 🛍️ E-Commerce GenAI Assistant

An intelligent, dual-intent conversational chatbot built with **Streamlit**, **Groq**, **ChromaDB**, and **SQLite**. Designed to modernize the e-commerce discovery experience (modeled on Flipkart), this assistant replaces rigid keyword filters with natural language search—handling both store policy FAQs and live product catalog queries in a single interface.

![E-Commerce Assistant UI](UI.png)

---

## ✨ Key Features

- **Dual-Intent Semantic Routing:** Uses `sentence-transformers/all-MiniLM-L6-v2` with cosine similarity to classify user queries in milliseconds—routing policy questions to ChromaDB and product inquiries to SQLite without wasting an LLM call on intent classification.
- **FAQ & Policy Pipeline (RAG):** Embeds only FAQ *questions* into ChromaDB while storing *answers* as metadata, preventing keyword overlap and ensuring accurate, grounded responses via Groq.
- **Product Database Pipeline (Text-to-SQL):** Translates natural language queries (e.g., *"Show me top 3 Nike shoes with rating higher than 4.5"*) into SQLite `SELECT` queries, executes them against `flipkart_products.db`, and formats the results into structured JSON for interactive UI cards.
- **Interactive Product Cards:** Renders product titles, ratings, prices (₹), discount badges, and external `View Product ↗` links natively in Streamlit.
- **Resource Caching & Controls:** Uses `@st.cache_resource` in `main.py` to load the Groq client, ChromaDB collection, and router embeddings once. Includes sidebar controls for **Routing Mode** (`Auto`, `FAQ & Policy Only`, `Product Database Only`), **Source Badges**, and **Clear Chat**.

---

## 🏗️ Technical Architecture

```text
User Query (Streamlit UI)
        │
        ▼
┌───────────────────┐
│  Semantic Router  │  (all-MiniLM-L6-v2 cosine similarity)
└─────────┬─────────┘
          │
    ┌─────┴─────┐
    ▼           ▼
[FAQ Route]  [SQL Route]
    │           │
    ▼           ▼
ChromaDB     Groq LLM (Text-to-SQL)
(Embeddings)    │
    │           ▼
    │        SQLite (flipkart_products.db)
    │           │
    ▼           ▼
Groq LLM     Groq LLM (JSON Data Comprehension)
    │           │
    ▼           ▼
Policy       Interactive Product Cards
Response     (visual_elements.py)
```

---

## 🛠️ Tech Stack

- **Frontend:** Streamlit (`>=1.44.0`) + Custom CSS (`style.css`)
- **LLM Inference:** Groq Cloud (`qwen/qwen3.8-27b`)
- **Embeddings & Routing:** `sentence-transformers/all-MiniLM-L6-v2`
- **Vector Database:** ChromaDB (FAQ storage & retrieval)
- **Relational Database:** SQLite (`flipkart_products.db`)
- **Data Handling:** Pandas, `sqlite3`, `python-dotenv`

---

## 📁 Project Structure

```text
.
├── .env                    # Environment variables (GROQ_API_KEY)
├── UI.png                  # Application UI preview
├── requirements.txt        # Python dependencies
├── main.py                 # Streamlit app entry point & cached resources
├── router.py               # Semantic router (intent classification)
├── faq_handling.py         # ChromaDB ingestion & FAQ RAG chain
├── product_handling.py     # Text-to-SQL & JSON data comprehension chain
├── visual_elements.py      # Streamlit product card renderer
├── style.css               # Custom sidebar layout & styling
├── flipkart_products.db    # SQLite product inventory database
└── resources/
    └── faq_data.csv        # Store FAQ dataset (question, answer)
```

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/the-ai-apprentice/shopmind-ai.git
cd shopmind-ai
```

### 2. Create a Virtual Environment & Install Dependencies
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the root directory and add your Groq API key:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Verify Data Files
Ensure the following data files are in place:
- `resources/faq_data.csv` containing `question` and `answer` columns.
- `flipkart_products.db` containing the `products` table (`product_link`, `title`, `brand`, `price`, `discount`, `avg_rating`, `total_ratings`).

### 5. Run the Application
```bash
streamlit run main.py
```

---

## 💡 Example Queries

- **FAQ & Policy:**
  - *"What is your refund policy?"*
  - *"Do I get a discount with an HDFC credit card?"*
  - *"How can I track my order?"*
- **Product Database:**
  - *"Show me top 3 Nike shoes with rating higher than 4.5"*
  - *"Are there any Puma shoes under ₹3000?"*
  - *"Give me running shoes with more than 30% discount"*

---

## 🔧 Tuning the Semantic Router

If a query is misclassified or triggers the fallback message, open `router.py` and add 1–2 representative example phrases to the `ROUTES["faq"]` or `ROUTES["sql"]` lists. You can also adjust the similarity `threshold` (default `0.35`) in `route_query()`.