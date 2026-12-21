from tools.calculator import calculate
from tools.datetime_tool import get_current_datetime


TOOLS = {
    "calculator": calculate,
    "datetime": get_current_datetime
}


def get_available_tools():
    return list(TOOLS.keys())


def execute_tool(tool_name, **arguments):
    if tool_name not in TOOLS:
        raise ValueError(f"Unknown tool: {tool_name}")

    return TOOLS[tool_name](**arguments)
