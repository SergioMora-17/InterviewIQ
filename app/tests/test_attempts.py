from app.core.enums import DifficultyLevel, QuestionCategory
from app.models.interview import Interview, InterviewQuestion
from app.models.question import Question
from app.tests.conftest import issue_token


def test_candidate_completes_attempt(client, db_session, recruiter_user, candidate_user):
    question = Question(
        title="What does SQL JOIN do?",
        prompt="Explain the purpose of SQL JOIN.",
        category=QuestionCategory.sql,
        difficulty=DifficultyLevel.easy,
        tags=["sql"],
        expected_answer="combine rows",
        accepted_answers=["combine rows"],
    )
    db_session.add(question)
    db_session.flush()

    interview = Interview(
        title="SQL Basics",
        description="Foundations interview",
        category=QuestionCategory.sql,
        duration_minutes=30,
        minimum_score=60,
        created_by=recruiter_user.id,
    )
    db_session.add(interview)
    db_session.flush()
    db_session.add(InterviewQuestion(interview_id=interview.id, question_id=question.id, display_order=1, max_score=10))
    db_session.commit()

    token = issue_token(client, candidate_user.email, "Candidate123!")
    start_response = client.post(
        f"/api/v1/interviews/{interview.id}/start",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert start_response.status_code == 201
    attempt_id = start_response.json()["data"]["attempt_id"]

    answer_response = client.post(
        f"/api/v1/attempts/{attempt_id}/answers",
        json={"question_id": str(question.id), "response_text": "combine rows"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert answer_response.status_code == 200

    submit_response = client.post(
        f"/api/v1/attempts/{attempt_id}/submit",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert submit_response.status_code == 200
    assert submit_response.json()["data"]["final_score"] == 100
