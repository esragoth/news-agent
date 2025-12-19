# News Agent

A modern Python web application for news agent functionality.

## Features

- Modern Python project structure following PEP 517/518
- FastAPI web framework with async support
- Environment-based configuration using pydantic-settings
- Clean separation of concerns with modular architecture

## Requirements

- Python >= 3.12

## Setup

1. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure environment variables:

```bash
cp .env.example .env
# Edit .env with your configuration
```

## Usage

Run the application:

```bash
uvicorn news_agent.main:app --reload
```

The API will be available at:
- API: http://localhost:8000/api/v1
- Root: http://localhost:8000
- Health check: http://localhost:8000/health
- Interactive API docs: http://localhost:8000/docs
- Alternative API docs: http://localhost:8000/redoc

## Project Structure

```
news-agent/
├── src/
│   └── news_agent/
│       ├── __init__.py
│       ├── main.py          # FastAPI application entry point
│       ├── config.py        # Configuration/settings management
│       └── api/
│           ├── __init__.py
│           └── routes.py    # API route handlers
├── pyproject.toml           # Modern Python project configuration
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
├── .gitignore               # Git ignore patterns
└── README.md                # Project documentation
```

## Development

### Environment Variables

The application uses environment variables for configuration. See `.env.example` for available options.

Key settings:
- `APP_NAME`: Application name
- `DEBUG`: Enable debug mode (true/false)
- `HOST`: Server host address
- `PORT`: Server port number
- `API_PREFIX`: API route prefix

### Running in Development

For development with auto-reload:

```bash
uvicorn news_agent.main:app --reload --host 0.0.0.0 --port 8000
```

## License

[Add your license here]


