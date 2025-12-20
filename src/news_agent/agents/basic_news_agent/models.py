"""Pydantic models for news agent output."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class NewsArticle(BaseModel):
    """A single news article."""
    
    title: str = Field(description="The title of the news article")
    url: str = Field(description="URL to the full article")
    source: str = Field(description="The news source/publisher name")
    published_date: Optional[str] = Field(default=None, description="Publication date if available")
    summary: str = Field(description="A brief summary of the article content")
    key_points: List[str] = Field(default_factory=list, description="Key points extracted from the article")
    relevance_score: float = Field(default=0.0, ge=0.0, le=1.0, description="Relevance score from 0 to 1")


class NewsTrend(BaseModel):
    """A trend identified across multiple articles."""
    
    trend_name: str = Field(description="Name/title of the trend")
    description: str = Field(description="Description of the trend")
    related_articles: List[str] = Field(default_factory=list, description="Titles of articles related to this trend")
    sentiment: str = Field(description="Overall sentiment: positive, negative, neutral, or mixed")


class NewsAnalysis(BaseModel):
    """Complete news analysis for a topic."""
    
    topic: str = Field(description="The topic that was searched")
    search_query: str = Field(description="The actual search query used")
    analysis_date: str = Field(description="Date when the analysis was performed (YYYY-MM-DD)")
    
    # Articles found
    articles: List[NewsArticle] = Field(default_factory=list, description="List of news articles found")
    total_articles_found: int = Field(default=0, description="Total number of articles found")
    
    # Analysis results
    executive_summary: str = Field(description="High-level summary of the news landscape for this topic")
    key_developments: List[str] = Field(default_factory=list, description="Key developments and breaking news")
    trends: List[NewsTrend] = Field(default_factory=list, description="Identified trends across articles")
    
    # Sentiment analysis
    overall_sentiment: str = Field(description="Overall sentiment: positive, negative, neutral, or mixed")
    sentiment_breakdown: dict = Field(
        default_factory=lambda: {"positive": 0, "negative": 0, "neutral": 0},
        description="Count of articles by sentiment"
    )
    
    # Sources analysis
    sources_analyzed: List[str] = Field(default_factory=list, description="List of unique sources analyzed")
    most_active_sources: List[str] = Field(default_factory=list, description="Most active sources on this topic")
    
    # Recommendations
    further_reading: List[str] = Field(default_factory=list, description="Recommended articles for deeper understanding")
    related_topics: List[str] = Field(default_factory=list, description="Related topics to explore")

