import os
import json
import streamlit as st
from workflow import build_newsgenie_workflow
from visualize_workflow_nx import update_active_path, reset_active_path, generate_workflow_graph
from News_summary_Call import get_news_summary, collectTitle, classify_query

# Set page config
st.set_page_config(
    page_title="NewsGenie - AI News Summarization",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        max-width: 1200px;
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 20px;
        background: #1E88E5;
        color: white;
    }
    .stTextInput>div>div>input {
        border-radius: 20px;
        padding: 10px;
    }
    .stExpander {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .stAlert {
        border-radius: 10px;
    }
    .news-card {
        background: white;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    </style>
""", unsafe_allow_html=True)

def main():
    st.title("📰 NewsGenie AI Assistant")
    st.markdown("### Your intelligent news summarization and analysis tool")
    
    # Sidebar
    with st.sidebar:
        
        
        # Add any additional sidebar controls here
        st.markdown("NewsGenie - AI News Summarization")
        st.markdown("---")
        st.markdown("### About")
        st.markdown("""
        NewsGenie uses advanced AI to:
        - Summarize news articles
        - Extract key information
        - Provide context and analysis
        """)
        st.info("Developed by: Sudhakar Govindaraj")
       

    # Initialize session state
    if "conversation_state" not in st.session_state:
        st.session_state.conversation_state = {"input": "", "history": [], "category": "technology"}

    # Main input
    with st.container():
        user_input = st.text_area(
            "What would you like to know about today's news?",
            key="user_input",
            height=100,
            placeholder="E.g., Show me the latest technology news..."
        )
        category = st.selectbox("Select a news category", ["technology", "finance", "sports", "health"])

        # col1, col2 = st.columns([1, 1])
        # with col1:
        if st.button("Get News", type="primary"):
            if user_input.strip():
                process_news_query(user_input,category)
            else:
                st.warning("Please enter a news query.")

def process_news_query(query,category):
    st.session_state.conversation_state["input"] = query
    st.session_state.conversation_state["category"] = category
    st.session_state.conversation_state["history"].append(("user", query))
    
    with st.spinner("🧠 Analyzing your request..."):
        try:
            # Reset and update workflow path
            reset_active_path()
            update_active_path('Start')
            update_active_path('Classify Query')
            
            # Process the query
            workflow = build_newsgenie_workflow()
            result = workflow.invoke({"input": query,"category": category})
            # Update visualization based on query type
            if classify_query(query) == "news":
                update_active_path('Fetch News')
            else:
                update_active_path('Handle General')
            update_active_path('End')
            
            # Display results
            
            output = result.get("output", "No output returned.")
            
            try:
                if classify_query(query) == "news":
                    st.subheader("📋 News Summary")
                    data = json.loads(output)
                    news_titles = collectTitle(data)
                    
                    with st.expander("📰 News Summary", expanded=False):
                        summary = get_news_summary(news_titles)
                        st.markdown(f"**{summary}**")
                        st.markdown("---")
                    
                    with st.expander("📖 Detailed News", expanded=False):
                        for news in data:
                            if isinstance(news, dict):
                                with st.container():
                                    st.markdown(f"### {news.get('title', 'No title')}")
                                    if news.get('description'):
                                        st.markdown(f"> {news['description']}")
                                    if news.get('url'):
                                        st.markdown(f"[Read more]({news['url']})", unsafe_allow_html=True)
                                    if news.get('image_url'):
                                        try:
                                            st.image(news['image_url'], width=300)
                                        except:
                                            pass
                                    st.markdown("---")
                else:
                    st.subheader("📋 General Info")
                    st.markdown(output)
                    
            except json.JSONDecodeError:
                st.error("Error: Could not process the news data.")
            
            # Show workflow visualization
            with st.expander("🔍 View Workflow", expanded=False):
                generate_workflow_graph()
                
        except Exception as e:
            st.error(f"❌ Something went wrong: {str(e)}")

if __name__ == "__main__":
    main()