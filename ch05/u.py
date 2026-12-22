from langgraph.graph import StateGraph, END
from typing import TypedDict

# Define state type
class MyState(TypedDict):
    message: str

# Define node functions
def node_a(state: MyState) -> MyState:
    print("Running node_a")
    state["message"] += " -> node_a"
    return state

def node_b(state: MyState) -> MyState:
    print("Running node_b")
    state["message"] += " -> node_b"
    return state

# Build graph
graph = StateGraph(MyState)

graph.add_node("node_a", node_a)
graph.add_node("node_b", node_b)

graph.add_edge("node_a", "node_b")
graph.add_edge("node_b", END)

# Set entry point
graph.set_entry_point("node_a")

# Compile graph
app = graph.compile()

# Initial state
initial_state = {"message": "start"}

# Run graph
result = app.invoke(initial_state)

print("\nFinal result:")
print(result)