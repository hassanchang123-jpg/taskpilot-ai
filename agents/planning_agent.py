import json
import re

from core.llm import generate_response
from database.memory import search_conversations

def extract_keywords(text):

    stop_words = {
        "the", "a", "an", "and", "or", "to",
        "for", "of", "in", "on", "with", "is",
        "are", "create", "make", "please", "my",
        "what", "which", "who", "when", "where",
        "why", "how", "did", "do", "does", "was",
        "were", "previously", "previous", "want",
        "wanted", "learn", "about", "tell", "me",
        "can", "could", "would", "should", "that",
        "this", "plan", "include", "update"
    }

    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())

    keywords = [
        word for word in words
        if word not in stop_words
    ]

    return list(dict.fromkeys(keywords))

def calculate_relevance_score(question, memory):

    question_keywords = set(extract_keywords(question))
    memory_keywords = set(extract_keywords(memory))

    if not question_keywords:
        return 0

    matching_keywords = question_keywords.intersection(
        memory_keywords
    )

    score = len(matching_keywords) / len(question_keywords)

    return round(score, 2)


def get_latest_plan(conversation_history):
    for item in reversed(conversation_history or []):
        try:
            saved = json.loads(item[1])

            if (
                saved.get("status") == "success"
                and isinstance(saved.get("result"), dict)
                and saved["result"].get("agent") == "planning_agent"
            ):
                return saved["result"].get("result", "")

        except (ValueError, TypeError, IndexError):
            continue

    return None

def is_memory_question(text):

    question = text.lower()

    memory_phrases = [
        "previously",
        "what programming language",
        "what camera did i want",
        "what did i want to buy",
        "what photography camera",
        "what language did i want",
        "what did i want to learn",
        "what did i ask",
        "what topics did i",
        "what have i learned",
        "what did we discuss"
    ]

    return any(
        phrase in question
        for phrase in memory_phrases
    )

def run_planning_agent(goal, conversation_history=None):

    previous_plan = get_latest_plan(conversation_history)

    keywords = extract_keywords(goal)

    relevant_memories = []

    for keyword in keywords:
        results = search_conversations(
            keyword,
            agent_name="planning_agent",
            limit=5
        )

        relevant_memories.extend(results)

    # Remove duplicate conversations.
    relevant_memories = list(dict.fromkeys(relevant_memories))
     # Rank memories by relevance score.

    scored_memories = []

    for item in relevant_memories:

        score = calculate_relevance_score(
            goal,
            item[0] + " " + item[1]
        )

        scored_memories.append((score, item))

    scored_memories.sort(
        key=lambda x: x[0],
        reverse=True
    )

    relevant_memories = [
        item for score, item in scored_memories
        if score > 0
    ]
    # Keep only the top 3 relevant memories.

    relevant_memories = relevant_memories[:3] 

    # Keep only successful conversations.
    successful_memories = []

    for item in relevant_memories:
        try:
            saved = json.loads(item[1])

            if saved.get("status") == "success":
                successful_memories.append(item)

        except (ValueError, TypeError, IndexError):
            continue

    # Build memory context.
    memory_context = "\\n".join(
        f"Previous request: {item[0]}\\nPrevious response: {item[1]}"
        for item in successful_memories
    )
    # Limit memory context size.

    memory_context = memory_context[:4000]
    if is_memory_question(goal):

        question_keywords = extract_keywords(goal)

        matching_memories = [
            item for item in successful_memories
            if any(
                keyword in item[0].lower()
                for keyword in question_keywords
            )
        ]

        if not matching_memories:
            return {
                "agent": "planning_agent",
                "result": "I couldn't find a relevant previous memory to answer that question."
            }

        memory_prompt = f"""
You are TaskPilot's Memory Assistant.

Answer the user's question using only the previous memories below.

Previous memories:
{memory_context}

User question:
{goal}

Instructions:
- Answer the question directly.
- Identify previously discussed topics.
- Do not create a study plan.
- Do not invent memories.
- If no relevant information exists, say so.
- Keep the answer concise.
"""

        result = generate_response(memory_prompt)

        return {
            "agent": "planning_agent",
            "result": result
        }

    prompt = f"""
You are TaskPilot's Planning Agent.

Previous plan:
{previous_plan or "No previous plan available."}

Relevant previous memories:
{memory_context or "No relevant memories found."}

User request:
{goal}

Instructions:

First, identify the user's request type.

1. MEMORY QUESTION:
- If the user asks what they previously discussed,
  wanted to learn, or requested, answer directly.
- Use relevant previous memories to answer.
- Do not generate a new study plan.
- Do not invent information.

2. UPDATE PLAN:
- If the user asks to update a previous plan,
  modify the existing plan.
- Preserve useful existing steps.
- Include every new requested topic.

3. NEW PLAN:
- If the user requests a new plan, create one.
- Include five actionable steps.
- Include top priorities and expected outcomes.

Additional requirements:
- For advanced Python, include decorators, generators,
  context managers, type hints, and asynchronous programming.
- For FastAPI, include API development, validation,
  routing, and practical projects.
- Keep responses clear and concise.

Provide:
1. Goal summary
2. Five actionable steps
3. Top priorities
4. Expected outcome
"""

    result = generate_response(prompt)

    return {
        "agent": "planning_agent",
        "result": result
    }
