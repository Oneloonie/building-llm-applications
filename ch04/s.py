# Sample input dictionary
x = {
    "result_url": "https://example.com/page",
    "text_summary": "Astorga has several attractions including the Episcopal Palace and Cathedral.",
    "user_question": "What can I see and do in the Spanish town of Astorga?"
}

# Same logic as in chain_4_1.py
result = {
    "summary": f"Source Url: {x['result_url']}\nSummary: {x['text_summary']}",
    "user_question": x["user_question"]
}

print("Original dictionary x:")
print(x)

print("\nFormatted summary field:")
print(result["summary"])

print("\nFinal result dictionary:")
print(result)