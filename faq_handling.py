import pandas as pd
import chromadb
from dotenv import load_dotenv
from chromadb.utils import embedding_functions

load_dotenv()

GROQ_MODEL = "openai/gpt-oss-20b"

def init_faq_collection(path: str = "resources/faq_data.csv", collection_name: str = "faqs"):
    chroma_client = chromadb.Client()
    embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    existing_collections = [c.name for c in chroma_client.list_collections()]
    collection = chroma_client.get_or_create_collection(
        name=collection_name,
        embedding_function=embedding_function,
    )
    if collection_name not in existing_collections:
        df = pd.read_csv(path)
        docs = df["question"].to_list()
        metadata = [{"answer": ans} for ans in df["answer"].to_list()]
        ids = [f"id{i}" for i in range(len(docs))]

        collection.add(documents=docs, metadatas=metadata, ids=ids)
        print(f"FAQ data successfully ingested into Chroma collection: {collection_name}")

    return collection

def get_relevant_qa(query: str, collection):
    return collection.query(query_texts=[query], n_results=2)


def generate_answer(query: str, context: str, groq_client, model: str = GROQ_MODEL):
    prompt = f"""Given the question and context below, generate the answer based only on the context.
If you don't find the answer inside the context then say "I don't know".
Do not make things up.

QUESTION: {query}

CONTEXT: {context}
"""
    chat_completion = groq_client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model=model,
    )
    return chat_completion.choices[0].message.content


def faq_chain(query: str, collection, groq_client):
    results = get_relevant_qa(query, collection)
    context = " ".join([r.get("answer", "") for r in results["metadatas"][0]])
    return generate_answer(query, context, groq_client)