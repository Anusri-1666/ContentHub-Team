
import streamlit as st


def render_dashboard():

    st.markdown("""
    <style>
    .hero-box {
        background: linear-gradient(120deg, #21164f, #6546c7, #9875e8);
        padding: 35px;
        border-radius: 20px;
        color: white;
        margin-bottom: 25px;
    }

    .hero-box h1 {
        font-size: 38px;
        margin-bottom: 8px;
    }

    .hero-box p {
        font-size: 16px;
        color: #eee8ff;
    }

    .section-title {
        font-size: 23px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    .feature-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #e9e5f5;
        min-height: 145px;
        margin-bottom: 12px;
    }

    .feature-card h3 {
        color: #6546c7;
        font-size: 19px;
    }

    .feature-card p {
        color: #666;
        font-size: 14px;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 18px;
        border-radius: 14px;
        border: 1px solid #e9e5f5;
    }
    </style>

    <div class="hero-box">
        <h1>✨ Welcome to ContentHub</h1>
        <p>
        Your smart AI workspace to transform documents into
        summaries, quizzes, study notes and professional reports.
        </p>
        <p>Upload. Transform. Create. Learn.</p>
    </div>
    """, unsafe_allow_html=True)

    # Overview metrics
    st.markdown("### 🚀 Platform Overview")

    a, b, c = st.columns(3)

    a.metric("✨ Transformation Tools", "7")
    b.metric("📁 Supported Uploads", "TXT + PDF")
    c.metric("📥 Export Formats", "TXT · PDF · DOCX")

    st.markdown(
        '<div class="section-title">💡 What can you create?</div>',
        unsafe_allow_html=True
    )

    # Feature cards
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>📝 Smart Summaries</h3>
            <p>Convert lengthy documents into short,
            medium or detailed summaries.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
            <h3>📚 Study Notes</h3>
            <p>Generate organized notes and important
            points from your learning material.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
            <h3>📊 Structured Reports</h3>
            <p>Turn raw information into organized
            and professional reports.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>🧠 AI Quizzes</h3>
            <p>Create practice questions with different
            difficulty levels.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
            <h3>❓ Question & Answer</h3>
            <p>Generate useful questions and answers
            from your source content.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
            <h3>⚡ Simplify Content</h3>
            <p>Make difficult topics easier to understand
            using simple explanations.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### 🎯 Ready to get started?")
    st.info(
        "Open **Create Content** from the sidebar, "
        "add your document and generate your first AI output!"
    )
