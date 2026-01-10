import argparse
import uvicorn

from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)

from executor import Executor


def main():
    parser = argparse.ArgumentParser(description="Run the Riddle Participant Agent (Purple Agent).")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host to bind the server")
    parser.add_argument("--port", type=int, default=9010, help="Port to bind the server")
    parser.add_argument("--card-url", type=str, help="URL to advertise in the agent card")
    args = parser.parse_args()

    skill = AgentSkill(
        id="riddle-solver",
        name="Riddle Solver",
        description="Solves riddles using AI. Receives riddles with optional hints and provides answers using advanced language model reasoning.",
        tags=["riddle", "solver", "ai", "llm", "puzzle"],
        examples=[
            "Solve this riddle: I have cities, but no houses live there",
            "What am I? I have hands but cannot clap",
            "Answer this puzzle with hints",
        ]
    )

    agent_card = AgentCard(
        name="Riddle Participant Agent",
        description="An AI-powered riddle solving agent that receives riddles and uses OpenRouter LLM to analyze and solve them. Designed to participate in riddle assessments.",
        url=args.card_url or f"http://{args.host}:{args.port}/",
        version='1.0.0',
        default_input_modes=['text'],
        default_output_modes=['text', 'data'],
        capabilities=AgentCapabilities(streaming=True),
        skills=[skill]
    )

    request_handler = DefaultRequestHandler(
        agent_executor=Executor(),
        task_store=InMemoryTaskStore(),
    )
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    )
    uvicorn.run(server.build(), host=args.host, port=args.port)


if __name__ == '__main__':
    main()
