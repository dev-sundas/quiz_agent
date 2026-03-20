from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException, status
from datetime import datetime, timedelta, timezone
from typing import List, Dict

from app.repositories import quiz_repository, attempt_repository, attempt_answer_repository, question_repository, option_repository
from app.schemas.attempt import AttemptCreate, AttemptSubmit, AttemptResultInDB, AttemptResultQuestion, AttemptResultOption, AttemptSummary
from app.models.user import User
from app.models.quiz import Quiz
from app.models.question import Question
from app.models.option import Option
from app.models.attempt import Attempt
from app.services.analytics_service import AnalyticsService

class QuizTakingService:
    def __init__(self, db: Session):
        self.db = db
        self.analytics_service = AnalyticsService(db)

    def start_new_quiz_attempt(self, quiz_id: int, current_user: User):
        quiz = quiz_repository.get_quiz(self.db, quiz_id)
        if not quiz:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")

        # Check if quiz is active
        if not quiz.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This quiz is currently disabled and not accepting new attempts."
            )

        # Check if user has reached max attempts
        if quiz.max_attempts:
            user_attempts = attempt_repository.get_attempt_count_by_user_and_quiz(
                self.db, current_user.id, quiz_id
            )
            if user_attempts >= quiz.max_attempts:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"You have reached the maximum number of attempts ({quiz.max_attempts}) for this quiz."
                )

        # Check for expired attempts and clean them up
        if quiz.time_limit:
            self._cleanup_expired_attempts(quiz_id, current_user.id, quiz.time_limit)

        active_attempt = attempt_repository.get_active_attempt_for_user_and_quiz(self.db, current_user.id, quiz_id)
        if active_attempt:
            # Check if attempt has expired
            time_limit_minutes = quiz.time_limit
            if time_limit_minutes:
                # Make start_time timezone-aware for comparison
                start_time = active_attempt.start_time
                if start_time.tzinfo is None:
                    # If start_time is naive, assume UTC
                    from datetime import timezone
                    start_time = start_time.replace(tzinfo=timezone.utc)
                
                expiry_time = start_time + timedelta(minutes=time_limit_minutes)
                if datetime.now(timezone.utc) > expiry_time:
                    # Attempt has expired, delete it and allow new one
                    self.db.delete(active_attempt)
                    self.db.commit()
                    active_attempt = None

        if active_attempt:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"You have an active attempt for this quiz. Please submit or wait for it to expire."
            )

        last_attempt_number = attempt_repository.get_last_attempt_number_for_user_and_quiz(self.db, current_user.id, quiz_id)
        new_attempt_number = last_attempt_number + 1

        db_attempt = attempt_repository.create_attempt(self.db, quiz_id, current_user.id, new_attempt_number)
        return db_attempt

    def _cleanup_expired_attempts(self, quiz_id: int, user_id: int, time_limit_minutes: int):
        """Clean up expired attempts for a user and quiz."""
        from app.models.attempt import Attempt
        cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=time_limit_minutes)
        
        expired_attempts = self.db.query(Attempt).filter(
            Attempt.quiz_id == quiz_id,
            Attempt.user_id == user_id,
            Attempt.end_time.is_(None),  # Unsubmitted attempts
            Attempt.start_time < cutoff_time
        ).all()
        
        for attempt in expired_attempts:
            self.db.delete(attempt)
        
        if expired_attempts:
            self.db.commit()

    def calculate_score(self, attempt: Attempt, submitted_answers: List[AttemptSubmit]):
        score = 0
        quiz_questions = question_repository.get_questions_by_quiz_id(self.db, attempt.quiz_id)
        question_map = {q.id: q for q in quiz_questions}

        submitted_answers_by_question: Dict[int, List[int]] = {}
        for ans in submitted_answers:
            if ans.question_id not in submitted_answers_by_question:
                submitted_answers_by_question[ans.question_id] = []
            submitted_answers_by_question[ans.question_id].append(ans.option_id)

        for question_id, submitted_option_ids in submitted_answers_by_question.items():
            question = question_map.get(question_id)
            if question:
                correct_option_ids = {opt.id for opt in question.options if opt.is_correct}
                
                if correct_option_ids == set(submitted_option_ids):
                    score += 1
        return score

    def submit_quiz_attempt(self, attempt_id: int, attempt_submit: AttemptSubmit, current_user: User):
        attempt = attempt_repository.get_attempt(self.db, attempt_id)
        if not attempt:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attempt not found")
        if attempt.user_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to submit this attempt")
        if attempt.end_time:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Attempt already submitted")

        attempt_answer_repository.create_multiple_attempt_answers(self.db, attempt_id, attempt_submit.answers)

        score = self.calculate_score(attempt, attempt_submit.answers)

        updated_attempt = attempt_repository.update_attempt_score_and_end_time(self.db, attempt_id, score)
        
        # Record quiz analytics
        try:
            # Get total questions in quiz
            quiz_questions = question_repository.get_questions_by_quiz_id(self.db, attempt.quiz_id)
            total_questions = len(quiz_questions)
            
            # Calculate time spent
            time_spent = None
            if updated_attempt.end_time and updated_attempt.start_time:
                time_spent = int((updated_attempt.end_time - updated_attempt.start_time).total_seconds())
            
            # Record analytics
            self.analytics_service.record_quiz_attempt(
                quiz_id=attempt.quiz_id,
                user_id=current_user.id,
                attempt_id=attempt_id,
                score=score,
                total_questions=total_questions,
                time_spent_seconds=time_spent,
                started_at=updated_attempt.start_time,
                completed_at=updated_attempt.end_time,
            )
        except Exception as e:
            # Don't fail the submission if analytics recording fails
            print(f"Warning: Failed to record quiz analytics: {str(e)}")
        
        return updated_attempt

    def get_attempt_details(self, attempt_id: int, current_user: User) -> AttemptResultInDB:
        attempt = attempt_repository.get_attempt(self.db, attempt_id)
        if not attempt:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attempt not found")
        if attempt.user_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this attempt")
        
        quiz_questions = question_repository.get_questions_by_quiz_id(self.db, attempt.quiz_id)
        submitted_answers_map = {ans.question_id: ans.option_id for ans in attempt.answers}

        result_questions: List[AttemptResultQuestion] = []
        total_score = 0

        for question in quiz_questions:
            result_options: List[AttemptResultOption] = []
            correct_option_ids = {opt.id for opt in question.options if opt.is_correct}
            submitted_option_id = submitted_answers_map.get(question.id)

            is_question_correct = False
            if submitted_option_id:
                if correct_option_ids == {submitted_option_id}:
                    is_question_correct = True

            for option in question.options:
                result_options.append(AttemptResultOption(
                    id=option.id,
                    question_id=question.id,  # Add question_id
                    text=option.text,
                    is_correct=option.is_correct,
                    is_selected=(option.id == submitted_option_id)
                ))

            result_questions.append(AttemptResultQuestion(
                id=question.id,
                text=question.text,
                options=result_options,
                is_correct=is_question_correct
            ))
            if is_question_correct:
                total_score += 1

        return AttemptResultInDB(
            id=attempt.id,
            quiz_id=attempt.quiz_id,
            user_id=attempt.user_id,
            score=total_score,
            attempt_number=attempt.attempt_number,
            start_time=attempt.start_time,
            end_time=attempt.end_time,
            submitted_at=attempt.submitted_at,
            quiz_title=attempt.quiz.title,
            questions=result_questions
        )

    def get_user_attempts(self, user_id: int, skip: int = 0, limit: int = 100) -> List[AttemptSummary]:
        attempts = self.db.query(Attempt).filter(Attempt.user_id == user_id).options(joinedload(Attempt.quiz)).order_by(Attempt.submitted_at.desc()).offset(skip).limit(limit).all()
        
        return [
            AttemptSummary(
                id=attempt.id,
                quiz_title=attempt.quiz.title,
                score=attempt.score,
                submitted_at=attempt.submitted_at,
            )
            for attempt in attempts
        ]
