import requests

from core.config import OLLAMA_URL, LLM_MODEL


def generate_response(prompt, conversation_history=None):

    if conversation_history:
        history_text = "\n".join(
            [
                f"User: {item[0]}\nAssistant: {item[1]}"
                for item in conversation_history
            ]
        )

        prompt = f"""
You are TaskPilot AI, an intelligent personal assistant.

Use the conversation history to understand follow-up questions.
If the current request relates to previous messages, use that context.
Do not invent information that is not available.

Previous conversation:
{history_text}

Current request:
{prompt}
"""

    url = f"{OLLAMA_URL}/api/generate"

    payload = {
        "model": LLM_MODEL,
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(
        url,
        json=payload,
        timeout=300
    )

    response.raise_for_status()

    return response.json()["response"]
