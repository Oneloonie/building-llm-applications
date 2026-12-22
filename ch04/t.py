NUM_SEARCH_QUERIES = 2

# This is the input dictionary
x = {
    "assistant_type": "Tour guide assistant",
    "assistant_instructions": "You are a world-travelled AI tour guide assistant.",
    "user_question": "What can I see and do in Astorga?"
}

# This is the same logic as your lambda
new_dict = {
    "assistant_instructions": x["assistant_instructions"],
    "num_search_queries": NUM_SEARCH_QUERIES,
    "user_question": x["user_question"]
}

print("Original input x:")
print(x)

print("\nValue of x['assistant_instructions']:")
print(x["assistant_instructions"])

print("\nNew dictionary created for the next step:")
print(new_dict)