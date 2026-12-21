import json
import re

from core.llm import generate_response
from core.validation import validate_tool_decision
from tools.calculator import calculate


def run_math_agent(a, operation, b):
    result = calculate(a, operation, b)

    return {
        "agent": "math_agent",
        "operation": operation,
        "result": result
    }


def get_latest_calculation_result(conversation_history):
    for item in reversed(conversation_history or []):
        try:
            saved_response = json.loads(item[1])

            if saved_response.get("status") == "success":
                result = saved_response.get("result")

                if (
                    isinstance(result, dict)
                    and result.get("agent") == "math_agent"
                ):
                    return result.get("result")

        except (ValueError, TypeError, IndexError):
            continue

    return None


def run_math_request(user_request, conversation_history=None):

    latest_result = get_latest_calculation_result(
        conversation_history
    )

    # Handle calculations that refer to a previous result.
    if latest_result is not None:
        request = user_request.lower()
        print("DEBUG latest_result:", latest_result)
        print("DEBUG request:", request)
        numbers = re.findall(r"-?\d+(?:\.\d+)?", request)

        if any(phrase in request for phrase in [
            "that result",
            "previous result",
            "last result"
        ]):
            if numbers:
                number = float(numbers[-1])

                if number.is_integer():
                    number = int(number)

                if "divid" in request:
                    return run_math_agent(latest_result, "divide", number)
                elif "multipli" in request:
                    return run_math_agent(latest_result, "multiply", number)
                elif "subtract" in request or "minus" in request:
                    return run_math_agent(latest_result, "subtract", number)
                elif "add" in request or "plus" in request:
                    return run_math_agent(latest_result, "add", number)

    prompt = f"""
You are TaskPilot's Math Agent.

Extract the two numbers and arithmetic operation.

If the user refers to "that result", use the latest previous
calculation result provided below.

Latest previous calculation result: {latest_result}

Return ONLY valid JSON with these exact keys:

a, operation, b

Allowed operations:
add, subtract, multiply, divide

Example:
{{"a": 100, "operation": "multiply", "b": 20}}

Request: {user_request}
"""

    response = generate_response(prompt).strip()

    arguments = json.loads(response)

    decision = {
        "tool_name": "calculator",
        "arguments": arguments
    }

    validate_tool_decision(decision)

    return run_math_agent(**arguments)
