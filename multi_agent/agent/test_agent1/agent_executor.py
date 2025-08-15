from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import TaskState, TextPart, UnsupportedOperationError
from a2a.utils import new_agent_text_message
from a2a.utils.errors import ServerError
from google.adk import Runner
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.sessions import InMemorySessionService
from google.adk.tools import google_search_tool
from google.genai import types
import time
import sys
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    stream=sys.stdout,
)


# 构建Helloworld Agent
class HelloWorldAgent:
    """Hello World Agent."""

    async def invoke(self) -> str:
        time.sleep(2)
        return "Hello World from Agent1"


# 构建AgentExecutor
class HelloWorldAgentExecutor(AgentExecutor):
    """Test AgentProxy Implementation."""

    # 初始化引用Agent
    def __init__(self):
        self.agent = HelloWorldAgent()

    # 定义Execute执行函数和Cancel函数

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        if self.agent is None:
            self._init_agent()

        query = context.get_user_input()

        updater = TaskUpdater(event_queue, context.task_id, context.context_id)

        if not context.current_task:
            await updater.submit()

        await updater.start_work()

        result = await self.agent.invoke()  # 调用agent.invoke函数
        result = context.get_user_input() + ":" + result

        text_parts = [TextPart(text=result)]

        await updater.add_artifact(
            text_parts,
            name="result",
        )

        await updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise Exception("cancel not supported")
