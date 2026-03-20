"""
AI Agent Service with OpenAI Agents SDK Integration

This service uses OpenAI Agents SDK with Google Gemini models for quiz generation.
Following the constitution, all agent interactions follow MCP principles:
- Structured tool interfaces
- Clear input/output schemas
- Controlled interactions with external services
"""

from typing import List
from sqlalchemy.orm import Session
from app.schemas.quiz import QuizCreate
from app.schemas.question import QuestionCreate
from app.schemas.option import OptionCreate
from app.services.mcp_tools import MCPQuizAgent, QuestionTool


class AgentService:
    """
    AI Agent Service for quiz generation using OpenAI Agents SDK with Google Gemini.

    This service follows MCP principles by using structured tools for all AI interactions.
    """

    def __init__(self):
        self.mcp_agent = MCPQuizAgent()

    async def generate_quiz(self, topic: str, num_questions: int, difficulty: str = "medium", user_id: int = None, db: Session = None) -> QuizCreate:
        """
        Generate a complete quiz using OpenAI Agents SDK with Gemini.

        Args:
            topic: The topic/subject for the quiz
            num_questions: Number of questions to generate
            difficulty: Difficulty level (easy, medium, hard)
            user_id: Optional user ID for token tracking
            db: Optional database session for token tracking

        Returns:
            QuizCreate schema with validated quiz data and questions
        """
        print(f"📢 AgentService.generate_quiz called with user_id={user_id}, db={db is not None}")

        # Use MCP tool to generate questions with difficulty
        questions = await self.mcp_agent.generate_quiz_questions(
            topic=topic,
            num_questions=num_questions,
            difficulty=difficulty,
            user_id=user_id,
            db=db
        )

        # Convert MCP QuestionTool objects to QuizCreate schema
        return self._convert_to_quiz_schema(topic, questions)

    async def generate_quiz_from_lesson(self, lesson_title: str, lesson_content: str, num_questions: int, difficulty: str = "medium", user_id: int = None, db: Session = None) -> QuizCreate:
        """
        Generate a complete quiz from lesson content using OpenAI Agents SDK with Gemini.

        Args:
            lesson_title: The title of the lesson
            lesson_content: The lesson content to base questions on
            num_questions: Number of questions to generate
            difficulty: Difficulty level (easy, medium, hard)
            user_id: Optional user ID for token tracking
            db: Optional database session for token tracking

        Returns:
            QuizCreate schema with validated quiz data and questions
        """
        print(f"📢 AgentService.generate_quiz_from_lesson called with user_id={user_id}, db={db is not None}")

        # Use MCP tool to generate questions from lesson content
        questions = await self.mcp_agent.generate_quiz_from_lesson(
            lesson_title=lesson_title,
            lesson_content=lesson_content,
            num_questions=num_questions,
            difficulty=difficulty,
            user_id=user_id,
            db=db
        )

        # Convert MCP QuestionTool objects to QuizCreate schema
        return self._convert_to_quiz_schema(lesson_title, questions)

    def _convert_to_quiz_schema(self, topic: str, questions: List[QuestionTool]) -> QuizCreate:
        """
        Convert MCP QuestionTool objects to QuizCreate schema.

        Args:
            topic: Quiz topic
            questions: List of QuestionTool objects from MCP agent

        Returns:
            Validated QuizCreate object with questions
        """
        # Create questions list with proper QuestionCreate objects
        questions_data = []

        for q in questions:
            # Create options list using OptionCreate objects
            options = []
            for idx, option_text in enumerate(q.options):
                options.append(OptionCreate(
                    text=option_text,
                    is_correct=(idx == q.correct_answer)
                ))

            # Create question object using QuestionCreate
            question_data = QuestionCreate(
                text=q.question,
                options=options
            )

            questions_data.append(question_data)

        # Create complete quiz structure with questions
        return QuizCreate(
            title=f"{topic} Quiz",
            description=f"Test your knowledge of {topic} with this {len(questions)}-question quiz",
            questions=questions_data,  # Now includes questions
            time_limit=30,  # Default 30 minutes
            max_attempts=None,  # Unlimited attempts
            shuffle_questions=True
        )
