# Build AI Chatbot with error handling

import os
import openai
from dotenv import load_dotenv

# Load .env from parent folder
# env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
# load_dotenv(dotenv_path=env_path)
load_dotenv(dotenv_path=r"H:/Mphasis/2025/windsruf_workspace/NewsGenie/.env")

openai.api_key = os.getenv("OPENAI_API_KEY")

if not openai.api_key:
    raise EnvironmentError("Missing OPENAI_API_KEY in environment variables.")

def classify_query(query):
    keywords = ['news', 'headline', 'update', 'latest']
    if any(word in query.lower() for word in keywords):
        return "news"
    return "general"

def get_news_summary(news_content):
    """
    Generate a summary of the provided news content using GPT-4.
    
    Args:
        news_content (str): The news content to be summarized
        
    Returns:
        str: Generated summary or error message
        prompt :Please summarize the following news article in 5-7 sentences:
    """
    if not news_content or not news_content.strip():
        return "Error: No news content provided for summarization."

    try:
        response = openai.ChatCompletion.create(
            model="gpt-4.1",  # or "gpt-3.5-turbo"
            messages=[
                {"role": "system", "content": "You are a helpful news assistant that provides clear and concise news summaries."},
                {"role": "user", "content": f"""
                You are a professional news summarization assistant. Your role is to provide clear, concise, and unbiased summaries of news articles and current events. 

**Guidelines:**
- Maintain objectivity and neutrality in all summaries.
- Present facts without personal opinions or bias.
- Use clear, accessible language suitable for general audiences.
- Structure summaries with key points in logical order.
- Always cite sources when available.
- Distinguish between verified facts and allegations/claims.
- Include relevant context when necessary for understanding. 
following news article :\n\n{news_content}"""}
            ],
            timeout=15
        )
        return response['choices'][0]['message']['content']
    except Exception as e:
        return f"Error generating news summary: {str(e)}"


def collectTitle(data):
    # Extract and combine all news titles
    news_titles = []

    # Handle different possible data structures
    if isinstance(data, list):
        # If data is a list of news items
        for news in data:
            if isinstance(news, dict) and 'title' in news:
                news_titles.append(news['title'])
    elif isinstance(data, dict):
        # If data is a dictionary, check for common keys that might contain news
        possible_keys = ['articles', 'news', 'items', 'results', 'data']
        for key in possible_keys:
            if key in data and isinstance(data[key], list):
                for news in data[key]:
                    if isinstance(news, dict) and 'title' in news:
                        news_titles.append(news['title'])
                break
    
    # If data itself has a title
    if 'title' in data:
        news_titles.append(data['title'])

    # Combine all titles into a single string (optional)
    combined_titles = ' | '.join(news_titles)
    return combined_titles