import os
import re
from typing import List
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def web_search(web_query: str, num_results: int) -> List[str]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set.")

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model="gpt-4.1",
        tools=[{"type": "web_search_preview"}],
        input=(
            f"Search the web for '{web_query}'. "
            f"Return only up to {num_results} source URLs relevant to the topic. "
            "Do not include explanations."
        ),
    )

    urls = re.findall(r"https?://[^\s)\]]+", response.output_text)
    unique_urls = list(dict.fromkeys(urls))
    return unique_urls[:num_results]
