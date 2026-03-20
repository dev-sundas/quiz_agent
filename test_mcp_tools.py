"""
Test script to demonstrate MCP Tools with @mcp.tool decorator

This shows the difference between:
1. OpenAI Agents SDK pattern (what we're using in the service layer)
2. MCP SDK pattern with @mcp.tool decorators (for MCP server/clients)
"""

import asyncio


def test_mcp_server_tools():
    """Test MCP server tools with @mcp.tool decorator."""
    print("=" * 80)
    print("Testing MCP Server Tools with @mcp.tool Decorator")
    print("=" * 80)
    
    # Import the MCP server
    from app.services.mcp_server import mcp, generate_quiz_questions, validate_quiz_questions
    
    print("\n✅ MCP Server imported successfully")
    print(f"   Server name: {mcp.name}")
    
    # List available tools
    print("\n📦 Available MCP Tools:")
    tools = mcp._tool_manager.list_tools()
    for tool in tools:
        print(f"   - {tool.name}: {tool.description[:100]}...")
    
    print("\n" + "=" * 80)
    print("Key Points:")
    print("=" * 80)
    print("""
1. @mcp.tool Decorator Usage:
   - Located in: app/services/mcp_server.py
   - Tools decorated with @mcp.tool()
   - Can be called by MCP-compatible clients (Claude Desktop, etc.)
   
2. Available Tools:
   - generate_quiz_questions: Generate quiz from topic
   - generate_quiz_from_lesson: Generate quiz from lesson content (RAG)
   - validate_quiz_questions: Validate question quality
   - get_quiz_difficulty_levels: Get available difficulty levels
   - get_supported_question_types: Get supported question types
   
3. MCP Resources:
   - quiz://{topic}: Resource for quiz data
   
4. MCP Prompts:
   - quick_quiz: Quick 5-question quiz prompt
   - comprehensive_quiz: Comprehensive quiz prompt
   
5. How to Run MCP Server:
   python -m mcp.server.stdio app.services.mcp_server
   
6. MCP Client Integration:
   - Claude Desktop can connect to this server
   - Any MCP-compatible client can use these tools
   - Tools are exposed via standard MCP protocol
    """)


def test_openai_agents_pattern():
    """Test OpenAI Agents SDK pattern (current implementation)."""
    print("\n" + "=" * 80)
    print("Testing OpenAI Agents SDK Pattern (Current Implementation)")
    print("=" * 80)
    
    try:
        from app.services.mcp_tools import MCPQuizAgent
        
        print("\n✅ MCPQuizAgent imported successfully")
        print("   This uses OpenAI Agents SDK, not @mcp.tool decorator")
        
        print("\n📦 OpenAI Agents SDK Components:")
        print("   - Agent: Defines the quiz generator with instructions")
        print("   - Runner: Executes the agent asynchronously")
        print("   - OpenAIChatCompletionsModel: Wraps Gemini model")
        print("   - No @mcp.tool decorator needed")
        
        print("\n📝 Key Difference:")
        print("   - MCP SDK: Uses @mcp.tool decorator for external clients")
        print("   - OpenAI Agents SDK: Uses Agent + Runner pattern internally")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")


def show_code_examples():
    """Show code examples of both patterns."""
    print("\n" + "=" * 80)
    print("Code Examples: Both Patterns")
    print("=" * 80)
    
    print("""
┌─────────────────────────────────────────────────────────────────────────────┐
│ Pattern 1: MCP SDK with @mcp.tool Decorator                                 │
└─────────────────────────────────────────────────────────────────────────────┘

from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="QuizAgent")

@mcp.tool()
async def generate_quiz_questions(
    topic: str,
    num_questions: int = 5,
    difficulty: str = "medium"
) -> Dict[str, Any]:
    \"\"\"Generate quiz questions based on a topic.\"\"\"
    # Implementation here
    return {"success": True, "questions": [...]}

┌─────────────────────────────────────────────────────────────────────────────┐
│ Pattern 2: OpenAI Agents SDK (Current Implementation)                       │
└─────────────────────────────────────────────────────────────────────────────┘

from agents import Agent, Runner, OpenAIChatCompletionsModel
from openai import AsyncOpenAI

# Setup
client = AsyncOpenAI(api_key=API_KEY, base_url=GEMINI_URL)
model = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)

agent = Agent(
    name="QuizGenerator",
    instructions="You are an expert quiz generator...",
    model=model
)

# Usage
async def generate_quiz(topic: str):
    result = await Runner.run(agent, f"Generate quiz about {topic}")
    return result.final_output

┌─────────────────────────────────────────────────────────────────────────────┐
│ When to Use Each Pattern                                                    │
└─────────────────────────────────────────────────────────────────────────────┘

MCP SDK (@mcp.tool):
  ✅ Expose tools to external MCP clients (Claude Desktop, etc.)
  ✅ Standard protocol for AI tool interoperability
  ✅ Client-server architecture
  
OpenAI Agents SDK:
  ✅ Internal AI agent orchestration
  ✅ Complex multi-agent workflows
  ✅ Handoffs, guardrails, built-in tracing
  ✅ Direct integration with OpenAI/Gemini models

┌─────────────────────────────────────────────────────────────────────────────┐
│ Our Implementation (Hybrid Approach)                                        │
└─────────────────────────────────────────────────────────────────────────────┘

We use BOTH patterns:

1. OpenAI Agents SDK (app/services/mcp_tools.py):
   - Internal quiz generation logic
   - Uses Agent + Runner pattern
   - Follows MCP principles (structured tools, clear schemas)
   
2. MCP Server (app/services/mcp_server.py):
   - External tool exposure via @mcp.tool
   - Can be used by Claude Desktop or other MCP clients
   - Wraps the OpenAI Agents SDK implementation

This gives us the best of both worlds!
    """)


if __name__ == "__main__":
    test_mcp_server_tools()
    test_openai_agents_pattern()
    show_code_examples()
    
    print("\n" + "=" * 80)
    print("Files to Check:")
    print("=" * 80)
    print("""
1. MCP Server with @mcp.tool:
   📄 app/services/mcp_server.py
   
2. OpenAI Agents SDK Implementation:
   📄 app/services/mcp_tools.py
   
3. Service Layer (uses both):
   📄 app/services/agent_service.py
   
4. MCP SDK (Frontend - for future use):
   📄 my-app/package.json (@modelcontextprotocol/sdk)
    """)
