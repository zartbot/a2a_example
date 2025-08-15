from dotenv import load_dotenv

import uvicorn

from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from agent_executor import QnAAgentExecutor

load_dotenv(".env")


def main(host: str, port: int):

    skill = AgentSkill(
        id="question_answer",
        name="Q&A Agent",
        description="A helpful assistant agent that can answer questions.",
        tags=["Question-Answer"],
        examples=[
            "Who is leading 2025 F1 Standings?",
            "Where can i find an active volcano?",
        ],
    )

    agent_executor = QnAAgentExecutor()
    agent_card = AgentCard(
        name="Q&A Agent",
        description="A helpful assistant agent that can answer questions.",
        url=f"http://{host}:{port}/",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=AgentCapabilities(streaming=True),
        skills=[skill],
    )
    request_handler = DefaultRequestHandler(
        agent_executor=agent_executor, task_store=InMemoryTaskStore()
    )

    server = A2AStarletteApplication(agent_card, request_handler)
    starlette_app = server.build()
    uvicorn.run(starlette_app, host=host, port=port)


if __name__ == "__main__":
    main("127.0.0.1", 9999)
