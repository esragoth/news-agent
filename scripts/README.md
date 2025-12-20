# Scripts Folder

This folder contains test and utility scripts for the news agent.

## test_news_agent.py

A test script that runs the news agent with a specified topic and saves the results to a markdown file.

### Usage

1. Edit the configuration variables at the top of the script:
   ```python
   TOPIC = "your topic here"
   NUM_ARTICLES = 5
   ```

2. Run the script:
   ```bash
   # From project root
   source venv/bin/activate
   PYTHONPATH=src python scripts/test_news_agent.py
   
   # Or make it executable and run directly
   chmod +x scripts/test_news_agent.py
   ./scripts/test_news_agent.py
   ```

3. Results will be saved in `scripts/output/` as a markdown file with timestamp.

### Output Format

The markdown file includes:
- Executive summary
- Overall sentiment analysis
- Key developments
- Full article details (title, source, URL, summary, key points)
- Identified trends
- Sources analyzed
- Related topics

