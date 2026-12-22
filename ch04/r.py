NUM_SEARCH_QUERIES = 2

# Input dictionary
x = {
    "assistant_type": "Tour guide assistant",
    "assistant_instructions": "You are a world-travelled AI tour guide assistant.",
    "user_question": "What can I see and do in Astorga?"
}

# Lambda function
transform = lambda x: {
    "assistant_instructions": x["assistant_instructions"],
    "num_search_queries": NUM_SEARCH_QUERIES,
    "user_question": x["user_question"]
}

# Run the lambda
result = transform(x)

print("Input dictionary x:")
print(x)

print("\nassistant_instructions from x:")
print(x["assistant_instructions"])

print("\nResult from lambda:")
print(result)