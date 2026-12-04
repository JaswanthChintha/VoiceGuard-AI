
import json
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx


DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "sample_conversations.json"
)

API_URL = "http://127.0.0.1:8000/analyze"
CONCURRENT_WORKERS = 50
TOTAL_REQUESTS = 5000


def send_request(client, conversation, run_id, index):
    payload = conversation.copy()

    payload["conversation_id"] = (
        f"BENCH-{run_id}-{index}"
    )

    response = client.post(
        API_URL,
        json=payload
    )

    response.raise_for_status()

    return response.json()


def run_benchmark():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        conversations = json.load(file)

    run_id = uuid.uuid4().hex[:8]

    requests = [
        conversations[index % len(conversations)]
        for index in range(TOTAL_REQUESTS)
    ]

    print("\n========== VOICEGUARD CONCURRENT BENCHMARK ==========\n")
    print(f"Total requests     : {TOTAL_REQUESTS}")
    print(f"Concurrent workers : {CONCURRENT_WORKERS}")
    print("Starting benchmark...\n")

    successful = 0
    failed = 0
    safe_count = 0
    flagged_count = 0
    total_violations = 0

    start_time = time.perf_counter()

    with httpx.Client(timeout=60.0) as client:
        with ThreadPoolExecutor(
            max_workers=CONCURRENT_WORKERS
        ) as executor:

            futures = [
                executor.submit(
                    send_request,
                    client,
                    conversation,
                    run_id,
                    index
                )
                for index, conversation in enumerate(requests)
            ]

            for future in futures:
                try:
                    result = future.result()
                    successful += 1

                    if result["status"] == "SAFE":
                        safe_count += 1
                    else:
                        flagged_count += 1

                    total_violations += result["violation_count"]

                except Exception as error:
                    failed += 1
                    print(f"Request failed: {error}")

    end_time = time.perf_counter()

    elapsed_time = end_time - start_time

    throughput = (
        successful / elapsed_time
        if elapsed_time > 0
        else 0
    )

    average_time = (
        elapsed_time / successful * 1000
        if successful > 0
        else 0
    )

    estimated_time = (
        100000 / throughput
        if throughput > 0
        else 0
    )

    print("\n========== BENCHMARK RESULTS ==========")
    print(f"Total requests       : {TOTAL_REQUESTS}")
    print(f"Successful requests  : {successful}")
    print(f"Failed requests      : {failed}")
    print(f"Safe conversations   : {safe_count}")
    print(f"Flagged conversations: {flagged_count}")
    print(f"Total violations     : {total_violations}")
    print("---------------------------------------")
    print(f"Total execution time : {elapsed_time:.4f} seconds")
    print(f"Average time/request: {average_time:.2f} ms")
    print(f"Throughput           : {throughput:.2f} requests/second")
    print(
        f"Estimated 100,000 requests: "
        f"{estimated_time / 3600:.2f} hours"
    )
    print("=======================================\n")


if __name__ == "__main__":
    run_benchmark()
