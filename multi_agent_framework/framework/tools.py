import functools
from typing import Callable, Dict, Any, List

class ToolRegistry:
    """
    Standardized Registry to expose python functions as LLM tools.
    Integrates with LangChain/LangGraph and handles input parameter schema generation.
    """
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}

    def register(self, name: str, description: str):
        """Decorator to register a new tool."""
        def decorator(func: Callable):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                return func(*args, **kwargs)
            
            # Store tool properties
            self.tools[name] = {
                "func": func,
                "name": name,
                "description": description,
                "schema": getattr(func, "__annotations__", {})
            }
            return wrapper
        return decorator

    def get_tool_list(self) -> List[Dict[str, Any]]:
        """Returns list of metadata descriptions of tools for LLM binding."""
        return [
            {
                "name": val["name"],
                "description": val["description"],
                "parameters": {
                    "type": "object",
                    "properties": {k: {"type": str(v.__name__)} for k, v in val["schema"].items() if k != "return"}
                }
            }
            for val in self.tools.values()
        ]

    def execute(self, name: str, **kwargs) -> Any:
        """Executes a registered tool by name with arguments."""
        if name not in self.tools:
            raise KeyError(f"Tool '{name}' is not registered.")
        return self.tools[name]["func"](**kwargs)

# Global Registry Instance
registry = ToolRegistry()

# Example Registered Tools
@registry.register(
    name="retrieve_customer_profile",
    description="Fetch CRM profile information for a customer using their identifier."
)
def retrieve_customer_profile(customer_id: str) -> Dict[str, Any]:
    # Mocking Enterprise API response
    return {
        "customer_id": customer_id,
        "name": "Jane Doe",
        "segment": "VIP",
        "kyc_status": "APPROVED",
        "risk_level": "LOW"
    }

@registry.register(
    name="get_watchlist_status",
    description="Check if a client name exists on global sanction and PEP watchlists."
)
def get_watchlist_status(name: str) -> Dict[str, Any]:
    # Mocking Watchlist lookup
    sanctioned = name.upper() in ["BAD ACTOR LLC", "MALICIOUS GROUP"]
    return {
        "queried_name": name,
        "on_watchlist": sanctioned,
        "source": "OFAC / Consolidated Screening List"
    }
