from web_searching_openai import web_search
from web_scraping_openai import web_scrape

urls = web_search(
    web_query="Michael Jordan achievements",
    num_results=3
)

print("URLs found:")
print(urls)

if urls:
    result = web_scrape(urls[0])
    print("\nScraped page text:\n")
    print(result[:3000])
