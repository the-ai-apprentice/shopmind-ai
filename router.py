from sentence_transformers import SentenceTransformer, util

ROUTES = {
    "faq": [
        "What is the return policy of the products?",
        "Do I get discount with the HDFC credit card?",
        "How can I track my order?",
        "What payment methods are accepted?",
        "How long does it take to process a refund?",
    ],
    "sql": [
        "I want to buy nike shoes that have 50% discount.",
        "Are there any shoes under Rs. 3000?",
        "Do you have formal shoes in size 9?",
        "Are there any Puma shoes on sale?",
        "What is the price of puma running shoes?",
        "Show me all Nike shoes with rating higher than 4.5",
    ],
}


def init_router(model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
    router_model = SentenceTransformer(model_name)
    route_embeddings = {
        name: router_model.encode(utterances, convert_to_tensor=True)
        for name, utterances in ROUTES.items()
    }
    return router_model, route_embeddings


def route_query(query: str, router_model, route_embeddings, threshold: float = 0.35):
    query_embedding = router_model.encode(query, convert_to_tensor=True)

    best_route = None
    best_score = -1.0

    for route_name, embeddings in route_embeddings.items():
        score = util.cos_sim(query_embedding, embeddings).max().item()
        if score > best_score:
            best_score = score
            best_route = route_name

    return best_route if best_score >= threshold else None