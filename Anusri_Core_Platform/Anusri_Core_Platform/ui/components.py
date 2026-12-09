
import streamlit as st


def render_sidebar(settings):
    with st.sidebar:
        st.markdown("# ✨ ContentHub")
        st.caption("Your intelligent content workspace")

        st.divider()

        st.markdown("### WORKSPACE")

        page = st.radio(
            "Navigate",
            [
                "🏠 Home",
                "✨ Create Content",
                "📚 My History",
                "📊 Analytics",
                "⚙️ Settings"
            ],
            label_visibility="collapsed"
        )

        st.divider()

        st.markdown("### SYSTEM STATUS")

        if settings["demo_mode"]:
            st.success("Demo Mode Active")
        else:
            st.success(f"AI Provider: {settings['provider']}")

        st.caption("Your API keys remain private.")

        return page
