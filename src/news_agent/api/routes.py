"""API route handlers."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from news_agent.agents.basic_news_agent import get_news_analysis, NewsAnalysis

router = APIRouter()


class NewsRequest(BaseModel):
    """Request model for news analysis."""
    topic: str = Field(..., description="The topic to search news for", min_length=1)
    num_articles: int = Field(default=5, ge=1, le=20, description="Number of articles to analyze")


class NewsResponse(BaseModel):
    """Response wrapper for news analysis."""
    success: bool
    data: Optional[NewsAnalysis] = None
    error: Optional[str] = None


@router.get("/")
async def api_root():
    """API root endpoint."""
    return {"message": "News Agent API", "version": "0.1.0"}


@router.post("/news/analyze", response_model=NewsResponse)
async def analyze_news(request: NewsRequest):
    """
    Analyze the latest news for a given topic.
    
    This endpoint uses a multi-step AI agent to:
    1. Search for recent news articles on the topic
    2. Read and analyze the top articles
    3. Extract key information, trends, and sentiment
    4. Return a structured analysis
    
    Args:
        request: NewsRequest containing the topic and optional parameters
        
    Returns:
        NewsResponse with the analysis results
    """
    try:
        result = await get_news_analysis(
            topic=request.topic,
            num_articles=request.num_articles
        )
        return NewsResponse(success=True, data=result)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing news: {str(e)}"
        )


@router.get("/news/analyze/{topic}", response_model=NewsResponse)
async def analyze_news_get(topic: str, num_articles: int = 5):
    """
    Analyze the latest news for a given topic (GET endpoint).
    
    Args:
        topic: The topic to search news for
        num_articles: Number of articles to analyze (default: 5)
        
    Returns:
        NewsResponse with the analysis results
    """
    try:
        result = await get_news_analysis(
            topic=topic,
            num_articles=num_articles
        )
        return NewsResponse(success=True, data=result)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing news: {str(e)}"
        )
