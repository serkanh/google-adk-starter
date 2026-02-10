"""My Agent - Main agent module.

Updated for google-adk v1.24+ with latest patterns.
"""

import logging
import os
from typing import Optional

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService, InMemorySessionService

from .settings import APP_NAME, DB_URL, DEFAULT_USER_ID

# Configure logging
logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO").upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class SessionManager:
    """Manages session persistence for the agent.

    Uses DatabaseSessionService with fallback to InMemorySessionService.
    ADK v1.23+ supports automatic session creation.
    """

    def __init__(self):
        """Initialize session service with fallback to in-memory if DB fails."""
        try:
            self.service = DatabaseSessionService(db_url=DB_URL)
            logger.info(f"Connected to database at {DB_URL}")
        except Exception as e:
            logger.warning(f"Database connection failed: {e}. Using in-memory sessions.")
            self.service = InMemorySessionService()

    async def get_or_create_session(self, user_id: str = DEFAULT_USER_ID) -> str:
        """Get existing session or create new one for the user.

        Args:
            user_id: The user identifier for session management

        Returns:
            The session ID
        """
        try:
            sessions = self.service.list_sessions(app_name=APP_NAME, user_id=user_id)

            if sessions and sessions.sessions:
                session_id = sessions.sessions[0].id
                logger.info(f"Resuming session: {session_id}")
                return session_id

            # Create new session with initial state
            new_session = self.service.create_session(
                app_name=APP_NAME,
                user_id=user_id,
                state={
                    "conversations": [],
                    "context": {},
                    "preferences": {}
                }
            )
            logger.info(f"Created new session: {new_session.id}")
            return new_session.id

        except Exception as e:
            logger.error(f"Session management error: {e}")
            raise


# Initialize session manager
session_manager = SessionManager()


def create_my_agent() -> Agent:
    """Create and configure your agent.

    Uses gemini-3-pro-preview as the default model. For other models:
    - gemini-2.5-pro-preview-03-25: More capable, higher latency
    - gemini-2.0-flash: Previous generation
    - gpt-4o: OpenAI (requires OPENAI_API_KEY)
    - claude-3-5-sonnet-20241022: Anthropic (requires ANTHROPIC_API_KEY)

    Returns:
        Configured Agent instance
    """
    return Agent(
        name="my_agent",
        # Updated to latest Gemini model (v2.5)
        model="gemini-3-pro-preview",
        description="A helpful AI assistant",  # TODO: Add your agent's description
        instruction="""You are a helpful AI assistant.

        You can help users with a variety of tasks including:
        - Answering questions
        - Providing information and explanations
        - Assisting with problem-solving
        - Having conversations on various topics

        Be helpful, accurate, and concise in your responses.
        """,
        # Tools are automatically wrapped as FunctionTool in ADK v1.24+
        # Simply pass Python functions directly:
        tools=[],  # TODO: Add your tools here (e.g., [my_function, another_function])
        sub_agents=[],  # TODO: Add specialized sub-agents here
        # Optional: Configure output schema for structured responses
        # output_schema=YourPydanticModel,
        # Optional: Store responses in session state
        # output_key="last_response",
    )


async def get_runner() -> Runner:
    """Initialize the ADK runner with session management.

    Returns:
        Configured Runner instance
    """
    logger.info("Initializing My Agent...")

    agent = create_my_agent()
    session_id = await session_manager.get_or_create_session()

    runner = Runner(
        agent=agent,
        app_name=APP_NAME,
        session_service=session_manager.service
    )

    logger.info(f"Runner initialized with session: {session_id}")
    return runner


# Expose for ADK CLI
# root_agent is required - it's the entry point for the agent
root_agent = create_my_agent()

# runner is a function reference that returns an async Runner
runner = get_runner
