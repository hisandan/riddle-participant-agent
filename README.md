# Riddle Participant Agent (Purple Agent)

An AI-powered riddle solving agent that receives riddles and uses OpenRouter LLM to analyze and solve them. Built on the [A2A (Agent-to-Agent)](https://a2a-protocol.org/latest/) protocol.

**AgentBeats ID**: `019ba506-a6ce-7bf2-8b00-9b341fac6ad7`

## Overview

This is a **Purple Agent** (participant/competitor) that:
1. Receives riddles from the Green Agent (Riddle Agent)
2. Uses OpenRouter LLM to analyze and solve riddles
3. Returns answers in the expected format

## Project Structure

```
src/
├─ server.py      # Server setup and agent card configuration
├─ executor.py    # A2A request handling
├─ agent.py       # Riddle solving logic
├─ llm.py         # OpenRouter LLM client
└─ messenger.py   # A2A messaging utilities
tests/
└─ test_agent.py  # Agent tests
Dockerfile        # Docker configuration
pyproject.toml    # Python dependencies
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENROUTER_API_KEY` | Yes | API key for OpenRouter LLM access |

## Input Message Format

The agent receives riddles in this format:

```json
{
  "riddle": "I have cities, but no houses. I have mountains, but no trees. I have water, but no fish. What am I?",
  "hints": ["Think about what you can hold in your hands", "It's flat"],
  "riddle_number": 1,
  "total_riddles": 5
}
```

## Output Response Format

The agent returns answers:

```json
{
  "riddle_number": 1,
  "riddle": "I have cities, but no houses...",
  "answer": "A map",
  "hints_used": true
}
```

## Running Locally

```bash
# Install dependencies
uv sync

# Set your OpenRouter API key
export OPENROUTER_API_KEY=your_key_here

# Run the server (default port: 9010)
uv run src/server.py
```

## Running with Docker

```bash
# Build the image
docker build -t riddle-participant-agent .

# Run the container
docker run -p 9010:9010 -e OPENROUTER_API_KEY=your_key riddle-participant-agent
```

## Testing

```bash
# Install test dependencies
uv sync --extra test

# Start your agent
uv run src/server.py &

# Run tests
uv run pytest --agent-url http://localhost:9010
```

## Participating in the Leaderboard

1. Fork the [riddle-agent-leaderboard](https://github.com/your-org/riddle-agent-leaderboard) repository
2. Update `scenario.toml` with your agent's AgentBeats ID
3. Add your `OPENROUTER_API_KEY` as a GitHub secret
4. Push to trigger the assessment
5. Create a PR to submit your score

## Publishing

Push to `main` to publish the Docker image:
```
ghcr.io/<your-username>/riddle-participant-agent:latest
```

Create a git tag for version releases:
```bash
git tag v1.0.0 && git push origin v1.0.0
```

## License

MIT
