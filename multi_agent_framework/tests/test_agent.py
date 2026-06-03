import pytest
from multi_agent_framework.framework.prompts import TriagerPromptContract
from multi_agent_framework.framework.tools import ToolRegistry, registry
from multi_agent_framework.framework.agent import ReusableAgentGraph, AgentState

def test_prompt_contract_format():
    variables = {"message": "Suspicious transaction detected"}
    formatted = TriagerPromptContract.format_user_prompt(variables)
    assert "Suspicious transaction detected" in formatted
    assert "Triaged" not in formatted # check prefix or general text
    
    with pytest.raises(ValueError):
        TriagerPromptContract.format_user_prompt({"wrong_key": "some value"})

def test_tool_registry():
    test_registry = ToolRegistry()
    
    @test_registry.register(name="add", description="Add two integers")
    def add(a: int, b: int) -> int:
        return a + b
        
    tool_list = test_registry.get_tool_list()
    assert len(tool_list) == 1
    assert tool_list[0]["name"] == "add"
    assert tool_list[0]["description"] == "Add two integers"
    
    res = test_registry.execute("add", a=5, b=7)
    assert res == 12

def test_agent_graph_nodes():
    graph = ReusableAgentGraph(registry)
    
    # Test call_model node with profile query
    state: AgentState = {
        "messages": ["Check profile for customer ID CUST-100"],
        "current_node": "",
        "requires_approval": False,
        "approved": False,
        "context": {}
    }
    
    res = graph.call_model(state)
    assert "retrieve_customer_profile" in res["messages"][0]
    assert res["requires_approval"] is False

    # Test call_model node with watchlist query (requires approval)
    state["messages"] = ["Check watchlist for John Doe"]
    res = graph.call_model(state)
    assert res["requires_approval"] is True

    # Test conditional routing edge logic
    # Case 1: Needs approval and hasn't been approved -> pause_for_human
    state_routing: AgentState = {
        "messages": ["Check watchlist"],
        "current_node": "agent",
        "requires_approval": True,
        "approved": False,
        "context": {}
    }
    next_step = graph.should_continue(state_routing)
    assert next_step == "pause_for_human"

    # Case 2: Approved -> tools
    state_routing["approved"] = True
    next_step = graph.should_continue(state_routing)
    assert next_step == "tools"

    # Case 3: Complete
    state_routing["messages"] = ["Final response: Analysis complete."]
    next_step = graph.should_continue(state_routing)
    assert next_step == "end"
