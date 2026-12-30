from langchain_core.messages import AIMessage


def tools_condition(state):
    latest_message = state["messages"][-1]
    tool_calls = getattr(latest_message, "tool_calls", [])

    print(f" Latest message: {latest_message}")
    print(f" Tool calls: {tool_calls}")

    if tool_calls:
        return "tools"
    return "__end__"


# The LLM asks for a tool.
tool_request = AIMessage(
    content="",
    tool_calls=[
        {
            "name": "search_travel_info",
            "args": {"query": "Cornwall"},
            "id": "call_1",
        }
    ],
)

tool_request_state = {"messages": [tool_request]}
latest_message = tool_request_state["messages"][-1]

print("Message type:", type(latest_message).__name__)
print("Latest message:", latest_message)
print("Tool calls:", latest_message.tool_calls)
print("\nStep 1: LLM asks for a tool.")
print(f"State: {tool_request_state}")
print(f"Route: {tools_condition(tool_request_state)}")

# The LLM gives a final answer.
final_answer = AIMessage(content="Cornwall is a county in the southwest of England.")

final_answer_state = {"messages": [final_answer]}
print("\nStep 2: LLM gives a final answer.")
print(f"State: {final_answer_state}")
print(f"Route: {tools_condition(final_answer_state)}")
