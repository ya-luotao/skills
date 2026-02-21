# Skills

A collection of Claude Code skills for extending capabilities.

## Available Skills

| Skill | Description |
|-------|-------------|
| **claude-code-guide** | Comprehensive guide for Claude Code - covers CLI features, hooks, slash commands, MCP servers, settings, IDE integrations, and building custom agents with Claude Agent SDK. |
| **gemini-api** | Delegate tasks to Google Gemini 3/3.1 series models via REST API. Supports text generation, vision/image understanding, image generation (Nano Banana Pro), and image editing. Defaults to Gemini 3.1 Pro for text tasks. |
| **openjung-api** | Guide for integrating with the OpenJung (OEJTS) personality test API - a free, open-source alternative to MBTI. Covers fetching questions, calculating results, and retrieving statistics. |
| **claude-agent-sdk-ruby** | Guide for Ruby developers integrating with Claude Code via the claude-agent-sdk gem. Covers ClaudeAgentSDK.query, Client sessions, message handling, MCP servers, Rails patterns, and troubleshooting. |

## Installation

```bash
# Install claude-code-guide skill
npx skills add https://github.com/ya-luotao/skills --skill claude-code-guide

# Install gemini-api skill
npx skills add https://github.com/ya-luotao/skills --skill gemini-api

# Install openjung-api skill
npx skills add https://github.com/ya-luotao/skills --skill openjung-api

# Install claude-agent-sdk-ruby skill
npx skills add https://github.com/ya-luotao/skills --skill claude-agent-sdk-ruby
```

## Requirements

Each skill may have specific requirements:

- **claude-code-guide**: No additional requirements (reference documentation)
- **gemini-api**: Requires `GEMINI_API_KEY` environment variable
- **openjung-api**: No API key required (free, open-source API)
- **claude-agent-sdk-ruby**: Requires Ruby 3.2+, Node.js, and Claude Code CLI

## Notes

- **openjung-api**: Mirror of [openmbti/core](https://github.com/openmbti/core)
- **claude-agent-sdk-ruby**: Mirror of [ya-luotao/claude-agent-sdk-ruby](https://github.com/ya-luotao/claude-agent-sdk-ruby)
