"""
Example tools for your ADK agent.

Updated for google-adk v1.24+ with latest patterns:
- Functions are automatically wrapped as FunctionTool (no manual wrapping needed)
- Use proper docstrings with Args section for parameter descriptions
- Use ToolContext for inter-tool communication via session state
- Return dictionaries with status indicators for better LLM understanding
"""

from typing import Optional


# =============================================================================
# Simple Function Tools
# =============================================================================
# In ADK v1.24+, just define functions and pass them directly to Agent(tools=[...])
# The framework automatically wraps them as FunctionTool instances.


def calculate_sum(a: float, b: float) -> dict:
    """Add two numbers together.

    Args:
        a: First number to add
        b: Second number to add

    Returns:
        Dictionary with status and the sum result
    """
    result = a + b
    return {
        "status": "success",
        "operation": "addition",
        "a": a,
        "b": b,
        "result": result,
    }


def calculate_product(a: float, b: float) -> dict:
    """Multiply two numbers together.

    Args:
        a: First number to multiply
        b: Second number to multiply

    Returns:
        Dictionary with status and the product result
    """
    result = a * b
    return {
        "status": "success",
        "operation": "multiplication",
        "a": a,
        "b": b,
        "result": result,
    }


# =============================================================================
# Async Tools (for I/O operations)
# =============================================================================


async def fetch_data(query: str, limit: int = 10) -> dict:
    """Fetch data based on a search query.

    Use async functions for operations that involve I/O:
    - API calls
    - Database queries
    - File operations

    Args:
        query: Search query string
        limit: Maximum number of results to return (default: 10)

    Returns:
        Dictionary with search results and metadata
    """
    # TODO: Replace with actual API call
    # Example:
    # async with httpx.AsyncClient() as client:
    #     response = await client.get(f"https://api.example.com/search?q={query}&limit={limit}")
    #     return response.json()

    # Mock implementation for demonstration
    results = [f"Result {i + 1} for '{query}'" for i in range(min(limit, 10))]

    return {
        "status": "success",
        "query": query,
        "results": results,
        "count": len(results),
        "total_available": 100,  # Mock total
    }


async def fetch_weather(city: str, units: str = "celsius") -> dict:
    """Get current weather for a city.

    Args:
        city: Name of the city to get weather for
        units: Temperature units - "celsius" or "fahrenheit" (default: celsius)

    Returns:
        Dictionary with weather information
    """
    # TODO: Replace with actual weather API call
    # Example with OpenWeatherMap:
    # async with httpx.AsyncClient() as client:
    #     response = await client.get(
    #         f"https://api.openweathermap.org/data/2.5/weather",
    #         params={"q": city, "appid": API_KEY, "units": "metric"}
    #     )
    #     return response.json()

    # Mock implementation
    return {
        "status": "success",
        "city": city,
        "temperature": 22 if units == "celsius" else 72,
        "units": units,
        "conditions": "partly cloudy",
        "humidity": 65,
    }


# =============================================================================
# Tools with Context (for inter-tool communication)
# =============================================================================
# Use ToolContext to access and modify session state.
# This enables tools to share data with each other.


async def store_calculation_result(
    name: str,
    value: float,
    # ToolContext is injected automatically by ADK when available
) -> dict:
    """Store a calculation result for later use.

    This demonstrates how tools can save data to session state
    for other tools or the agent to access later.

    Args:
        name: Name/key for the stored value
        value: The numeric value to store

    Returns:
        Confirmation of stored value
    """
    # Note: In actual implementation with ToolContext:
    # context.state[f"calc:{name}"] = value
    # or use temp: prefix for single-invocation data:
    # context.state[f"temp:{name}"] = value

    return {
        "status": "success",
        "message": f"Stored value '{name}' = {value}",
        "key": f"calc:{name}",
        "value": value,
    }


async def retrieve_calculation_result(name: str) -> dict:
    """Retrieve a previously stored calculation result.

    Args:
        name: Name/key of the stored value to retrieve

    Returns:
        The stored value or error if not found
    """
    # Note: In actual implementation with ToolContext:
    # value = context.state.get(f"calc:{name}")

    # Mock implementation
    return {
        "status": "success",
        "key": f"calc:{name}",
        "value": None,  # Would be actual value from state
        "message": "Use ToolContext to access actual stored values",
    }


# =============================================================================
# Stateful Class-Based Tools
# =============================================================================
# For tools that need to maintain state across calls.
# Instantiate once and use methods as tools.


class DataProcessor:
    """A stateful data processor that tracks operations.

    Use class-based tools when you need:
    - Persistent state across multiple tool calls
    - Configuration that shouldn't change between calls
    - Resource management (connections, caches, etc.)
    """

    def __init__(self, prefix: str = "processed"):
        """Initialize the processor.

        Args:
            prefix: Prefix to add to processed data
        """
        self.prefix = prefix
        self.processed_count = 0
        self.history: list[str] = []

    def process(self, data: str) -> dict:
        """Process data and track the operation.

        Args:
            data: Input data string to process

        Returns:
            Processed data with metadata
        """
        self.processed_count += 1
        result = f"{self.prefix}: {data}"
        self.history.append(data)

        return {
            "status": "success",
            "input": data,
            "output": result,
            "operation_number": self.processed_count,
        }

    def get_stats(self) -> dict:
        """Get processing statistics.

        Returns:
            Statistics about processed data
        """
        return {
            "status": "success",
            "total_processed": self.processed_count,
            "recent_items": self.history[-5:] if self.history else [],
        }


# =============================================================================
# Tool Collection Export
# =============================================================================
# Create and export tool instances for easy import into agents.


def get_example_tools() -> list:
    """Get all example tools for use in an agent.

    In ADK v1.24+, you can pass functions directly to Agent(tools=[...])
    and they'll be automatically wrapped. This function provides a
    convenient collection of example tools.

    Returns:
        List of tool functions ready to use

    Example:
        from .tools.example_tool import get_example_tools

        agent = Agent(
            name="my_agent",
            model="gemini-2.5-flash",
            tools=get_example_tools(),  # Add all example tools
        )
    """
    # Create stateful processor instance
    processor = DataProcessor(prefix="[PROCESSED]")

    return [
        # Simple sync tools
        calculate_sum,
        calculate_product,
        # Async tools
        fetch_data,
        fetch_weather,
        # Stateful tools (methods from class instance)
        processor.process,
        processor.get_stats,
        # Context-aware tools
        store_calculation_result,
        retrieve_calculation_result,
    ]


# =============================================================================
# Usage Example
# =============================================================================
#
# from .tools.example_tool import get_example_tools, calculate_sum, fetch_weather
#
# # Option 1: Use all example tools
# agent = Agent(
#     name="my_agent",
#     model="gemini-2.5-flash",
#     tools=get_example_tools(),
# )
#
# # Option 2: Select specific tools
# agent = Agent(
#     name="my_agent",
#     model="gemini-2.5-flash",
#     tools=[calculate_sum, fetch_weather],
# )
#
# # Option 3: Mix with your own tools
# def my_custom_tool(input: str) -> dict:
#     """My custom tool."""
#     return {"status": "success", "result": input.upper()}
#
# agent = Agent(
#     name="my_agent",
#     model="gemini-2.5-flash",
#     tools=[calculate_sum, my_custom_tool],
# )
