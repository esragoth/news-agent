"""Multi-step news agent using smolantic_ai."""

from dotenv import load_dotenv
load_dotenv()

from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path
import os
import yaml

from smolantic_ai import MultistepAgent
from pydantic_ai import Tool
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers.openrouter import OpenRouterProvider

from logger.core import get_logger
from news_agent.agents.tools.custom_tools import (
    search_google_tool,
    read_webpage_tool,
)
from news_agent.agents.basic_news_agent.models import NewsAnalysis

logger = get_logger(__name__)


def load_task_prompt(task_file: str = "basic_news_agent_task.yaml") -> Dict[str, Any]:
    """
    Load task prompt from YAML file.
    
    Args:
        task_file: Name of the YAML task file (default: basic_news_agent_task.yaml)
        
    Returns:
        Dict containing task configuration including prompt template
    """
    # Get the directory where this module is located
    current_dir = Path(__file__).parent
    # Navigate to the tasks directory
    tasks_dir = current_dir.parent / "tasks"
    task_path = tasks_dir / task_file
    
    if not task_path.exists():
        raise FileNotFoundError(
            f"Task file not found: {task_path}. "
            f"Please ensure the task file exists in the tasks directory."
        )
    
    with open(task_path, 'r', encoding='utf-8') as f:
        task_config = yaml.safe_load(f)
    
    logger.debug(f"Loaded task prompt from {task_path}")
    logger.debug(f"Task version: {task_config.get('version')}, "
                 f"Date updated: {task_config.get('date_updated')}")
    
    return task_config


# Load the task prompt configuration
_task_config = load_task_prompt()
NEWS_TASK_TEMPLATE = _task_config["prompt"]


def news_agent_step_callback(step_info, agent_info):
    """
    Callback function for tracking steps in the news agent.
    
    Args:
        step_info: Information about the current step
        agent_info: Information about the agent
    """
    step_name = agent_info.name if hasattr(agent_info, 'name') else 'News Agent'
    step_count = agent_info.current_step_count if hasattr(agent_info, 'current_step_count') else '?'
    
    # Extract tool calls if present
    tool_calls = []
    if hasattr(step_info, "tool_calls") and step_info.tool_calls:
        for tool_call in step_info.tool_calls:
            if isinstance(tool_call, dict):
                tool_calls.append(tool_call.get("name", "Unknown Tool"))
            elif hasattr(tool_call, "name"):
                tool_calls.append(tool_call.name)
    
    # Log the step
    if tool_calls:
        logger.info(f"[{step_name}] Step {step_count}: Calling tools: {', '.join(tool_calls)}")
    else:
        logger.info(f"[{step_name}] Step {step_count}: Planning/Reasoning")
    
    # Log thought if present
    if hasattr(step_info, "thought") and step_info.thought:
        thought_preview = step_info.thought[:200] + "..." if len(step_info.thought) > 200 else step_info.thought
        logger.debug(f"[{step_name}] Thought: {thought_preview}")


# Initialize OpenRouter provider and model
_openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
if not _openrouter_api_key:
    raise ValueError(
        "OPENROUTER_API_KEY environment variable is required. "
        "Please set it in your .env file or environment."
    )

# Get model ID from environment or use default
_openrouter_model_id = os.getenv("OPENROUTER_MODEL_ID", "google/gemini-3-flash-preview")

_openrouter_provider = OpenRouterProvider(api_key=_openrouter_api_key)
_openrouter_model = OpenRouterModel(_openrouter_model_id, provider=_openrouter_provider)

# Create the multi-step news agent
news_agent = MultistepAgent(
    name="News Analysis Agent",
    model=_openrouter_model,
    tools=[
        search_google_tool,
        read_webpage_tool,
    ],
    output_type=NewsAnalysis,
    max_steps=25,
    planning_interval=3,
    verbose=False,
    step_callback=news_agent_step_callback
)


async def get_news_analysis(topic: str, num_articles: int = 5) -> NewsAnalysis:
    """
    Get comprehensive news analysis for a given topic.
    
    Args:
        topic: The topic to search news for
        num_articles: Number of articles to analyze (default: 5)
        
    Returns:
        NewsAnalysis: Structured analysis of the news landscape
    """
    logger.info(f"Starting news analysis for topic: {topic}")
    logger.info("=" * 50)
    
    # Format the task with current date and topic
    today = datetime.now()
    task = NEWS_TASK_TEMPLATE.format(
        topic=topic,
        today_date=today.strftime("%Y-%m-%d"),
        current_month=today.strftime("%B"),
        current_year=today.year
    )
    
    # Add specific instructions for number of articles
    task += f"\n\nNote: Aim to analyze at least {num_articles} articles for comprehensive coverage."
    
    # Run the agent
    result = await news_agent.run(task)
    
    logger.info("=" * 50)
    logger.info(f"News analysis completed for topic: {topic}")
    logger.info(f"Found {result.total_articles_found} articles")
    logger.info(f"Overall sentiment: {result.overall_sentiment}")
    
    return result


# Tool wrapper for use in other agents
get_news_analysis_tool = Tool(
    name="get_news_analysis",
    description="Get comprehensive news analysis for a given topic. Returns structured analysis including articles found, trends, sentiment, and key developments.",
    function=get_news_analysis
)


# Convenience function to run the agent synchronously (for testing)
def run_news_analysis_sync(topic: str, num_articles: int = 5) -> NewsAnalysis:
    """
    Synchronous wrapper for get_news_analysis.
    
    Args:
        topic: The topic to search news for
        num_articles: Number of articles to analyze
        
    Returns:
        NewsAnalysis: Structured analysis results
    """
    import asyncio
    return asyncio.run(get_news_analysis(topic, num_articles))


if __name__ == "__main__":
    # Quick test
    import asyncio
    
    async def main():
        result = await get_news_analysis("artificial intelligence", num_articles=3)
        print("\n" + "=" * 60)
        print("NEWS ANALYSIS RESULTS")
        print("=" * 60)
        print(f"\nTopic: {result.topic}")
        print(f"Analysis Date: {result.analysis_date}")
        print(f"\n--- Executive Summary ---\n{result.executive_summary}")
        print(f"\n--- Key Developments ---")
        for i, dev in enumerate(result.key_developments, 1):
            print(f"  {i}. {dev}")
        print(f"\n--- Articles Found: {result.total_articles_found} ---")
        for article in result.articles[:5]:
            print(f"  • {article.title} ({article.source})")
        print(f"\n--- Overall Sentiment: {result.overall_sentiment} ---")
        print(f"Sentiment breakdown: {result.sentiment_breakdown}")
    
    asyncio.run(main())

