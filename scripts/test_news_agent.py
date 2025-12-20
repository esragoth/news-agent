#!/usr/bin/env python3
"""Test script for the news agent.

This script runs the news agent with a specified topic and saves the results
to a markdown file in the output folder.
"""

import sys
import os
from pathlib import Path
from datetime import datetime
import asyncio

# Add src to path to import news_agent modules
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from dotenv import load_dotenv
load_dotenv()

from news_agent.agents.basic_news_agent import get_news_analysis

# ============================================================================
# CONFIGURATION - Edit these variables
# ============================================================================
TOPIC = "artificial intelligence dev tools"
NUM_ARTICLES = 10
# ============================================================================


def save_news_analysis_to_md(analysis, topic: str, output_dir: Path) -> str:
    """
    Save news analysis results to a markdown file.
    
    Args:
        analysis: The NewsAnalysis object containing all analysis data
        topic: The topic that was analyzed
        output_dir: Directory to save the markdown file
        
    Returns:
        str: Path to the saved markdown file
    """
    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).strip()[:50]
    safe_topic = safe_topic.replace(' ', '_')
    filename = f"news_analysis_{safe_topic}_{timestamp}.md"
    filepath = output_dir / filename
    
    # Create markdown content
    md_content = f"""# News Analysis Report

**Topic:** {analysis.topic}  
**Analysis Date:** {analysis.analysis_date}  
**Search Query:** {analysis.search_query}  
**Total Articles Found:** {analysis.total_articles_found}

---

## Executive Summary

{analysis.executive_summary}

---

## Overall Sentiment

**Sentiment:** {analysis.overall_sentiment}

**Sentiment Breakdown:**
- Positive: {analysis.sentiment_breakdown.get('positive', 0)} articles
- Negative: {analysis.sentiment_breakdown.get('negative', 0)} articles
- Neutral: {analysis.sentiment_breakdown.get('neutral', 0)} articles

---

## Key Developments

"""
    
    for i, development in enumerate(analysis.key_developments, 1):
        md_content += f"{i}. {development}\n"
    
    md_content += "\n---\n\n## News Articles\n\n"
    
    for i, article in enumerate(analysis.articles, 1):
        md_content += f"""### {i}. {article.title}

**Source:** {article.source}  
**URL:** {article.url}  
**Published Date:** {article.published_date or 'Not available'}  
**Relevance Score:** {article.relevance_score:.2f}

**Summary:**
{article.summary}

"""
        
        if article.key_points:
            md_content += "**Key Points:**\n"
            for point in article.key_points:
                md_content += f"- {point}\n"
            md_content += "\n"
        
        md_content += "---\n\n"
    
    if analysis.trends:
        md_content += "## Identified Trends\n\n"
        for i, trend in enumerate(analysis.trends, 1):
            md_content += f"""### {i}. {trend.trend_name}

**Description:** {trend.description}  
**Sentiment:** {trend.sentiment}

"""
            if trend.related_articles:
                md_content += "**Related Articles:**\n"
                for article_title in trend.related_articles:
                    md_content += f"- {article_title}\n"
                md_content += "\n"
            md_content += "---\n\n"
    
    if analysis.sources_analyzed:
        md_content += "## Sources Analyzed\n\n"
        for source in analysis.sources_analyzed:
            md_content += f"- {source}\n"
        md_content += "\n"
    
    if analysis.most_active_sources:
        md_content += "## Most Active Sources\n\n"
        for source in analysis.most_active_sources:
            md_content += f"- {source}\n"
        md_content += "\n"
    
    if analysis.further_reading:
        md_content += "## Further Reading\n\n"
        for article_title in analysis.further_reading:
            md_content += f"- {article_title}\n"
        md_content += "\n"
    
    if analysis.related_topics:
        md_content += "## Related Topics\n\n"
        for topic in analysis.related_topics:
            md_content += f"- {topic}\n"
        md_content += "\n"
    
    md_content += f"""---
*Report generated on {analysis.analysis_date}*
"""
    
    # Write to file
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    return str(filepath)


async def main():
    """Main function to run the news agent and save results."""
    print("=" * 70)
    print("NEWS AGENT TEST SCRIPT")
    print("=" * 70)
    print(f"Topic: {TOPIC}")
    print(f"Number of articles to analyze: {NUM_ARTICLES}")
    print("=" * 70)
    print()
    
    try:
        # Run the news agent
        print("Running news agent...")
        result = await get_news_analysis(TOPIC, num_articles=NUM_ARTICLES)
        
        print("\n" + "=" * 70)
        print("ANALYSIS COMPLETE")
        print("=" * 70)
        print(f"Topic: {result.topic}")
        print(f"Articles found: {result.total_articles_found}")
        print(f"Overall sentiment: {result.overall_sentiment}")
        print(f"Key developments: {len(result.key_developments)}")
        print()
        
        # Save to markdown
        script_dir = Path(__file__).parent
        output_dir = script_dir / "output"
        
        print("Saving results to markdown file...")
        filepath = save_news_analysis_to_md(result, TOPIC, output_dir)
        
        print("=" * 70)
        print(f"✓ Results saved to: {filepath}")
        print("=" * 70)
        
        return result
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

