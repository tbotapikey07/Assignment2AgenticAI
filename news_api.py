

import requests
import os
import json
from bs4 import BeautifulSoup
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

def fetch_news_1(category):
    if not NEWS_API_KEY:
        raise EnvironmentError("Missing NEWS_API_KEY in environment variables.")

    url = f"https://newsapi.org/v2/top-headlines?country=us&category={category}&apiKey={NEWS_API_KEY}&language=en"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if "articles" not in data:
            raise ValueError("Unexpected response structure: 'articles' key not found.")
        
        return data["articles"][:5]
    
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
    except requests.exceptions.ConnectionError:
        print("Error connecting to News API.")
    except requests.exceptions.Timeout:
        print("Request to News API timed out.")
    except requests.exceptions.RequestException as err:
        print(f"An error occurred: {err}")
    except ValueError as ve:
        print(f"Value error: {ve}")
    except Exception as e:
        print(f"Unexpected error: {e}")

    return []

def fetch_news(category,inputQuery):
    if not NEWS_API_KEY:
        raise EnvironmentError("Missing NEWS_API_KEY in environment variables.")

    #url = f"https://newsapi.org/v2/top-headlines?country=us&category={category}&apiKey={NEWS_API_KEY}&language=en"
    url = "https://newsdata.io/api/1/latest?apikey=pub_c8a1ecaf2d3c463b99630b206d5f8d22&q="+inputQuery+"&language=en&category="+category+"&timezone=America/New_York"
    print(url)
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
       # print(data)
        
        # if "title" not in str(data):
        #     raise ValueError("Unexpected response structure: 'title' key not found.")
        
        combined_data = []
        
        top_5_indices = data['results'][:2]
        print(data)
        
        for index in top_5_indices:
            combined_data.append({
                "title": index["title"],
                "description": index["description"],
                "url": index["link"],
                "image_url": index["image_url"]
            })
        

# Google News search URL
        url1 = f"https://news.google.com/search?q="+inputQuery+"&hl=en-US&gl=US&ceid=US%3Aen"
        print(url1)
            
            # Fetch news
        headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        response = requests.get(url1, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract news articles
        articles = []
        combined_data_googleNews = []
        for article in soup.find_all('article', limit=5):
            #  title_elem = article.find('h3')
            link_elem = article.find_all('a')
            print(link_elem)
            
            
            if len(link_elem) >= 2:
                title = link_elem[1].text.strip()
                print(title)
                # title = link_elem['href'][2:].text.strip()
                # anchor_text = link_elem.text.strip()
                link = f"https://news.google.com{link_elem[1]['href']}"
                combined_data_googleNews.append({
                    'title': title,
                    'url': link,
                    "description": "",
                    "image_url": ""
                })

# Convert combined data to JSON format
        json_output = json.dumps(combined_data+combined_data_googleNews, indent=4)

        # print(json_output)
        return json_output
    
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
    except requests.exceptions.ConnectionError:
        print("Error connecting to News API.")
    except requests.exceptions.Timeout:
        print("Request to News API timed out.")
    except requests.exceptions.RequestException as err:
        print(f"An error occurred: {err}")
    except ValueError as ve:
        print(f"Value error: {ve}")
    except Exception as e:
        print(f"Unexpected error: {e}")

    return []


if __name__ == "__main__":
    print("NEWS_API_KEY loaded:", bool(NEWS_API_KEY))

