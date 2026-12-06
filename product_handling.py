import re
import sqlite3
import pandas as pd
from groq import RateLimitError

DB_PATH = "flipkart_products.db"
GROQ_MODEL = "openai/gpt-oss-20b"

SQL_PROMPT = """You are an expert in understanding the database schema and generating SQL queries for a natural language question
pertaining to the data you have. The schema is provided in the schema tags.
<schema>
table: products

fields:
product_link - string (hyperlink to product)
title - string (name of the product)
brand - string (brand of the product)
price - integer (price of the product in Indian Rupees)
discount - float (discount on the product. 10 percent discount is represented as 0.1, 20 percent as 0.2, and such)
avg_rating - float (average rating of the product. Range 0-5, 5 is the highest.)
total_ratings - integer (total number of ratings for the product)
</schema>

Make sure whenever you try to search for the brand name, the name can be in any case. So, use case-insensitive matching to avoid inaccurate SQL queries. Never use "ILIKE" as it is not supported in SQLite.
Note that `price` may be stored as text, so use CAST(price AS INTEGER) when comparing prices.
If the user does not specify a number of results, add `LIMIT 5` to the query.
Create a single SQL query for the question provided.
The query should have all the fields in the SELECT clause (i.e., SELECT *)
Just the SQL query is needed, nothing more. Always provide the SQL strictly between <SQL></SQL> tags.
"""


def run_query(query: str, db_path: str = DB_PATH):
    if query.strip().upper().startswith("SELECT"):
        with sqlite3.connect(db_path) as conn:
            return pd.read_sql_query(query, conn)
    return None


def generate_sql_query(question: str, groq_client, model: str = GROQ_MODEL):
    chat_completion = groq_client.chat.completions.create(
        messages=[
            {"role": "user", "content": SQL_PROMPT},
            {"role": "user", "content": question},
        ],
        model=model,
        temperature=0.2,
        max_tokens=512,
    )
    return chat_completion.choices[0].message.content


def format_products(df: pd.DataFrame, max_items: int = 10) -> list[dict]:
    """Converts SQLite query results directly into product card dicts."""
    products = []
    for idx, row in enumerate(df.head(max_items).to_dict(orient="records"), start=1):
        # Format price
        raw_price = row.get("price")
        try:
            price_str = f"₹{int(float(raw_price)):,}"
        except (TypeError, ValueError):
            price_str = f"₹{raw_price}" if raw_price else "N/A"

        # Format rating
        raw_rating = row.get("avg_rating")
        rating_str = f"{float(raw_rating):.1f}" if pd.notna(raw_rating) else "N/A"

        # Format discount (0.35 -> "35% OFF")
        raw_discount = row.get("discount")
        if pd.notna(raw_discount) and float(raw_discount) > 0:
            pct = round(float(raw_discount) * 100)
            discount_str = f"{pct}% OFF"
        else:
            discount_str = None

        products.append(
            {
                "name": f"{idx}. {row.get('title', 'Unnamed Product')}",
                "rating": rating_str,
                "price": price_str,
                "discount": discount_str,
                "url": row.get("product_link", "#"),
            }
        )
    return products


def sql_chain(question: str, groq_client, db_path: str = DB_PATH):
    """Orchestrates Text-to-SQL and formats results directly into product cards."""
    try:
        sql_query = generate_sql_query(question, groq_client)
    except RateLimitError:
        return {
            "content": "The AI service is temporarily rate-limited. Please wait a few seconds and try again."
        }

    matches = re.findall(r"<SQL>(.*?)</SQL>", sql_query, re.DOTALL)
    if not matches:
        return {
            "content": "Sorry, the system was unable to generate a valid database query for your question."
        }

    clean_query = matches[0].strip()
    print(f"Executing SQL query: {clean_query}")

    response = run_query(clean_query, db_path=db_path)
    if response is None or response.empty:
        return {
            "content": "I could not find any products matching your specific requirements."
        }

    return {"products": format_products(response)}