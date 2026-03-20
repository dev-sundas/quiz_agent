"""
Test script to verify OpenAI Agents SDK integration with Gemini
"""

import asyncio
from app.services.mcp_tools import MCPQuizAgent


def test_mcp_agent():
    """Test MCP Quiz Agent initialization and quiz generation."""
    print("🧪 Testing MCP Quiz Agent with OpenAI Agents SDK...")
    
    try:
        # Initialize the agent
        print("📦 Initializing MCP Quiz Agent...")
        agent = MCPQuizAgent()
        print("✅ Agent initialized successfully")
        
        # Test quiz generation
        print("\n📝 Testing quiz generation...")
        questions = agent.generate_quiz_questions(
            topic="Python Programming",
            num_questions=3,
            difficulty="easy"
        )
        
        print(f"✅ Generated {len(questions)} questions successfully")
        
        # Display first question
        if questions:
            first_q = questions[0]
            print(f"\n📋 Sample Question:")
            print(f"   Q: {first_q.question}")
            print(f"   Options: {first_q.options}")
            print(f"   Correct: {first_q.correct_answer}")
            print(f"   Explanation: {first_q.explanation}")
        
        print("\n✅ All tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    test_mcp_agent()
