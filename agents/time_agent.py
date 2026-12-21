from tools.datetime_tool import get_current_datetime


def run_time_agent():
    result = get_current_datetime()

    return {
        "agent": "time_agent",
        "result": result
    }
