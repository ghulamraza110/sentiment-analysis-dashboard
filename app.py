"""
Sentiment Analysis Dashboard - Streamlit Application
Analyzes social media text using VADER sentiment analysis
"""

import streamlit as st

from data_handler import (
    create_results_dataframe,
    export_to_csv,
    get_sample_data,
    parse_uploaded_file,
)
from sentiment_analyzer import SentimentAnalyzer
from visualizations import (
    create_confidence_distribution,
    create_score_distribution_chart,
    create_sentiment_bar_chart,
    create_sentiment_pie_chart,
    create_wordcloud,
)

# Page configuration
st.set_page_config(
    page_title="Sentiment Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #FFFFFF;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #FFA500;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f9fafb;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #3b82f6;
    }
    .positive-card {
        border-left-color: #10b981;
    }
    .negative-card {
        border-left-color: #ef4444;
    }
    .neutral-card {
        border-left-color: #6b7280;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'analyzer' not in st.session_state:
    st.session_state.analyzer = SentimentAnalyzer()
if 'results' not in st.session_state:
    st.session_state.results = []
if 'show_results' not in st.session_state:
    st.session_state.show_results = False

# Header
st.markdown('<div class="main-header">📊 Sentiment Analysis Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Analyze social media text sentiment using VADER & spaCy</div>',
            unsafe_allow_html=True)
# st.markdown('<p style="text-align:center; font-size:1rem; color:#4b5563;">Your real-time mood radar for social media</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")

    analysis_mode = st.radio(
        "Analysis Mode",
        ["Single Text", "Batch Analysis", "Sample Data"],
        help="Choose how you want to analyze text"
    )

    st.divider()

    st.header("📖 About")
    st.markdown("""
    This dashboard uses:
    - **VADER** for sentiment analysis
    - **spaCy** for text preprocessing
    - Handles emojis, hashtags, and slang

    **Sentiment Classification:**
    - 😊 Positive: score ≥ 0.05
    - 😐 Neutral: -0.05 < score < 0.05
    - 😞 Negative: score ≤ -0.05
    """)

    st.divider()

    st.markdown("**Tools & Frameworks:**")
    st.markdown("Python • VADER • spaCy • Streamlit")
    st.markdown("**Dataset:** Sentiment140-style")

# Main content area
if analysis_mode == "Single Text":
    st.header("🔍 Single Text Analysis")

    col1, col2 = st.columns([2, 1])

    with col1:
        user_text = st.text_area(
            "Enter text to analyze:",
            height=150,
            placeholder="Type or paste social media text here... (e.g., tweets, posts, reviews)",
            help="Enter any social media text with emojis, hashtags, mentions, etc."
        )

        analyze_button = st.button("🚀 Analyze Sentiment", type="primary", use_container_width=True)

    with col2:
        st.info(
            "**Tips:**\n- Include emojis 😊\n- Use hashtags #example\n- Add mentions @user\n- Use slang (lol, omg, etc.)")

    if analyze_button and user_text.strip():
        with st.spinner("Analyzing sentiment..."):
            result = st.session_state.analyzer.analyze_sentiment(user_text)

            # Display results
            st.success("✅ Analysis Complete!")

            # Sentiment result card
            sentiment_color = {
                'Positive': '#10b981',
                'Negative': '#ef4444',
                'Neutral': '#6b7280'
            }

            st.markdown(f"""
                <div style="background: linear-gradient(135deg, {sentiment_color[result['sentiment']]}15 0%, {sentiment_color[result['sentiment']]}05 100%); 
                     padding: 2rem; border-radius: 1rem; border: 2px solid {sentiment_color[result['sentiment']]}; margin: 1rem 0;">
                    <h2 style="color: {sentiment_color[result['sentiment']]}; margin: 0;">
                        {result['emoji']} {result['sentiment']} Sentiment
                    </h2>
                    <p style="font-size: 1.5rem; margin: 0.5rem 0; color: #1f2937;">
                        Compound Score: <strong>{result['compound_score']}</strong>
                    </p>
                    <p style="color: #6b7280; margin: 0;">
                        Confidence: {result['confidence']}
                    </p>
                </div>
            """, unsafe_allow_html=True)

            # Detailed scores
            st.subheader("📈 Detailed Scores")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Positive",
                    f"{result['positive_score']:.4f}",
                    delta=None,
                    help="Proportion of positive sentiment"
                )

            with col2:
                st.metric(
                    "Negative",
                    f"{result['negative_score']:.4f}",
                    delta=None,
                    help="Proportion of negative sentiment"
                )

            with col3:
                st.metric(
                    "Neutral",
                    f"{result['neutral_score']:.4f}",
                    delta=None,
                    help="Proportion of neutral sentiment"
                )

            # Show processed text
            with st.expander("🔧 View Processed Text"):
                st.text(f"Original: {result['original_text']}")
                st.text(f"Processed: {result['processed_text']}")

elif analysis_mode == "Batch Analysis":
    st.header("📦 Batch Text Analysis")

    tab1, tab2 = st.tabs(["📝 Manual Input", "📁 File Upload"])

    with tab1:
        st.markdown("Enter multiple texts (one per line):")
        batch_text = st.text_area(
            "Texts to analyze:",
            height=300,
            placeholder="Enter each text on a new line...\nExample:\nI love this product! 😍\nTerrible service 😡\nIt's okay, nothing special",
            label_visibility="collapsed"
        )

        analyze_batch_button = st.button("🚀 Analyze All", type="primary", use_container_width=True)

        if analyze_batch_button and batch_text.strip():
            texts = [line.strip() for line in batch_text.split('\n') if line.strip()]

            if texts:
                with st.spinner(f"Analyzing {len(texts)} texts..."):
                    results = st.session_state.analyzer.batch_analyze(texts)
                    st.session_state.results = results
                    st.session_state.show_results = True

    with tab2:
        st.markdown("Upload a CSV, JSON, JSONL, or TXT file containing texts to analyze")
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['csv', 'json', 'jsonl', 'txt'],
            help=(
                "Structured files: supports text, content, tweet, Tweet Text, "
                "tweetText, reply_text, and full_text columns\n"
                "TXT: one text per line"
            )
        )

        if uploaded_file:
            texts = parse_uploaded_file(uploaded_file)

            if texts:
                st.success(f"✅ Loaded {len(texts)} texts from file")

                # Show preview
                with st.expander("👀 Preview texts"):
                    for i, text in enumerate(texts[:5], 1):
                        st.text(f"{i}. {text[:100]}...")
                    if len(texts) > 5:
                        st.text(f"... and {len(texts) - 5} more")

                analyze_file_button = st.button("🚀 Analyze File", type="primary", use_container_width=True)

                if analyze_file_button:
                    with st.spinner(f"Analyzing {len(texts)} texts..."):
                        results = st.session_state.analyzer.batch_analyze(texts)
                        st.session_state.results = results
                        st.session_state.show_results = True
            else:
                st.error("❌ Could not parse file. Please check the format.")

else:  # Sample Data
    st.header("🎯 Sample Data Analysis")

    st.markdown("""
    Analyze pre-loaded sample social media posts to see the dashboard in action.
    The sample dataset includes 50 posts from Twitter, Facebook, and Instagram with various sentiments.
    """)

    sample_df = get_sample_data()

    col1, col2 = st.columns([3, 1])

    with col1:
        st.dataframe(
            sample_df.head(10),
            use_container_width=True,
            height=300
        )
        st.caption(f"Showing 10 of {len(sample_df)} sample posts")

    with col2:
        st.metric("Total Posts", len(sample_df))
        st.metric("Sources", sample_df['source'].nunique())

    analyze_sample_button = st.button("🚀 Analyze Sample Data", type="primary", use_container_width=True)

    if analyze_sample_button:
        with st.spinner("Analyzing sample data..."):
            texts = sample_df['text'].tolist()
            results = st.session_state.analyzer.batch_analyze(texts)
            st.session_state.results = results
            st.session_state.show_results = True

# Display results for batch analysis
if st.session_state.show_results and st.session_state.results:
    st.divider()
    st.header("📊 Analysis Results")

    # Calculate statistics
    stats = st.session_state.analyzer.get_statistics(st.session_state.results)

    # Summary metrics
    st.subheader("📈 Summary Statistics")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Analyzed",
            stats['total_analyzed'],
            help="Total number of texts analyzed"
        )

    with col2:
        st.metric(
            "😊 Positive",
            f"{stats['positive_count']} ({stats['positive_percentage']}%)",
            help="Number and percentage of positive sentiments"
        )

    with col3:
        st.metric(
            "😞 Negative",
            f"{stats['negative_count']} ({stats['negative_percentage']}%)",
            help="Number and percentage of negative sentiments"
        )

    with col4:
        st.metric(
            "😐 Neutral",
            f"{stats['neutral_count']} ({stats['neutral_percentage']}%)",
            help="Number and percentage of neutral sentiments"
        )

    # Visualizations
    st.subheader("📊 Visualizations")

    tab1, tab2, tab3, tab4 = st.tabs(["Distribution", "Scores", "Word Clouds", "Confidence"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            fig_pie = create_sentiment_pie_chart(stats)
            st.plotly_chart(fig_pie, use_container_width=True)
        with col2:
            fig_dist = create_score_distribution_chart(st.session_state.results)
            st.plotly_chart(fig_dist, use_container_width=True)

    with tab2:
        fig_bar = create_sentiment_bar_chart(st.session_state.results)
        st.plotly_chart(fig_bar, use_container_width=True)

        if len(st.session_state.results) > 20:
            st.info(f"ℹ️ Showing first 20 of {len(st.session_state.results)} results for readability")

    with tab3:
        # Separate texts by sentiment
        positive_texts = [r['processed_text'] for r in st.session_state.results if r['sentiment'] == 'Positive']
        negative_texts = [r['processed_text'] for r in st.session_state.results if r['sentiment'] == 'Negative']
        neutral_texts = [r['processed_text'] for r in st.session_state.results if r['sentiment'] == 'Neutral']

        col1, col2, col3 = st.columns(3)

        with col1:
            if positive_texts:
                st.markdown("**😊 Positive Words**")
                fig_wc_pos = create_wordcloud(positive_texts, 'Positive')
                st.pyplot(fig_wc_pos)

        with col2:
            if negative_texts:
                st.markdown("**😞 Negative Words**")
                fig_wc_neg = create_wordcloud(negative_texts, 'Negative')
                st.pyplot(fig_wc_neg)

        with col3:
            if neutral_texts:
                st.markdown("**😐 Neutral Words**")
                fig_wc_neu = create_wordcloud(neutral_texts, 'Neutral')
                st.pyplot(fig_wc_neu)

    with tab4:
        fig_conf = create_confidence_distribution(st.session_state.results)
        st.plotly_chart(fig_conf, use_container_width=True)

    # Detailed results table
    st.subheader("📋 Detailed Results")

    results_df = create_results_dataframe(st.session_state.results)

    # Add filters
    col1, col2 = st.columns([1, 3])
    with col1:
        filter_sentiment = st.multiselect(
            "Filter by sentiment:",
            options=['Positive', 'Negative', 'Neutral'],
            default=['Positive', 'Negative', 'Neutral']
        )

    # Apply filter
    filtered_df = results_df[results_df['sentiment'].isin(filter_sentiment)]

    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=400
    )

    # Export functionality
    st.subheader("💾 Export Results")

    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        csv_data = export_to_csv(filtered_df)
        st.download_button(
            label="📥 Download CSV",
            data=csv_data,
            file_name="sentiment_analysis_results.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:
        if st.button("🔄 Clear Results", use_container_width=True):
            st.session_state.results = []
            st.session_state.show_results = False
            st.rerun()

# Footer
st.divider()
st.markdown("""
    <div style="text-align: center; color: #6b7280; padding: 2rem 0;">
        <p><strong>Sentiment Analysis Dashboard</strong></p>
        <p>Built with Python • VADER • spaCy • Streamlit</p>
        <p style="font-size: 0.9rem;">Practical Use Cases: Brand Monitoring • Political Campaign Analysis • Social Listening Tools</p>
    </div>
""", unsafe_allow_html=True)
