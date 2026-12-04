from concurrent.futures import ThreadPoolExecutor
import uuid

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def test_multiple_conversations_can_be_processed_concurrently():
    def send_request(index):
        response = client.post(
            "/analyze",
            json={
                "conversation_id": f"CONCURRENT-{uuid.uuid4().hex}",
                "transcript": (
                    "Hello! How can I help you?"
                    if index % 2 == 0
                    else "I guarantee you will get a refund."
                )
            }
        )

        return response

    with ThreadPoolExecutor(max_workers=10) as executor:
        responses = list(executor.map(send_request, range(20)))

    assert all(response.status_code == 200 for response in responses)

    safe_count = sum(
        response.json()["status"] == "SAFE"
        for response in responses
    )

    flagged_count = sum(
        response.json()["status"] == "VIOLATION_DETECTED"
        for response in responses
    )

    assert safe_count == 10
    assert flagged_count == 10