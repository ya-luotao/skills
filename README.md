# Skills

A collection of Claude Code skills for extending capabilities.

## Available Skills

| Skill | Description |
|-------|-------------|
| **gemini-api** | Delegate tasks to Google Gemini 3 series models via REST API. Supports text generation, vision/image understanding, image generation (Nano Banana Pro), and image editing. |

## Installation

```bash
# Install a skill from this repository
claude install-skill ./gemini-api.skill

# Or install directly from the skill directory
claude install-skill ./gemini-api/
```

## Requirements

Each skill may have specific requirements:

- **gemini-api**: Requires `GEMINI_API_KEY` environment variable
