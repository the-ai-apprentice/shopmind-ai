import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from faq_handling import init_faq_collection, faq_chain
from product_handling import sql_chain
from router import init_router, route_query
from visual_elements import render_product_cards

load_dotenv()

st.set_page_config(
    page_title="E-Commerce Assistant",
    page_icon="🛍️",
    layout="centered",
)

with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# --- Catched initialization ---
@st.cache_resource
def load_groq_client():
    return Groq()

@st.cache_resource
def load_router():
    return init_router()

@st.cache_resource
def load_faq_collection():
    return init_faq_collection(path="resources/faq_data.csv", collection_name="faqs")

groq_client = load_groq_client()
faq_collection = load_faq_collection()
router_model, route_embeddings = load_router()


if "messages" not in st.session_state:
    st.session_state.messages = []

# --- sidebar ---
with st.sidebar:
    st.header("⚙️ Settings")

    routing_mode = st.selectbox(
        "Routing Mode",
        options = ["Auto (FAQ + Database)"],
        disabled = True,
        index = 0
    )

    show_badges = st.toggle("Show Source Badges", value = True)

    st.divider()

    if st.button("Clear Chat", use_container_width = True):
        st.session_state.messages = []
        st.rerun()

# --- main area ---
st.title("E-Commerce Assistant")
st.caption("Ask about store policies or search the product catalog")

# --- render chat history ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and show_badges and msg.get("source"):
            badge_color = "violet" if msg["source"] == "FAQ & Policy" else "green"
            st.badge(msg["source"], color = badge_color)
        if msg.get("content"):
            st.markdown(msg["content"])
        if msg.get("products"):
            render_product_cards(msg["products"])

# --- chat input ---
prompt = st.chat_input("Write your query...", accept_file = True)

if prompt:
    user_text = prompt.text if hasattr(prompt, "text") else str(prompt)
    st.session_state.messages.append({"role" : "user", "content" : user_text})

    with st.chat_message("user"):
        st.markdown(user_text)

    with st.chat_message("assistant"):
        # Determine route
        if routing_mode == "FAQ & Policy Only":
            route = "faq"
        elif routing_mode == "Product Database Only":
            route = "sql"
        else:
            route = route_query(user_text, router_model, route_embeddings)
            
        # Execute chain
        if route == "faq":
            source = "FAQ & Policy"
            if show_badges:
                st.badge(source, color="violet")
            with st.spinner("Searching FAQs..."):
                reply = faq_chain(user_text, faq_collection, groq_client)
            st.markdown(reply)
            st.session_state.messages.append(
                {"role": "assistant", "source": source, "content": reply}
            )

        elif route == "sql":
            source = "Product Database"
            if show_badges:
                st.badge(source, color="green")
            with st.spinner("Searching product catalog..."):
                result = sql_chain(user_text, groq_client)

            if result.get("products"):
                render_product_cards(result["products"])
                st.session_state.messages.append(
                    {"role": "assistant", "source": source, "products": result["products"]}
                )
            else:
                st.markdown(result["content"])
                st.session_state.messages.append(
                    {"role": "assistant", "source": source, "content": result["content"]}
                )

        else:
            fallback = "I'm not sure how to help with that. Try asking about store policies or searching for products."
            st.markdown(fallback)
            st.session_state.messages.append({"role": "assistant", "content": fallback})