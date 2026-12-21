# TaskPilot AI

**A Local Multi-Agent AI Assistant Built with Python, FastAPI, and Ollama**

TaskPilot AI is a multi-agent AI automation project designed to handle different tasks through specialized AI agents.

## Features

- **Multi-Agent Architecture:** Specialized agents for different tasks.
- **Math Agent:** Performs mathematical calculations.
- **Planning Agent:** Creates structured plans and actionable steps.
- **Persistent Memory:** Stores and retrieves previous conversations using SQLite.
- **Memory Intelligence:** Retrieves relevant memories using keyword extraction and relevance scoring.
- **Context Optimization:** Limits retrieved memories to the top 3 and memory context to 4,000 characters.
- **Local LLM Integration:** Uses Ollama with Qwen 2.5.
- **FastAPI Backend:** Provides an API for interacting with the agents.

## Technology Stack

- Python
- FastAPI
- Ollama
- Qwen 2.5
- SQLite
- HTML, CSS, and JavaScript

## Project Structure

```text
taskpilot-ai/
├── agents/
│   ├── coordinator.py
│   ├── math_agent.py
│   └── planning_agent.py
├── api/
├── core/
├── database/
├── static/
├── templates/
├── tools/
└── requirements.txt
```

## Getting Started

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies using `pip install -r requirements.txt`.
4. Install Ollama and download the Qwen 2.5 model.
5. Start the FastAPI application.

## Project Goal

The goal of TaskPilot AI is to develop an intelligent, modular AI assistant capable of task execution, conversation memory, contextual understanding, and multi-agent coordination.

## Developer

Developed as part of my journey in Python, AI Engineering, and LLM development.
