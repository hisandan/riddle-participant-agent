import json
import time

from a2a.server.tasks import TaskUpdater
from a2a.types import Message, TaskState, Part, TextPart, DataPart
from a2a.utils import get_message_text, new_agent_text_message

from messenger import Messenger
from llm import OpenRouterClient


class Agent:
    def __init__(self):
        self.messenger = Messenger()
        self.llm = OpenRouterClient()
        self.riddles_solved = 0
        self.correct_answers = 0

    async def run(self, message: Message, updater: TaskUpdater) -> None:
        """Purple Agent: Receives riddles and provides answers with reasoning.

        Features:
        - Rich traces showing thinking process
        - Chain-of-thought reasoning in responses
        - Confidence levels for answers
        - Strategy adaptation based on hints
        """
        input_text = get_message_text(message)
        start_time = time.time()

        # === TRACE: Received Riddle ===
        await updater.update_status(
            TaskState.working,
            new_agent_text_message("🧠 Analyzing incoming riddle...")
        )

        try:
            request = json.loads(input_text)
            riddle = request.get("riddle", input_text)
            hints = request.get("hints", [])
            category = request.get("category", "unknown")
            riddle_number = request.get("riddle_number", 1)
            total_riddles = request.get("total_riddles", 1)
            difficulty = request.get("difficulty", "medium")
        except (json.JSONDecodeError, AttributeError):
            riddle = input_text
            hints = []
            category = "unknown"
            riddle_number = 1
            total_riddles = 1
            difficulty = "medium"

        self.riddles_solved += 1

        # === TRACE: Understanding the Riddle ===
        await updater.update_status(
            TaskState.working,
            new_agent_text_message(
                f"📝 Riddle {riddle_number}/{total_riddles}\n"
                f"Category: {category}\n"
                f"Difficulty: {difficulty}\n"
                f"Hints available: {len(hints)}"
            )
        )

        # === TRACE: Thinking Process ===
        await updater.update_status(
            TaskState.working,
            new_agent_text_message(
                f"💭 Thinking...\n"
                f"Analyzing: \"{riddle[:60]}...\""
            )
        )

        try:
            # Get answer with reasoning from LLM
            answer, reasoning, confidence = await self.llm.solve_riddle_with_reasoning(
                riddle=riddle,
                hints=hints,
                category=category,
                difficulty=difficulty
            )

            solve_time = round(time.time() - start_time, 2)

            # === TRACE: Reasoning Process ===
            await updater.update_status(
                TaskState.working,
                new_agent_text_message(
                    f"🔍 My Analysis:\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"{reasoning[:150]}..."
                )
            )

            # === TRACE: Final Answer ===
            confidence_emoji = "🟢" if confidence >= 0.8 else "🟡" if confidence >= 0.5 else "🔴"
            await updater.update_status(
                TaskState.working,
                new_agent_text_message(
                    f"💡 My Answer: {answer}\n"
                    f"{confidence_emoji} Confidence: {int(confidence * 100)}%\n"
                    f"⏱️ Time: {solve_time}s"
                )
            )

            result = {
                "riddle_number": riddle_number,
                "riddle": riddle,
                "answer": answer,
                "reasoning": reasoning,
                "confidence": confidence,
                "hints_used": len(hints) > 0,
                "hints_count": len(hints),
                "category": category,
                "solve_time": solve_time,
            }

            # === ARTIFACT: Answer Details ===
            await updater.add_artifact(
                parts=[Part(root=DataPart(data=result))],
                name=f"Answer {riddle_number}",
            )

            # === ARTIFACT: Reasoning Trace ===
            await updater.add_artifact(
                parts=[Part(root=TextPart(text=f"""
Riddle Analysis for #{riddle_number}
================================

RIDDLE:
{riddle}

HINTS AVAILABLE:
{chr(10).join(f"- {h}" for h in hints) if hints else "None"}

MY REASONING:
{reasoning}

FINAL ANSWER: {answer}
CONFIDENCE: {int(confidence * 100)}%
TIME TAKEN: {solve_time}s
"""))],
                name=f"Reasoning {riddle_number}",
            )

        except Exception as e:
            solve_time = round(time.time() - start_time, 2)

            # === TRACE: Error ===
            await updater.update_status(
                TaskState.working,
                new_agent_text_message(f"⚠️ Error solving riddle: {str(e)}")
            )

            result = {
                "riddle_number": riddle_number,
                "error": str(e),
                "answer": "I couldn't solve this riddle",
                "reasoning": f"Error occurred: {str(e)}",
                "confidence": 0,
                "solve_time": solve_time,
            }

            await updater.add_artifact(
                parts=[Part(root=DataPart(data=result))],
                name=f"Error {riddle_number}",
            )
