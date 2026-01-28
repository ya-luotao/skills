# Skills

A collection of Claude Code skills for extending capabilities.

## Available Skills

| Skill | Description |
|-------|-------------|
| **gemini-api** | Delegate tasks to Google Gemini 3 series models via REST API. Supports text generation, vision/image understanding, image generation (Nano Banana Pro), and image editing. |
| **openjung-api** | Guide for integrating with the OpenJung (OEJTS) personality test API - a free, open-source alternative to MBTI. Covers fetching questions, calculating results, and retrieving statistics. |

## Installation

```bash
# Install gemini-api skill
npx skills add https://github.com/ya-luotao/skills --skill gemini-api

# Install openjung-api skill
npx skills add https://github.com/ya-luotao/skills --skill openjung-api
```

## Requirements

Each skill may have specific requirements:

- **gemini-api**: Requires `GEMINI_API_KEY` environment variable
- **openjung-api**: No API key required (free, open-source API)

## Notes

- **openjung-api**: Mirror of [openmbti/core](https://github.com/openmbti/core)
