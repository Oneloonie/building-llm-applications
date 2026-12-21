from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode

import llm_models
print("Using llm_models file:", llm_models.__file__)

from web_searching_openai import web_search
from web_scraping_openai import web_scrape
from llm_models import get_llm
from utilities import to_obj
from prompts import (
    ASSISTANT_SELECTION_PROMPT_TEMPLATE,
    WEB_SEARCH_PROMPT_TEMPLATE,
    SUMMARY_PROMPT_TEMPLATE,
    RESEARCH_REPORT_PROMPT_TEMPLATE,
)

NUM_SEARCH_QUERIES = 3
NUM_SEARCH_RESULTS_PER_QUERY = 3
RESULT_TEXT_MAX_CHARACTERS = 10000
MIN_RESULT_TEXT_LENGTH = 300
MAX_RESULTS_PER_DOMAIN = 2
MAX_SCRAPE_WORKERS = 5
OUTPUT_REPORT_FILE = "research_report.md"

question = "What can I see and do in the Spanish town of Astorga?"

def clean_url(url: str) -> str:
    """Remove common tracking parameters and fragments from URLs."""
    if not url:
        return url

    parsed = urlparse(url)

    allowed_params = []
    blocked_prefixes = ("utm_",)
    blocked_exact = {
        "fbclid",
        "gclid",
        "mc_cid",
        "mc_eid",
        "igshid",
        "ref",
        "source",
    }

    for key, value in parse_qsl(parsed.query, keep_blank_values=True):
        lowered = key.lower()
        if lowered in blocked_exact:
            continue
        if any(lowered.startswith(prefix) for prefix in blocked_prefixes):
            continue
        allowed_params.append((key, value))

    cleaned_query = urlencode(allowed_params, doseq=True)
    cleaned = parsed._replace(query=cleaned_query, fragment="")
    return urlunparse(cleaned)

def get_domain(url: str) -> str:
    """Extract a normalized domain name from a URL."""
    try:
        netloc = urlparse(url).netloc.lower()
        if netloc.startswith("www."):
            netloc = netloc[4:]
        return netloc
    except Exception:
        return ""

def is_useful_text(text: str) -> bool:
    """Return True if scraped text looks useful for summarization."""
    if not text:
        return False

    cleaned = text.strip()
    if len(cleaned) < MIN_RESULT_TEXT_LENGTH:
        return False

    lowered = cleaned.lower()

    blocked_markers = [
        "status code: 403",
        "403 forbidden",
        "404 not found",
        "access denied",
        "forbidden",
        "captcha",
        "enable javascript",
        "apache fop",
        "%pdf",
        "pdf-1.",
        "cloudflare",
        "please enable cookies",
        "request blocked",
        "read timed out",
    ]

    return not any(marker in lowered for marker in blocked_markers)

def safe_to_obj(text: str, label: str):
    """Safely parse LLM output into a Python object."""
    try:
        return to_obj(text)
    except Exception as e:
        raise ValueError(f"Failed to parse {label}: {e}\nRaw content:\n{text}") from e

def dedupe_and_limit_results(searches_and_result_urls):
    """
    Flatten search results, clean URLs, deduplicate them,
    and limit the number of results per domain.
    """
    flattened = []
    seen_urls = set()
    domain_counts = {}

    for qr in searches_and_result_urls:
        search_query = qr["search_query"]

        for raw_url in qr["result_urls"]:
            if not raw_url:
                continue

            cleaned_url = clean_url(raw_url)
            domain = get_domain(cleaned_url)

            if cleaned_url in seen_urls:
                continue

            if domain:
                current_count = domain_counts.get(domain, 0)
                if current_count >= MAX_RESULTS_PER_DOMAIN:
                    continue
                domain_counts[domain] = current_count + 1

            seen_urls.add(cleaned_url)
            flattened.append(
                {
                    "search_query": search_query,
                    "result_url": cleaned_url,
                    "domain": domain,
                }
            )

    return flattened

def scrape_single_result(result):
    """Scrape one URL and return a normalized result object or None."""
    try:
        scraped_text = web_scrape(url=result["result_url"])
        scraped_text = scraped_text[:RESULT_TEXT_MAX_CHARACTERS]

        if not is_useful_text(scraped_text):
            print(f"Skipping low-value or blocked page: {result['result_url']}")
            return None

        return {
            "result_text": scraped_text,
            "result_url": result["result_url"],
            "search_query": result["search_query"],
            "domain": result["domain"],
        }

    except Exception:
        print(f"Skipping timed-out or failed page: {result['result_url']}")
        return None

def save_report(report_text: str, filename: str):
    """Save the final report to a markdown file."""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report_text)

def main():
    llm = get_llm()

    # Step 1: choose assistant instructions
    assistant_selection_prompt = ASSISTANT_SELECTION_PROMPT_TEMPLATE.format(
        user_question=question
    )
    assistant_instructions_response = llm.invoke(assistant_selection_prompt)
    assistant_instructions_text = assistant_instructions_response.content.strip()

    assistant_instructions_dict = safe_to_obj(
        assistant_instructions_text,
        label="assistant instructions",
    )

    # Step 2: generate search queries
    web_search_prompt = WEB_SEARCH_PROMPT_TEMPLATE.format(
        assistant_instructions=assistant_instructions_dict["assistant_instructions"],
        num_search_queries=NUM_SEARCH_QUERIES,
        user_question=assistant_instructions_dict["user_question"],
    )
    web_search_queries_response = llm.invoke(web_search_prompt)
    web_search_queries_text = web_search_queries_response.content.replace("\n", "").strip()

    web_search_queries_list = safe_to_obj(
        web_search_queries_text,
        label="web search queries",
    )

    # Step 3: run searches
    searches_and_result_urls = []

    for wq in web_search_queries_list:
        search_query = wq["search_query"]

        try:
            result_urls = web_search(
                web_query=search_query,
                num_results=NUM_SEARCH_RESULTS_PER_QUERY,
            )
        except Exception as e:
            print(f"Search failed for query '{search_query}': {e}")
            result_urls = []

        searches_and_result_urls.append(
            {
                "search_query": search_query,
                "result_urls": result_urls,
            }
        )

    # Step 4: clean, dedupe, and limit by domain
    search_query_and_result_url_list = dedupe_and_limit_results(searches_and_result_urls)

    if not search_query_and_result_url_list:
        print("No search results found.")
        return

    # Step 5: scrape pages in parallel
    result_text_list = []

    with ThreadPoolExecutor(max_workers=MAX_SCRAPE_WORKERS) as executor:
        future_to_result = {
            executor.submit(scrape_single_result, re): re
            for re in search_query_and_result_url_list
        }

        for future in as_completed(future_to_result):
            scraped_result = future.result()
            if scraped_result is not None:
                result_text_list.append(scraped_result)

    if not result_text_list:
        print("No useful scraped content found.")
        return

    # Step 6: summarize each source
    result_text_summary_list = []

    for rt in result_text_list:
        try:
            summary_prompt = SUMMARY_PROMPT_TEMPLATE.format(
                search_result_text=rt["result_text"],
                search_query=rt["search_query"],
            )
            text_summary = llm.invoke(summary_prompt).content.strip()

            result_text_summary_list.append(
                {
                    "text_summary": text_summary,
                    "result_url": rt["result_url"],
                    "search_query": rt["search_query"],
                    "domain": rt["domain"],
                }
            )

        except Exception as e:
            print(f"Failed to summarize {rt['result_url']}: {e}")

    if not result_text_summary_list:
        print("No summaries could be generated.")
        return

    # Step 7: build merged summary text
    stringified_summary_list = [
        f'Source URL: {sr["result_url"]}\nSummary: {sr["text_summary"]}'
        for sr in result_text_summary_list
    ]

    appended_result_summaries = "\n\n".join(stringified_summary_list)

    # Step 8: generate final report
    research_report_prompt = RESEARCH_REPORT_PROMPT_TEMPLATE.format(
        research_summary=appended_result_summaries,
        user_question=question,
    )
    research_report = llm.invoke(research_report_prompt).content.strip()

    # Step 9: save report
    save_report(research_report, OUTPUT_REPORT_FILE)

    # Step 10: print outputs
    print("\n" + "=" * 80)
    print("SOURCE SUMMARIES")
    print("=" * 80)
    for item in stringified_summary_list:
        print(item)
        print("-" * 80)

    print("\n" + "=" * 80)
    print("FINAL RESEARCH REPORT")
    print("=" * 80)
    print(research_report)

    print("\n" + "=" * 80)
    print("RUN SUMMARY")
    print("=" * 80)
    print(f"Question: {question}")
    print(f"Search queries generated: {len(web_search_queries_list)}")
    print(f"Unique URLs kept: {len(search_query_and_result_url_list)}")
    print(f"Useful pages scraped: {len(result_text_list)}")
    print(f"Source summaries created: {len(result_text_summary_list)}")
    print(f"Report saved to: {OUTPUT_REPORT_FILE}")

if __name__ == "__main__":
    main()
