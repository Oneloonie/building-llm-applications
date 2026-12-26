import os

_ti_vectorstore_client = None

def build_vectorstore():
    print("Building vector store...")
    return "VECTORSTORE_BUILT"

def get_travel_info_vectorstore():
    global _ti_vectorstore_client

    if _ti_vectorstore_client is None:
        if not os.environ.get("OPENAI_API_KEY"):
            raise RuntimeError("Set the OPENAI_API_KEY env variable and re-run.")

        _ti_vectorstore_client = build_vectorstore()

    return _ti_vectorstore_client


# Case A: no API key, no cache
print("CASE A")
try:
    os.environ.pop("OPENAI_API_KEY", None)
    _ti_vectorstore_client = None
    print(get_travel_info_vectorstore())
except RuntimeError as e:
    print("Raised:", e)

print()

# Case B: API key exists, no cache
print("CASE B")
os.environ["OPENAI_API_KEY"] = "test-key"
_ti_vectorstore_client = None
print(get_travel_info_vectorstore())

print()

# Case C: cache already exists
print("CASE C")
print(get_travel_info_vectorstore())