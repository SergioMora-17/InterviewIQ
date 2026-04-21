from app.tests.conftest import issue_token


def test_recruiter_can_create_question(client, recruiter_user):
    token = issue_token(client, recruiter_user.email, "Recruiter123!")

    response = client.post(
        "/api/v1/questions",
        json={
            "title": "Explain Python generators",
            "prompt": "What problem do generators solve and when would you use them?",
            "category": "python",
            "difficulty": "medium",
            "tags": ["python", "memory"],
            "expected_answer": "Lazy iteration",
            "accepted_answers": ["lazy iteration"],
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    assert response.json()["data"]["category"] == "python"
