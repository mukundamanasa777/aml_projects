from typing import TypedDict, Annotated, Sequence, Dict, Any
import operator

# Attempt imports for LangGraph, fallback to standard mock structure if not available
try:
    from langgraph.graph import StateGraph, END
    from langchain_core.messages import BaseMessage, HumanMessage
    LANGRAPH_AVAILABLE = True
except ImportError:
    LANGRAPH_AVAILABLE = False

# 1. State Definition
class AgentState(TypedDict):
    messages: Annotated[Sequence[Any], operator.add]
    current_node: str
    requires_approval: bool
    approved: bool
    context: Dict[str, Any]

class ReusableAgentGraph:
    def __init__(self, tools_registry):
        self.registry = tools_registry
        
    def call_model(self, state: AgentState) -> Dict[str, Any]:
        """Node: Evaluates the current state and decides the next tool call or message."""
        messages = state["messages"]
        last_message = messages[-1] if messages else ""
        
        # Simple routing logic for illustration in framework template
        # In production, this uses self.llm.bind_tools(...)
        text = str(last_message).lower()
        
        if "profile" in text:
            return {
                "messages": ["Invoking retrieve_customer_profile tool..."],
                "current_node": "call_model",
                "requires_approval": False
            }
        elif "watchlist" in text:
            # Requires human approval for sanction check escalation
            return {
                "messages": ["Escalated watchlist check. Requesting approval."],
                "current_node": "call_model",
                "requires_approval": True
            }
            
        return {
            "messages": ["Final response: Analysis complete."],
            "current_node": "call_model",
            "requires_approval": False
        }

    def execute_tools(self, state: AgentState) -> Dict[str, Any]:
        """Node: Executes tools registered in the ToolRegistry."""
        messages = state["messages"]
        last_msg = messages[-1] if messages else ""
        
        # Mocking tool output resolution
        if "profile" in str(last_msg):
            res = self.registry.execute("retrieve_customer_profile", customer_id="CUST-100")
            return {"messages": [f"Tool output: {res}"]}
        return {"messages": ["No tool execution required."]}

    def should_continue(self, state: AgentState) -> str:
        """Edge router function."""
        if state.get("requires_approval") and not state.get("approved"):
            return "pause_for_human"
        
        messages = state["messages"]
        if messages and "Tool output" in str(messages[-1]):
            return "end"
        if messages and "Final response" in str(messages[-1]):
            return "end"
            
        return "tools"

    def build_graph(self):
        """Constructs the StateGraph compilation configuration."""
        if not LANGRAPH_AVAILABLE:
            return None
            
        workflow = StateGraph(AgentState)
        
        # Add Nodes
        workflow.add_node("agent", self.call_model)
        workflow.add_node("tools", self.execute_tools)
        
        # Set Entry Point
        workflow.set_entry_point("agent")
        
        # Add Conditional Edges
        workflow.add_conditional_edges(
            "agent",
            self.should_continue,
            {
                "tools": "tools",
                "pause_for_human": END, # Pause/stop state representation
                "end": END
            }
        )
        
        # Link tools back to agent
        workflow.add_edge("tools", "agent")
        
        # Compile with checkpointer configuration (simulated MemorySaver in dev)
        return workflow.compile()
