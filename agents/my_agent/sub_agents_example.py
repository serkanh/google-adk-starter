"""
Example sub-agents for your agent.

This file demonstrates how to create specialized sub-agents that can be
orchestrated by your main agent for complex tasks.

Updated for google-adk v1.24+ with latest patterns:
- SequentialAgent: Execute agents one after another
- ParallelAgent: Execute agents concurrently
- LoopAgent: Execute agents in a loop until condition met
"""

from google.adk.agents import Agent, SequentialAgent, ParallelAgent, LoopAgent


def create_research_agent() -> Agent:
    """Create a sub-agent specialized in research tasks.

    Returns:
        Agent configured for research and information gathering
    """
    return Agent(
        name="researcher",
        # Model string format - ADK handles model routing automatically
        model="gemini-2.5-flash",
        description="Specializes in researching and gathering information",
        instruction="""You are a research specialist. Your role is to:
        - Find relevant information on topics
        - Analyze and summarize findings
        - Identify credible sources
        - Highlight key insights

        Be thorough but concise in your research.
        When complete, store your findings in session state using output_key.""",
        tools=[],  # Add research-specific tools here (e.g., web_search, fetch_url)
        # Store output in session state for downstream agents
        output_key="research_findings",
    )


def create_writer_agent() -> Agent:
    """Create a sub-agent specialized in writing tasks.

    Returns:
        Agent configured for content creation
    """
    return Agent(
        name="writer",
        # Can use different models per agent
        model="gemini-2.5-flash",
        description="Specializes in creating well-written content",
        instruction="""You are a professional writer. Your role is to:
        - Create clear, engaging content
        - Adapt tone and style as needed
        - Ensure proper grammar and structure
        - Make complex topics accessible

        You can access research findings via {research_findings} from session state.
        Focus on clarity and impact.""",
        tools=[],  # Add writing-specific tools here
        output_key="draft_content",
    )


def create_reviewer_agent() -> Agent:
    """Create a sub-agent specialized in reviewing and improving content.

    Returns:
        Agent configured for quality assurance and review
    """
    return Agent(
        name="reviewer",
        # Can use a lighter/faster model for review tasks
        model="gemini-2.5-flash",
        description="Reviews and improves content quality",
        instruction="""You are a content reviewer. Your role is to:
        - Check for accuracy and clarity
        - Suggest improvements
        - Ensure consistency
        - Verify completeness

        Review the content in {draft_content} from session state.
        Be constructive and specific in your feedback.

        If content meets quality standards, signal completion.
        Otherwise, provide specific improvement suggestions.""",
        tools=[],  # Add review-specific tools here
        output_key="review_feedback",
    )


# Example orchestration patterns


def create_content_workflow() -> SequentialAgent:
    """Create a sequential workflow for content creation.

    SequentialAgent executes sub_agents one after another in order.
    Each agent can access outputs from previous agents via session state.

    Returns:
        SequentialAgent orchestrating the content pipeline
    """
    return SequentialAgent(
        name="content_pipeline",
        description="Research, write, and review content in sequence",
        sub_agents=[
            create_research_agent(),
            create_writer_agent(),
            create_reviewer_agent(),
        ],
    )


def create_parallel_analysis() -> ParallelAgent:
    """Create parallel agents for multi-perspective analysis.

    ParallelAgent executes all sub_agents concurrently.
    Results are aggregated after all agents complete.

    Returns:
        ParallelAgent for concurrent multi-perspective analysis
    """
    return ParallelAgent(
        name="multi_perspective_analyzer",
        description="Analyze from multiple perspectives simultaneously",
        sub_agents=[
            Agent(
                name="technical_analyzer",
                model="gemini-2.5-flash",
                description="Analyzes technical aspects",
                instruction="Focus on technical accuracy, feasibility, and implementation details.",
                output_key="technical_analysis",
            ),
            Agent(
                name="business_analyzer",
                model="gemini-2.5-flash",
                description="Analyzes business implications",
                instruction="Focus on business value, ROI, and market implications.",
                output_key="business_analysis",
            ),
            Agent(
                name="user_experience_analyzer",
                model="gemini-2.5-flash",
                description="Analyzes user experience impact",
                instruction="Focus on usability, accessibility, and user satisfaction.",
                output_key="ux_analysis",
            ),
        ],
    )


def create_iterative_refinement() -> LoopAgent:
    """Create a loop agent for iterative content refinement.

    LoopAgent executes sub_agents in a loop until:
    - max_iterations is reached, OR
    - A sub-agent calls escalate() to signal completion

    Returns:
        LoopAgent for iterative refinement workflows
    """
    return LoopAgent(
        name="refinement_loop",
        description="Iteratively refine content until quality threshold met",
        max_iterations=3,  # Maximum refinement cycles
        sub_agents=[
            Agent(
                name="content_improver",
                model="gemini-2.5-flash",
                description="Improves content based on feedback",
                instruction="""Review the current content in {draft_content} and feedback in {review_feedback}.
                Apply improvements and update the draft.
                Store improved version in output_key.""",
                output_key="draft_content",
            ),
            Agent(
                name="quality_checker",
                model="gemini-2.5-flash",
                description="Checks if content meets quality standards",
                instruction="""Evaluate content in {draft_content} against quality criteria:
                - Clarity and readability
                - Accuracy and completeness
                - Proper structure and flow

                If quality threshold is met (score >= 8/10), call escalate() to exit loop.
                Otherwise, provide specific feedback for improvement.""",
                output_key="review_feedback",
            ),
        ],
    )


# Example of combining workflow patterns
def create_comprehensive_workflow() -> SequentialAgent:
    """Create a comprehensive content workflow combining multiple patterns.

    This demonstrates nesting workflow agents:
    1. Research phase (single agent)
    2. Multi-perspective analysis (parallel)
    3. Writing with iterative refinement (loop)

    Returns:
        SequentialAgent orchestrating a complex content pipeline
    """
    return SequentialAgent(
        name="comprehensive_content_pipeline",
        description="Full content creation pipeline with analysis and refinement",
        sub_agents=[
            create_research_agent(),
            create_parallel_analysis(),
            create_iterative_refinement(),
        ],
    )


# Example of using sub-agents in your main agent:
#
# from .sub_agents_example import (
#     create_research_agent,
#     create_writer_agent,
#     create_content_workflow,
# )
#
# def create_my_agent() -> Agent:
#     return Agent(
#         name="coordinator",
#         model="gemini-2.5-flash",
#         description="Coordinates specialized sub-agents for complex tasks",
#         instruction="""You coordinate different specialists to complete complex tasks.
#         Use the appropriate sub-agent or workflow based on the task:
#         - For research tasks, delegate to the researcher
#         - For content creation, use the content_pipeline workflow
#         - For multi-perspective analysis, use parallel analyzers""",
#         sub_agents=[
#             create_research_agent(),
#             create_writer_agent(),
#             create_content_workflow(),
#         ],
#     )
