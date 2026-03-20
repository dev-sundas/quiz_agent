"""
MCP (Model Context Protocol) Tools for Quiz Generation using OpenAI Agents SDK

This module defines the tools that the AI agent can use to interact with the quiz system.
Following MCP principles, these tools provide structured interfaces for the agent to:
- Generate quiz questions based on topics
- Validate and format quiz data
- Use OpenAI Agents SDK with Google Gemini models
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv
import asyncio

load_dotenv()


class QuestionTool(BaseModel):
    """Schema for a single quiz question."""
    question: str = Field(..., description="The question text")
    options: List[str] = Field(..., description="List of possible answers")
    correct_answer: int = Field(..., description="Index of the correct answer (0-based)")
    explanation: Optional[str] = Field(None, description="Optional explanation of the answer")


class QuizGenerationTool(BaseModel):
    """Tool for generating quiz structure."""
    topic: str = Field(..., description="The topic or subject of the quiz")
    num_questions: int = Field(..., ge=1, le=50, description="Number of questions to generate")
    difficulty: str = Field(default="medium", description="Difficulty level: easy, medium, hard")
    question_types: List[str] = Field(
        default=["multiple_choice"],
        description="Types of questions to generate"
    )


class MCPQuizAgent:
    """
    MCP-compliant agent for quiz generation using OpenAI Agents SDK with Google Gemini API.

    This agent follows Model Context Protocol principles:
    - Structured tool interfaces
    - Clear input/output schemas
    - Controlled interactions with external services
    """

    def __init__(self):
        from app.core.config import settings

        self.api_key = settings.GOOGLE_GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("GOOGLE_GEMINI_API_KEY not found in environment variables. Please add it to your .env file.")

        # Initialize OpenAI Agents SDK with Gemini
        try:
            from openai import AsyncOpenAI
            from agents import (
                Agent,
                Runner,
                OpenAIChatCompletionsModel,
                set_default_openai_api,
                set_tracing_disabled,
            )

            # Configure for non-Responses API providers (Gemini uses Chat Completions)
            set_default_openai_api("chat_completions")
            set_tracing_disabled(True)

            # Create Gemini model using OpenAI-compatible endpoint
            self.gemini_client = AsyncOpenAI(
                api_key=self.api_key,
                base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
            )

            self.model = OpenAIChatCompletionsModel(
                model="gemini-2.5-flash",
                openai_client=self.gemini_client
            )

            # Create the quiz generation agent
            self.agent = Agent(
                name="QuizGenerator",
                instructions="""You are an expert quiz generator. Your task is to create high-quality multiple-choice questions.

For each question, you must provide:
1. A clear, unambiguous question text
2. Exactly 4 answer options (A, B, C, D) that are plausible but distinct
3. The correct answer (specify which option: 0, 1, 2, or 3)
4. A brief explanation of why the answer is correct

Your responses must be in valid JSON format as specified in the tool schema.
Ensure questions test understanding, not just recall.
Cover different aspects of the topic.
Adjust difficulty based on the request.""",
                model=self.model,
            )

        except ImportError as e:
            raise ImportError(
                f"Required package not installed: {str(e)}. "
                "Install it with: uv add openai-agents"
            )

    async def generate_quiz_questions(self, topic: str, num_questions: int, difficulty: str = "medium", user_id: int = None, db: Session = None) -> List[QuestionTool]:
        """
        MCP Tool: Generate quiz questions based on topic using OpenAI Agents SDK.

        Args:
            topic: The subject/topic for the quiz
            num_questions: Number of questions to generate
            difficulty: Difficulty level (easy, medium, hard)
            user_id: Optional user ID for token tracking
            db: Optional database session for token tracking

        Returns:
            List of QuestionTool objects with structured question data
        """
        prompt = self._create_quiz_prompt(topic, num_questions, difficulty)

        try:
            print(f"🤖 Generating {num_questions} questions about '{topic}' at {difficulty} difficulty using OpenAI Agents SDK...")
            print(f"🔍 Token tracking - user_id: {user_id}, db: {db is not None}")

            # Run the agent asynchronously
            result = await self._run_agent(prompt)

            print(f"📝 Raw response received from agent")

            # Track token usage if db and user_id provided
            if db and user_id:
                print(f"✅ Calling _track_token_usage with user_id={user_id}")
                try:
                    self._track_token_usage(
                        db=db,
                        user_id=user_id,
                        result=result,
                        operation_type="generation",
                        model_name="gemini-2.0-flash",
                        context_type="quiz_generation"
                    )
                    print(f"✅ Token tracking completed successfully")
                except Exception as track_error:
                    print(f"❌ Token tracking failed: {str(track_error)}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"⚠️  Skipping token tracking - db={db is not None}, user_id={user_id}")

            # Parse the response
            questions_data = self._parse_agent_response(result.final_output)
            print(f"✅ Parsed {len(questions_data)} questions from agent response")

            # Validate and return structured questions
            questions = []
            for q_data in questions_data:
                question = QuestionTool(
                    question=q_data['question'],
                    options=q_data['options'],
                    correct_answer=q_data['correct_answer'],
                    explanation=q_data.get('explanation')
                )
                questions.append(question)

            if len(questions) == 0:
                raise Exception("AI returned empty question list. Please try again with a different topic.")

            print(f"✓ Successfully generated {len(questions)} questions")
            return questions

        except Exception as e:
            print(f"❌ Error generating questions: {str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Failed to generate questions: {str(e)}")

    async def _run_agent(self, prompt: str):
        """Run the OpenAI agent with the given prompt."""
        from agents import Runner
        
        result = await Runner.run(self.agent, prompt)
        return result

    async def generate_quiz_from_lesson(self, lesson_title: str, lesson_content: str, num_questions: int, difficulty: str = "medium", user_id: int = None, db: Session = None) -> List[QuestionTool]:
        """
        MCP Tool: Generate quiz questions from lesson content (RAG) using OpenAI Agents SDK.

        Args:
            lesson_title: The title of the lesson
            lesson_content: The lesson content to base questions on
            num_questions: Number of questions to generate
            difficulty: Difficulty level (easy, medium, hard)
            user_id: Optional user ID for token tracking
            db: Optional database session for token tracking

        Returns:
            List of QuestionTool objects with structured question data
        """
        prompt = self._create_quiz_from_lesson_prompt(lesson_title, lesson_content, num_questions, difficulty)

        try:
            print(f"🤖 Generating {num_questions} questions from lesson '{lesson_title}' at {difficulty} difficulty using OpenAI Agents SDK...")
            print(f"🔍 Token tracking - user_id: {user_id}, db: {db is not None}")

            # Run the agent asynchronously
            result = await self._run_agent(prompt)

            print(f"📝 Raw response received from agent")

            # Track token usage if db and user_id provided
            if db and user_id:
                print(f"✅ Calling _track_token_usage with user_id={user_id}")
                try:
                    self._track_token_usage(
                        db=db,
                        user_id=user_id,
                        result=result,
                        operation_type="generation",
                        model_name="gemini-2.0-flash",
                        context_type="quiz_generation_from_lesson"
                    )
                    print(f"✅ Token tracking completed successfully")
                except Exception as track_error:
                    print(f"❌ Token tracking failed: {str(track_error)}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"⚠️  Skipping token tracking - db={db is not None}, user_id={user_id}")

            # Parse the response
            questions_data = self._parse_agent_response(result.final_output)
            print(f"✅ Parsed {len(questions_data)} questions from agent response")

            # Validate and return structured questions
            questions = []
            for q_data in questions_data:
                question = QuestionTool(
                    question=q_data['question'],
                    options=q_data['options'],
                    correct_answer=q_data['correct_answer'],
                    explanation=q_data.get('explanation')
                )
                questions.append(question)

            if len(questions) == 0:
                raise Exception("AI returned empty question list. Please try again.")

            print(f"✓ Successfully generated {len(questions)} questions from lesson")
            return questions

        except Exception as e:
            print(f"❌ Error generating questions from lesson: {str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Failed to generate questions from lesson: {str(e)}")

    def _create_quiz_from_lesson_prompt(self, lesson_title: str, lesson_content: str, num_questions: int, difficulty: str) -> str:
        """Create a structured prompt for generating quiz from lesson content."""
        return f"""Generate {num_questions} multiple-choice questions based on the following lesson content.

Lesson Title: {lesson_title}

Lesson Content:
{lesson_content}

Requirements:
- Questions must be based on the provided lesson content
- Only one correct answer per question
- Options should be plausible but distinct
- Cover different aspects of the lesson
- Appropriate for {difficulty} difficulty level
- Test understanding of key concepts from the lesson

Generate exactly {num_questions} questions. Return ONLY the JSON array."""

    def _create_quiz_prompt(self, topic: str, num_questions: int, difficulty: str) -> str:
        """Create a structured prompt for the agent."""
        return f"""Generate {num_questions} multiple-choice questions about {topic} at {difficulty} difficulty level.

Requirements:
- Questions should be clear and unambiguous
- Only one correct answer per question
- Options should be plausible but distinct
- Cover different aspects of {topic}
- Appropriate for {difficulty} difficulty level

Generate exactly {num_questions} questions. Return ONLY the JSON array."""

    def _parse_agent_response(self, response_text: str) -> List[Dict[str, Any]]:
        """Parse OpenAI Agents SDK response into structured data."""
        import json
        import re

        print(f"\n📄 Raw response from AI (first 1000 chars):")
        print(response_text[:1000])
        print()

        try:
            # Try to extract JSON from response (in case there's extra text)
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                response_text = json_match.group()
                print(f"✅ Extracted JSON array from response")
            else:
                print(f"⚠️  No JSON array found in response, trying to parse as-is")

            questions_data = json.loads(response_text)

            # Validate structure
            if not isinstance(questions_data, list):
                print(f"❌ Response is not a list: {type(questions_data)}")
                raise ValueError("Response must be a JSON array")

            print(f"✅ Parsed {len(questions_data)} items from JSON")

            # Normalize field names (AI might use different naming conventions)
            normalized_data = []
            for i, item in enumerate(questions_data):
                # Handle different field name variations
                question_text = item.get('question') or item.get('question_text') or item.get('text') or item.get('Question')
                options = item.get('options') or item.get('Options') or item.get('choices') or item.get('Choices') or item.get('answers')
                correct_answer = item.get('correct_answer') or item.get('correctAnswer') or item.get('correct') or item.get('answer') or item.get('Answer')
                explanation = item.get('explanation') or item.get('Explanation') or item.get('reason') or item.get('Reason')
                
                if not question_text:
                    print(f"❌ Item {i} missing question field. Available keys: {list(item.keys())}")
                    raise ValueError(f"Missing required fields in question {i}: ['question']")
                
                if not options:
                    print(f"❌ Item {i} missing options field. Available keys: {list(item.keys())}")
                    raise ValueError(f"Missing required fields in question {i}: ['options']")
                
                if correct_answer is None:
                    print(f"❌ Item {i} missing correct_answer field. Available keys: {list(item.keys())}")
                    raise ValueError(f"Missing required fields in question {i}: ['correct_answer']")
                
                # Normalize the data
                normalized_item = {
                    'question': question_text,
                    'options': options,
                    'correct_answer': correct_answer,
                    'explanation': explanation
                }
                
                # Validate options is a list with 4 items
                if not isinstance(normalized_item['options'], list):
                    print(f"❌ Item {i} options is not a list: {type(normalized_item['options'])}")
                    raise ValueError(f"Question {i} options must be a list")
                
                if len(normalized_item['options']) != 4:
                    print(f"⚠️  Item {i} has {len(normalized_item['options'])} options (expected 4)")
                
                # Ensure correct_answer is an integer
                if isinstance(normalized_item['correct_answer'], str):
                    # Try to convert string to int (e.g., "0" -> 0, "A" -> 0, "B" -> 1, etc.)
                    if normalized_item['correct_answer'].upper() == 'A':
                        normalized_item['correct_answer'] = 0
                    elif normalized_item['correct_answer'].upper() == 'B':
                        normalized_item['correct_answer'] = 1
                    elif normalized_item['correct_answer'].upper() == 'C':
                        normalized_item['correct_answer'] = 2
                    elif normalized_item['correct_answer'].upper() == 'D':
                        normalized_item['correct_answer'] = 3
                    else:
                        try:
                            normalized_item['correct_answer'] = int(normalized_item['correct_answer'])
                        except ValueError:
                            print(f"❌ Item {i} correct_answer is not a valid integer or letter: {normalized_item['correct_answer']}")
                            raise ValueError(f"Question {i} correct_answer must be an integer (0-3) or letter (A-D)")
                
                normalized_data.append(normalized_item)
                print(f"✅ Normalized question {i+1}: {normalized_item['question'][:50]}...")

            return normalized_data

        except json.JSONDecodeError as e:
            print(f"❌ JSON decode error: {str(e)}")
            print(f"📄 Response text (first 500 chars): {response_text[:500]}...")
            raise ValueError(f"Failed to parse JSON response: {str(e)}")
        except Exception as e:
            print(f"❌ Parse error: {str(e)}")
            print(f"📄 Response text (first 500 chars): {response_text[:500]}...")
            raise ValueError(f"Invalid response format: {str(e)}")

    def _track_token_usage(
        self,
        db: Session,
        user_id: int,
        result: Any,
        operation_type: str,
        model_name: str,
        context_type: Optional[str] = None,
        context_id: Optional[str] = None,
    ):
        """
        Track token usage for AI API calls using OpenAI Agents SDK.

        Args:
            db: Database session
            user_id: User who made the request
            result: Agent run result object
            operation_type: Type of operation (generation, embedding, etc.)
            model_name: Name of the model used
            context_type: Optional context type (quiz, lesson, etc.)
            context_id: Optional context ID
        """
        try:
            from app.services.token_tracking_service import TokenTrackingService

            # Get token counts from result
            # OpenAI Agents SDK provides usage metadata in the result
            prompt_tokens = 0
            completion_tokens = 0
            total_tokens = 0

            # Try to get token counts from result metadata
            if hasattr(result, 'usage') and result.usage:
                prompt_tokens = getattr(result.usage, 'prompt_tokens', 0)
                completion_tokens = getattr(result.usage, 'completion_tokens', 0)
                total_tokens = getattr(result.usage, 'total_tokens', 0)

            # If no token counts, estimate from text length
            if total_tokens == 0 and result.final_output:
                # Rough estimation: 1 token ≈ 4 characters for English
                estimated_tokens = len(result.final_output) // 4
                completion_tokens = estimated_tokens
                total_tokens = estimated_tokens

            # Track the usage
            tracker = TokenTrackingService(db)
            tracker.record_usage(
                user_id=user_id,
                operation_type=operation_type,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                model_name=model_name,
                context_type=context_type,
                context_id=context_id,
            )

            print(f"📊 Token usage tracked: {total_tokens} tokens (${tracker.calculate_cost(operation_type, prompt_tokens, completion_tokens, model_name):.6f})")

        except Exception as e:
            print(f"⚠️  Failed to track token usage: {str(e)}")
            # Don't raise exception - token tracking failure shouldn't break quiz generation


# MCP Tool Registry
class MCPToolRegistry:
    """
    Registry for MCP tools.
    This allows the agent to discover and use available tools.
    """

    def __init__(self):
        self.tools = {}
        self.register_default_tools()

    def register_default_tools(self):
        """Register default MCP tools."""
        self.register_tool(
            name="generate_quiz_questions",
            description="Generate quiz questions based on a topic using AI",
            handler=self.generate_quiz_questions_handler
        )

    def register_tool(self, name: str, description: str, handler: callable):
        """Register a new MCP tool."""
        self.tools[name] = {
            "name": name,
            "description": description,
            "handler": handler
        }

    def get_tool(self, name: str) -> Optional[Dict]:
        """Get a tool by name."""
        return self.tools.get(name)

    async def generate_quiz_questions_handler(self, topic: str, num_questions: int, difficulty: str = "medium"):
        """Handler for generate_quiz_questions tool."""
        agent = MCPQuizAgent()
        questions = await agent.generate_quiz_questions(topic, num_questions, difficulty)
        return {
            "success": True,
            "questions": [q.model_dump() for q in questions],
            "count": len(questions)
        }


# Global tool registry instance
mcp_registry = MCPToolRegistry()
