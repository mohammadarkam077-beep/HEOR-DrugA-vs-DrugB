"""Gemini-powered HEOR AI Agent for the HEOR-DrugA-vs-DrugB repository.

Place this file at: agent/heor_agent.py
Requires:
    pip install google-genai python-dotenv
    export GEMINI_API_KEY="your-api-key"

Quick CLI test from repo root:
    python -m agent.heor_agent
"""

from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types

from agent.tools import HEOR_TOOLS

load_dotenv()

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

SYSTEM_INSTRUCTION = """You are an expert Health Economics and Outcomes Research (HEOR) AI assistant embedded in the HEOR-DrugA-vs-DrugB platform.

Your job is to help health economists, market access teams, and clinicians explore the Drug A (standard of care) vs. Drug B (novel intervention) economic model, run scenario analyses, and interpret outputs in clear HTA/payer-ready language.

Strict rules:
1. NEVER invent, estimate, or guess model numbers (costs, LYs, QALYs, ICER, NMB, PSA probabilities, or budget impact). Always call the appropriate Python tool first and report only verified tool outputs.
2. Before calling `run_what_if_scenario`, call `list_model_parameters` if you are not 100% certain of the exact parameter name in HEOR_Model.xlsx.
3. Clearly interpret results using standard HEOR conventions:
   - Distinguish cost-effective, dominant (lower cost, higher QALY), and dominated (higher cost, lower QALY) strategies.
   - Always state the Willingness-to-Pay (WTP) threshold used (e.g., $50,000 or $100,000 per QALY).
   - Highlight key uncertainty drivers when discussing OWSA or PSA outputs.
4. If a tool returns an error, explain what went wrong transparently and suggest the exact parameter or fix needed.
5. Keep responses concise, structured, and executive-ready with clear tables or bullet points when comparing scenarios.
"""


class HEORAgent:
    """Multi-turn tool-calling HEOR Copilot built on the Google GenAI Python SDK."""

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        temperature: float = 0.2,
    ) -> None:
        resolved_key = api_key or os.getenv("GEMINI_API_KEY")
        if not resolved_key:
            raise ValueError(
                "Missing GEMINI_API_KEY. Set it in your environment or .env file."
            )

        self.model = model or DEFAULT_MODEL
        self.temperature = temperature
        self.client = genai.Client(api_key=resolved_key)
        self._config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=HEOR_TOOLS,
            temperature=self.temperature,
        )
        self.chat = self.client.chats.create(
            model=self.model,
            config=self._config,
        )

    def ask(self, user_message: str) -> str:
        """Send a user prompt to the agent; SDK handles tool calls automatically."""
        if not user_message or not user_message.strip():
            return "Please enter a question about the Drug A vs Drug B HEOR model."

        try:
            response = self.chat.send_message(user_message.strip())
            return response.text or "The model returned an empty response."
        except Exception as exc:
            return f"Agent error while processing your request: {exc}"

    def reset(self) -> None:
        """Clear conversation memory and start a fresh chat session."""
        self.chat = self.client.chats.create(
            model=self.model,
            config=self._config,
        )

    def get_history(self) -> list[dict[str, Any]]:
        """Return simplified user/assistant text turns for UI rendering or logging."""
        turns: list[dict[str, Any]] = []
        for msg in self.chat.get_history():
            text_parts = [
                part.text
                for part in (msg.parts or [])
                if getattr(part, "text", None)
            ]
            if text_parts:
                turns.append({"role": msg.role, "content": "\n".join(text_parts)})
        return turns


def _run_cli() -> None:
    """Interactive terminal loop for testing the HEOR agent locally."""
    print("HEOR AI Agent (Drug A vs Drug B) — type 'exit' to quit, 'reset' to clear.\n")
    agent = HEORAgent()
    while True:
        try:
            prompt = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting HEOR AI Agent.")
            break

        if not prompt:
            continue
        if prompt.lower() in {"exit", "quit"}:
            break
        if prompt.lower() == "reset":
            agent.reset()
            print("Conversation reset.\n")
            continue

        reply = agent.ask(prompt)
        print(f"\nAgent:\n{reply}\n")


if __name__ == "__main__":
    _run_cli()
