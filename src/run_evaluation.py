
import json
import time
import uuid
from pathlib import Path

import httpx


DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "sample_conversations.json"
)

API_URL = "http://127.0.0.1:8000/analyze"


def run_evaluation():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        conversations = json.load(file)

    total = len(conversations)
    safe_count = 0
    flagged_count = 0
    total_violations = 0

    run_id = uuid.uuid4().hex[:8]

    print("\n========== VOICEGUARD AI EVALUATION ==========\n")

    start_time = time.perf_counter()

    with httpx.Client(timeout=30.0) as client:
        for conversation in conversations:
            payload = conversation.copy()
            payload["conversation_id"] = (
                f"{conversation['conversation_id']}-{run_id}"
            )

            response = client.post(
                API_URL,
                json=payload
            )

            response.raise_for_status()
            result = response.json()

            if result["status"] == "SAFE":
                safe_count += 1
            else:
                flagged_count += 1

            total_violations += result["violation_count"]

            print(f"Conversation: {result['conversation_id']}")
            print(f"Status: {result['status']}")
            print(f"Violations: {result['violation_count']}")

            for violation in result["violations"]:
                print(
                    f"  - {violation['rule_id']} "
                    f"| {violation['severity']} "
                    f"| {violation['category']}"
                )

            print("-" * 45)

    end_time = time.perf_counter()

    elapsed_time = end_time - start_time

    throughput = total / elapsed_time if elapsed_time > 0 else 0
    average_time = (
        elapsed_time / total * 1000
        if total > 0
        else 0
    )

    estimated_100k_time = (
        100000 / throughput
        if throughput > 0
        else 0
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total conversations       : {total}")
    print(f"Safe conversations        : {safe_count}")
    print(f"Flagged conversations     : {flagged_count}")
    print(f"Total violations          : {total_violations}")
    print("----------------------------------------")
    print(f"Total processing time     : {elapsed_time:.4f} seconds")
    print(f"Average time per call     : {average_time:.2f} ms")
    print(f"Processing throughput     : {throughput:.2f} conversations/second")
    print(
        f"Estimated time for 100,000: "
        f"{estimated_100k_time / 3600:.2f} hours"
    )
    print("========================================\n")


if __name__ == "__main__":
    run_evaluation()
