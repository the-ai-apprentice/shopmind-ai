import streamlit as st

def render_product_cards(products : list[dict]):
    for product in products:
        with st.container(border = True):
            col_info, col_btn = st.columns([3, 1], vertical_alignment = "center")
            with col_info:
                st.markdown(f"**{product['name']}**")
                discount_badge = (
                    f" :green-badge[{product['discount']}]"
                    if product.get("discount")
                    else ""
                )
                st.markdown(
                    f"⭐ {product['rating']} &nbsp;&nbsp; **{product['price']}**{discount_badge}"
                )

            with col_btn:
                st.link_button(
                    "View Product ↗",
                    url = product["url"],
                    use_container_width = True
                )