# AI Quiz Generator Setup Guide

This guide explains how to set up the real AI quiz generation using Google Gemini API with MCP (Model Context Protocol).

## Architecture Overview

The AI quiz generator follows MCP principles as outlined in the constitution:

```
User Request (Frontend)
    ↓
FastAPI Backend (/api/v1/quizzes/generate)
    ↓
Agent Service (app/services/agent_service.py)
    ↓
MCP Tools (app/services/mcp_tools.py)
    ↓
Google Gemini API
```

## Setup Instructions

### 1. Get Google Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

### 2. Configure Environment Variables

Add your API key to the `.env` file in the project root:

```env
# .env
GOOGLE_GEMINI_API_KEY=your_actual_api_key_here
```

**Example:**
```env
GOOGLE_GEMINI_API_KEY=AIzaSyA1234567890abcdefghijklmnop
```

### 3. How It Works

#### MCP Tool Flow:

1. **User Request**: Admin/Creator clicks "Generate with AI" on `/admin/generate`
2. **Backend Endpoint**: `POST /api/v1/quizzes/generate`
3. **Agent Service**: Calls MCP tool `generate_quiz_questions()`
4. **MCP Tool**: 
   - Creates structured prompt
   - Calls Google Gemini API
   - Parses JSON response
   - Validates question structure
5. **Return**: Structured quiz data with questions and options

#### MCP Principles Applied:

✅ **Structured Tool Interfaces**: `QuestionTool` schema defines exact structure
✅ **Clear Input/Output**: Typed parameters and return values
✅ **Controlled Interactions**: API calls only through defined tools
✅ **Validation**: All responses validated before use

### 4. Testing the Integration

#### Test via API:

```bash
# Start backend
uv run uvicorn app.main:app --reload

# In another terminal, test the endpoint
curl -X POST "http://localhost:8000/api/v1/quizzes/generate" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Python Programming",
    "num_questions": 5
  }'
```

#### Test via Frontend:

1. Start frontend: `pnpm dev`
2. Login as admin or creator
3. Go to `/admin/generate`
4. Enter topic: "Python Programming"
5. Select number of questions: 5
6. Click "Generate with AI"
7. Wait for real AI-generated quiz!

### 5. File Structure

```
app/
├── services/
│   ├── agent_service.py          # Main AI service (MCP-compliant)
│   ├── mcp_tools.py              # MCP tool definitions
│   └── prompt_templates.py       # Prompt templates
├── core/
│   └── config.py                 # Configuration (includes API key)
└── api/v1/routers/
    └── quizzes.py                # API endpoints
```

### 6. Customization

#### Change Difficulty Level:

In `agent_service.py`, modify the `generate_quiz()` method:

```python
questions = self.mcp_agent.generate_quiz_questions(
    topic=topic,
    num_questions=num_questions,
    difficulty="hard"  # Change to: "easy", "medium", or "hard"
)
```

#### Change Number of Options:

In `mcp_tools.py`, modify the prompt:

```python
def _create_quiz_prompt(self, topic: str, num_questions: int, difficulty: str) -> str:
    return f"""Generate {num_questions} multiple-choice questions about {topic}...
    
    For each question, provide:
    1. A clear question text
    2. Exactly 4 answer options (A, B, C, D)  # Change this number
    ...
```

#### Use Different AI Model:

In `mcp_tools.py`, change the model:

```python
self.model = genai.GenerativeModel('gemini-pro')  # Current
# OR
self.model = genai.GenerativeModel('gemini-1.5-pro')  # Newer model
```

### 7. Troubleshooting

#### Error: "GOOGLE_GEMINI_API_KEY not found"

**Solution**: Make sure your `.env` file has the correct key:
```env
GOOGLE_GEMINI_API_KEY=your_key_here
```

#### Error: "Failed to parse JSON response"

**Cause**: Gemini API returned non-JSON response
**Solution**: The MCP tool already handles this by extracting JSON from response text

#### Error: "Rate limit exceeded"

**Cause**: Too many requests to Gemini API
**Solution**: Wait a few minutes or upgrade your API plan

### 8. MCP Compliance

This implementation follows all MCP principles from the constitution:

✅ **Standardized Interface**: All AI interactions through `MCPQuizAgent`
✅ **Structured Tools**: `QuestionTool` schema for questions
✅ **Controlled Access**: API key managed through config
✅ **Tool Registry**: `MCPToolRegistry` for tool discovery
✅ **Clear Schemas**: Pydantic models for validation

### 9. Next Steps

After setup, you can:

1. Generate quizzes from any topic
2. Customize difficulty and question count
3. Extend MCP tools for other features (e.g., question validation, answer explanations)
4. Add more AI models (Anthropic, OpenAI) following the same MCP pattern

## Support

For issues or questions:
1. Check error logs in backend terminal
2. Verify API key is correct
3. Ensure `google-generativeai` package is installed
4. Check network connectivity to Google API

---

**Remember**: Never commit your `.env` file with real API keys to version control!
