import socket
import requests
from langchain_community.document_loaders import AsyncHtmlLoader

test_url = "https://en.wikivoyage.org/wiki/Cornwall"
host = "en.wikivoyage.org"

print("=== DNS TEST ===")
try:
    ip = socket.gethostbyname(host)
    print(f"DNS OK: {host} -> {ip}")
except Exception as e:
    print(f"DNS FAILED: {e}")

print("\n=== REQUESTS TEST ===")
try:
    r = requests.get(test_url, timeout=15)
    print(f"HTTP STATUS: {r.status_code}")
    print("CONTENT PREVIEW:")
    print(r.text[:300])
except Exception as e:
    print(f"REQUEST FAILED: {e}")

print("\n=== ASYNCHTMLLOADER TEST ===")
try:
    loader = AsyncHtmlLoader(test_url)
    docs = loader.load()
    print(f"LOADER OK: loaded {len(docs)} document(s)")
    if docs:
        print("METADATA:", docs[0].metadata)
        print("CONTENT PREVIEW:")
        print(docs[0].page_content[:300])
except Exception as e:
    print(f"LOADER FAILED: {e}")