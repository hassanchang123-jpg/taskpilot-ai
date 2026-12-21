from core.llm import generate_response


def create_plan(goal):
    prompt = f"""
You are TaskPilot, an intelligent AI agent.

Your task is to understand the user's goal
and create a clear execution plan.

User's goal:
{goal}

Provide:
1. Goal summary
2. Required steps
3. Tools that may be needed
4. Expected result

Do not claim that you have executed any actions.
"""

    return generate_response(prompt)


def execute_calculation(a, operation, b):
    from tools.calculator import calculate

    result = calculate(a, operation, b)

    return {
        "tool": "calculator",
        "operation": operation,
        "result": result
    }


def use_tool(tool_name, **arguments):
    from tools.registry import execute_tool

    return execute_tool(tool_name, **arguments)


def select_tool(user_request):
    prompt = f"""
You are TaskPilot, an AI agent.

Choose the most appropriate tool for the user's request.

Available tools:

1. calculator
   Arguments: a (number), operation (add, subtract, multiply, divide), b (number)

2. datetime
   Arguments: none

Return ONLY valid JSON in this format:

{{
    "tool_name": "calculator",
    "arguments": {{
        "a": 10,
        "operation": "multiply",
        "b": 5
    }}
}}

For datetime, return:

{{
    "tool_name": "datetime",
    "arguments": {{}}
}}

User request: {user_request}
"""

    import json

    response = generate_response(prompt)
    response = response.strip()

    if response.startswith("```"):
        response = response.split("\n", 1)[1].rsplit("```", 1)[0]

    return json.loads(response)


def run_agent(user_request):
    from core.validation import validate_tool_decision

    try:
        decision = select_tool(user_request)
        validate_tool_decision(decision)

        tool_name = decision["tool_name"]
        arguments = decision["arguments"]

        result = use_tool(tool_name, **arguments)

        return {
            "request": user_request,
            "selected_tool": tool_name,
            "result": result,
            "status": "success"
        }

    except Exception as error:
        return {
            "request": user_request,
            "status": "error",
            "error": str(error)
        }
