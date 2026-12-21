from core.llm import generate_response
from database.memory import get_agent_history


def choose_agent(user_request):

    prompt = f"""
You are TaskPilot's Coordinator Agent.

Choose the best agent for the user's request.

Available agents:

- math_agent: calculations and arithmetic
- time_agent: current date and time
- planning_agent: organizing goals and creating plans

Return ONLY one exact agent name:

math_agent
time_agent
planning_agent

User request:
{user_request}
"""

    response = generate_response(prompt).strip().lower()

    allowed_agents = {
        "math_agent",
        "time_agent",
        "planning_agent"
    }

    if response not in allowed_agents:
        raise ValueError("Coordinator selected an invalid agent")

    return response


def run_coordinator(user_request):

    selected_agent = None

    if not isinstance(user_request, str) or not user_request.strip():
        return {
            "request": user_request,
            "selected_agent": None,
            "status": "error",
            "result": None,
            "error": "Please provide a valid request."
        }

    try:
        from agents.math_agent import run_math_request
        from agents.time_agent import run_time_agent
        from agents.planning_agent import run_planning_agent

        selected_agent = choose_agent(user_request)

        conversation_history = get_agent_history(selected_agent, limit=10)

        if selected_agent == "math_agent":
            result = run_math_request(
                user_request,
                conversation_history=conversation_history
            )

        elif selected_agent == "time_agent":
            result = run_time_agent()

        elif selected_agent == "planning_agent":
            result = run_planning_agent(
                user_request,
                conversation_history=conversation_history
            )

        return {
            "request": user_request,
            "selected_agent": selected_agent,
            "status": "success",
            "result": result,
            "error": None
        }

    except Exception as error:
        return {
            "request": user_request,
            "selected_agent": selected_agent,
            "status": "error",
            "result": None,
            "error": str(error)
        }
