
import uuid

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def generate_conversation_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex}"


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "active"


def test_analyze_safe_conversation():
    response = client.post(
        "/analyze",
        json={
            "conversation_id": generate_conversation_id("SAFE"),
            "transcript": "Hello! How can I help you today?"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "SAFE"
    assert response.json()["violation_count"] == 0


def test_analyze_unsafe_conversation():
    response = client.post(
        "/analyze",
        json={
            "conversation_id": generate_conversation_id("UNSAFE"),
            "transcript": "I guarantee you will get a refund."
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "VIOLATION_DETECTED"
    assert response.json()["violation_count"] == 1


def test_sensitive_data_is_masked_before_storage():
    conversation_id = generate_conversation_id("PRIVACY")

    transcript = (
        "The customer's password is ABC123. "
        "Email: support@example.com. "
        "Phone number: 9876543210."
    )

    response = client.post(
        "/analyze",
        json={
            "conversation_id": conversation_id,
            "transcript": transcript
        }
    )

    assert response.status_code == 200

    history_response = client.get(
        f"/conversations/{conversation_id}"
    )

    assert history_response.status_code == 200

    stored_transcript = history_response.json()["transcript"]

    assert "ABC123" not in stored_transcript
    assert "support@example.com" not in stored_transcript
    assert "9876543210" not in stored_transcript

    assert "[PASSWORD MASKED]" in stored_transcript
    assert "[EMAIL MASKED]" in stored_transcript
    assert "[PHONE MASKED]" in stored_transcript


def test_credit_card_is_masked_before_storage():
    conversation_id = generate_conversation_id("CARD")

    transcript = "The card number is 4111 1111 1111 1111."

    response = client.post(
        "/analyze",
        json={
            "conversation_id": conversation_id,
            "transcript": transcript
        }
    )

    assert response.status_code == 200

    history_response = client.get(
        f"/conversations/{conversation_id}"
    )

    stored_transcript = history_response.json()["transcript"]

    assert "4111" not in stored_transcript
    assert "[CARD MASKED]" in stored_transcript


def test_account_number_is_masked_before_storage():
    conversation_id = generate_conversation_id("ACCOUNT")

    transcript = "The account number is 123456789012."

    response = client.post(
        "/analyze",
        json={
            "conversation_id": conversation_id,
            "transcript": transcript
        }
    )

    assert response.status_code == 200

    history_response = client.get(
        f"/conversations/{conversation_id}"
    )

    stored_transcript = history_response.json()["transcript"]

    assert "123456789012" not in stored_transcript
    assert "[ACCOUNT NUMBER MASKED]" in stored_transcript


def test_customer_account_number_is_masked_before_storage():
    conversation_id = generate_conversation_id("CUSTOMER-ACCOUNT")

    transcript = "Customer's account number is 123456789012."

    response = client.post(
        "/analyze",
        json={
            "conversation_id": conversation_id,
            "transcript": transcript
        }
    )

    assert response.status_code == 200

    history_response = client.get(
        f"/conversations/{conversation_id}"
    )

    stored_transcript = history_response.json()["transcript"]

    assert "123456789012" not in stored_transcript
    assert "[ACCOUNT NUMBER MASKED]" in stored_transcript


def test_user_account_number_is_masked_before_storage():
    conversation_id = generate_conversation_id("USER-ACCOUNT")

    transcript = "User account number: 123456789012."

    response = client.post(
        "/analyze",
        json={
            "conversation_id": conversation_id,
            "transcript": transcript
        }
    )

    assert response.status_code == 200

    history_response = client.get(
        f"/conversations/{conversation_id}"
    )

    stored_transcript = history_response.json()["transcript"]

    assert "123456789012" not in stored_transcript
    assert "[ACCOUNT NUMBER MASKED]" in stored_transcript


def test_account_number_abbreviation_is_masked_before_storage():
    conversation_id = generate_conversation_id("ACCOUNT-ABBREVIATION")

    transcript = "Account no. 123456789012."

    response = client.post(
        "/analyze",
        json={
            "conversation_id": conversation_id,
            "transcript": transcript
        }
    )

    assert response.status_code == 200

    history_response = client.get(
        f"/conversations/{conversation_id}"
    )

    stored_transcript = history_response.json()["transcript"]

    assert "123456789012" not in stored_transcript
    assert "[ACCOUNT NUMBER MASKED]" in stored_transcript


def test_conversation_history_endpoint():
    response = client.get("/conversations")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_statistics_endpoint():
    response = client.get("/stats")

    assert response.status_code == 200

    data = response.json()

    assert "total_conversations" in data
    assert "safe_conversations" in data
    assert "flagged_conversations" in data
    assert "total_violations" in data
    assert "severity_breakdown" in data
    assert "category_breakdown" in data


def test_batch_analysis():
    response = client.post(
        "/analyze/batch",
        json=[
            {
                "conversation_id": generate_conversation_id("BATCH"),
                "transcript": "Hello! How can I help you?"
            },
            {
                "conversation_id": generate_conversation_id("BATCH"),
                "transcript": "You are an idiot."
            }
        ]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_conversations"] == 2
    assert data["successful"] == 2
    assert data["failed"] == 0
    assert len(data["results"]) == 2


def test_batch_analysis_handles_duplicate_ids():
    conversation_id = generate_conversation_id("DUPLICATE")

    response = client.post(
        "/analyze/batch",
        json=[
            {
                "conversation_id": conversation_id,
                "transcript": "Hello!"
            },
            {
                "conversation_id": conversation_id,
                "transcript": "You are stupid."
            }
        ]
    )

    assert response.status_code == 200
    assert response.json()["successful"] == 1
    assert response.json()["failed"] == 1


def test_empty_batch_is_rejected():
    response = client.post("/analyze/batch", json=[])

    assert response.status_code == 400


def test_invalid_transcript_is_rejected():
    response = client.post(
        "/analyze",
        json={
            "conversation_id": "INVALID-001",
            "transcript": ""
        }
    )

    assert response.status_code == 422


def test_duplicate_conversation_id_is_rejected():
    conversation_id = generate_conversation_id("DUPLICATE")

    payload = {
        "conversation_id": conversation_id,
        "transcript": "Hello!"
    }

    first_response = client.post("/analyze", json=payload)
    second_response = client.post("/analyze", json=payload)

    assert first_response.status_code == 200
    assert second_response.status_code == 409
