"""
MCP Server for Quiz Agent

This module implements a proper MCP (Model Context Protocol) server
with @mcp_tool decorators for exposing quiz generation tools.

The MCP server can be used by any MCP-compatible client (Claude Desktop, etc.)
to interact with the quiz generation capabilities.
"""

from mcp.server.fastmcp import FastMCP
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import asyncio

# Initialize MCP server
mcp = FastMCP(
    name="QuizAgent",
    instructions="Quiz generation and management tools using AI"
)


# ============================================================================
# Tool Schemas (MCP-compliant)
# ============================================================================

class QuestionSchema(BaseModel):
    """Schema for a quiz question."""
    question: str = Field(..., description="The question text")
    options: List[str] = Field(..., description="List of possible answers (A, B, C, D)")
    correct_answer: int = Field(..., description="Index of the correct answer (0-3)")
    explanation: Optional[str] = Field(None, description="Explanation of why the answer is correct")


class QuizGenerationSchema(BaseModel):
    """Schema for quiz generation request."""
    topic: str = Field(..., description="The topic or subject of the quiz")
    num_questions: int = Field(..., ge=1, le=50, description="Number of questions to generate (1-50)")
    difficulty: str = Field(default="medium", description="Difficulty level: easy, medium, or hard")
    include_explanations: bool = Field(default=True, description="Whether to include explanations")


# ============================================================================
# MCP Tools (with @mcp.tool decorator)
# ============================================================================

@mcp.tool()
async def generate_quiz_questions(
    topic: str,
    num_questions: int = 5,
    difficulty: str = "medium"
) -> Dict[str, Any]:
    """
    Generate quiz questions based on a topic using AI.
    
    Args:
        topic: The subject/topic for the quiz (e.g., "Python Programming", "World History")
        num_questions: Number of questions to generate (1-50, recommended: 5-20)
        difficulty: Difficulty level - "easy", "medium", or "hard"
    
    Returns:
        Dictionary containing:
        - success: Boolean indicating if generation was successful
        - questions: List of question objects with question text, options, correct answer, and explanation
        - count: Number of questions generated
        - topic: The topic used
        - difficulty: The difficulty level used
    
    Example:
        {
            "success": true,
            "questions": [
                {
                    "question": "What is Python?",
                    "options": ["A snake", "A programming language", "A car", "A country"],
                    "correct_answer": 1,
                    "explanation": "Python is a high-level programming language"
                }
            ],
            "count": 1,
            "topic": "Python Programming",
            "difficulty": "medium"
        }
    """
    try:
        # Import here to avoid circular imports
        from app.services.mcp_tools import MCPQuizAgent
        
        # Create agent instance
        agent = MCPQuizAgent()
        
        # Generate questions using OpenAI Agents SDK
        questions = agent.generate_quiz_questions(
            topic=topic,
            num_questions=num_questions,
            difficulty=difficulty
        )
        
        # Convert to serializable format
        questions_data = [
            {
                "question": q.question,
                "options": q.options,
                "correct_answer": q.correct_answer,
                "explanation": q.explanation
            }
            for q in questions
        ]
        
        return {
            "success": True,
            "questions": questions_data,
            "count": len(questions),
            "topic": topic,
            "difficulty": difficulty
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "questions": [],
            "count": 0,
            "topic": topic,
            "difficulty": difficulty
        }


@mcp.tool()
async def generate_quiz_from_lesson(
    lesson_title: str,
    lesson_content: str,
    num_questions: int = 5,
    difficulty: str = "medium"
) -> Dict[str, Any]:
    """
    Generate quiz questions from lesson content using RAG (Retrieval-Augmented Generation).
    
    Args:
        lesson_title: The title of the lesson
        lesson_content: The lesson content to base questions on (text)
        num_questions: Number of questions to generate (1-50, recommended: 5-20)
        difficulty: Difficulty level - "easy", "medium", or "hard"
    
    Returns:
        Dictionary containing:
        - success: Boolean indicating if generation was successful
        - questions: List of question objects based on lesson content
        - count: Number of questions generated
        - lesson_title: The lesson title
        - difficulty: The difficulty level used
    
    Example:
        {
            "success": true,
            "questions": [
                {
                    "question": "What is the main topic of this lesson?",
                    "options": ["Option A", "Option B", "Option C", "Option D"],
                    "correct_answer": 0,
                    "explanation": "Based on the lesson content..."
                }
            ],
            "count": 1,
            "lesson_title": "Introduction to Python",
            "difficulty": "medium"
        }
    """
    try:
        # Import here to avoid circular imports
        from app.services.mcp_tools import MCPQuizAgent
        
        # Create agent instance
        agent = MCPQuizAgent()
        
        # Generate questions from lesson content
        questions = agent.generate_quiz_from_lesson(
            lesson_title=lesson_title,
            lesson_content=lesson_content,
            num_questions=num_questions,
            difficulty=difficulty
        )
        
        # Convert to serializable format
        questions_data = [
            {
                "question": q.question,
                "options": q.options,
                "correct_answer": q.correct_answer,
                "explanation": q.explanation
            }
            for q in questions
        ]
        
        return {
            "success": True,
            "questions": questions_data,
            "count": len(questions),
            "lesson_title": lesson_title,
            "difficulty": difficulty
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "questions": [],
            "count": 0,
            "lesson_title": lesson_title,
            "difficulty": difficulty
        }


@mcp.tool()
async def validate_quiz_questions(
    questions: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Validate quiz questions to ensure they meet quality standards.
    
    Args:
        questions: List of question objects to validate. Each object should have:
            - question: The question text
            - options: List of 4 answer options
            - correct_answer: Index of correct answer (0-3)
    
    Returns:
        Dictionary containing:
        - valid: Boolean indicating if all questions are valid
        - total_questions: Total number of questions checked
        - valid_count: Number of valid questions
        - errors: List of validation errors (if any)
        - warnings: List of warnings (if any)
    
    Example:
        {
            "valid": true,
            "total_questions": 5,
            "valid_count": 5,
            "errors": [],
            "warnings": []
        }
    """
    errors = []
    warnings = []
    valid_count = 0
    
    for idx, q in enumerate(questions):
        question_valid = True
        
        # Check required fields
        if not q.get("question"):
            errors.append(f"Question {idx + 1}: Missing question text")
            question_valid = False
        
        if not q.get("options"):
            errors.append(f"Question {idx + 1}: Missing options")
            question_valid = False
        elif len(q["options"]) != 4:
            errors.append(f"Question {idx + 1}: Must have exactly 4 options, got {len(q['options'])}")
            question_valid = False
        
        if "correct_answer" not in q:
            errors.append(f"Question {idx + 1}: Missing correct_answer")
            question_valid = False
        elif not isinstance(q["correct_answer"], int) or q["correct_answer"] < 0 or q["correct_answer"] > 3:
            errors.append(f"Question {idx + 1}: correct_answer must be an integer between 0 and 3")
            question_valid = False
        
        # Warnings
        if q.get("question") and len(q["question"]) < 10:
            warnings.append(f"Question {idx + 1}: Question text is very short")
        
        if q.get("options") and any(len(opt) < 2 for opt in q["options"]):
            warnings.append(f"Question {idx + 1}: Some options are very short")
        
        if question_valid:
            valid_count += 1
    
    return {
        "valid": len(errors) == 0,
        "total_questions": len(questions),
        "valid_count": valid_count,
        "errors": errors,
        "warnings": warnings
    }


@mcp.tool()
async def get_quiz_difficulty_levels() -> Dict[str, Any]:
    """
    Get available difficulty levels for quiz generation.
    
    Returns:
        Dictionary containing available difficulty levels with descriptions.
    
    Example:
        {
            "levels": [
                {"name": "easy", "description": "Basic knowledge questions"},
                {"name": "medium", "description": "Intermediate understanding"},
                {"name": "hard", "description": "Advanced concepts"}
            ]
        }
    """
    return {
        "levels": [
            {
                "name": "easy",
                "description": "Basic knowledge and recall questions suitable for beginners"
            },
            {
                "name": "medium",
                "description": "Intermediate questions requiring understanding of concepts"
            },
            {
                "name": "hard",
                "description": "Advanced questions testing deep understanding and application"
            }
        ],
        "default": "medium"
    }


@mcp.tool()
async def get_supported_question_types() -> Dict[str, Any]:
    """
    Get supported question types for quiz generation.
    
    Returns:
        Dictionary containing supported question types with descriptions.
    
    Example:
        {
            "types": [
                {"name": "multiple_choice", "description": "Multiple choice questions"}
            ]
        }
    """
    return {
        "types": [
            {
                "name": "multiple_choice",
                "description": "Multiple choice questions with 4 options (A, B, C, D)"
            }
        ],
        "default": "multiple_choice"
    }


# ============================================================================
# MCP Resources (optional - for exposing quiz data)
# ============================================================================

@mcp.resource("quiz://{topic}")
async def get_quiz_by_topic(topic: str) -> str:
    """
    Resource: Get quiz data for a specific topic.
    
    This resource can be used by MCP clients to retrieve quiz information.
    """
    return f"Quiz resource for topic: {topic}. Use generate_quiz_questions tool to create questions."


# ============================================================================
# MCP Prompts (optional - for common quiz generation scenarios)
# ============================================================================

@mcp.prompt()
def quick_quiz(topic: str) -> str:
    """
    Prompt: Generate a quick quiz on a topic.
    
    Args:
        topic: The topic to create a quiz about
    
    Returns:
        Prompt text for generating a quick quiz
    """
    return f"Generate a quick 5-question quiz about {topic} at medium difficulty. Include explanations for each answer."


@mcp.prompt()
def comprehensive_quiz(topic: str, num_questions: int = 20) -> str:
    """
    Prompt: Generate a comprehensive quiz on a topic.
    
    Args:
        topic: The topic to create a quiz about
        num_questions: Number of questions to generate
    
    Returns:
        Prompt text for generating a comprehensive quiz
    """
    return f"Generate a comprehensive {num_questions}-question quiz about {topic} covering various difficulty levels. Include detailed explanations."


# ============================================================================
# Server Entry Point
# ============================================================================

if __name__ == "__main__":
    # Run the MCP server
    # This can be run standalone for testing
    print("Starting Quiz Agent MCP Server...")
    print("Available tools:")
    print("  - generate_quiz_questions")
    print("  - generate_quiz_from_lesson")
    print("  - validate_quiz_questions")
    print("  - get_quiz_difficulty_levels")
    print("  - get_supported_question_types")
    print("\nAvailable prompts:")
    print("  - quick_quiz")
    print("  - comprehensive_quiz")
    print("\nAvailable resources:")
    print("  - quiz://{topic}")
    print("\nRun with: python -m mcp.server.stdio")
    
    # For development/testing
    # mcp.run()
