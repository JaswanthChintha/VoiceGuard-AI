
import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.safety_engine.detector import (
    detect_violations,
    mask_sensitive_data
)
from src.database.db import initialize_database, get_connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="VoiceGuard AI",
    description="AI Voice Agent Safety and Invariant Verification",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


class TranscriptRequest(BaseModel):
    conversation_id: str = Field(min_length=1, max_length=100)
    transcript: str = Field(min_length=1, max_length=50000)


def save_conversation(request):
    violations = detect_violations(request.transcript)
    masked_transcript = mask_sensitive_data(request.transcript)

    status = "SAFE" if not violations else "VIOLATION_DETECTED"

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO conversations
            (conversation_id, transcript, status, violation_count)
            VALUES (?, ?, ?, ?)
            """,
            (
                request.conversation_id,
                masked_transcript,
                status,
                len(violations)
            )
        )

        for violation in violations:
            connection.execute(
                """
                INSERT INTO violations
                (conversation_id, rule_id, category, severity, evidence)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    request.conversation_id,
                    violation["rule_id"],
                    violation["category"],
                    violation["severity"],
                    violation["evidence"]
                )
            )

        connection.commit()

        return {
            "conversation_id": request.conversation_id,
            "status": status,
            "violation_count": len(violations),
            "violations": violations
        }

    except sqlite3.IntegrityError:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail=f"Conversation ID already exists: {request.conversation_id}"
        )

    finally:
        connection.close()


@app.get("/")
def home():
    return {
        "message": "VoiceGuard AI is running",
        "status": "active"
    }


@app.post("/analyze")
def analyze_transcript(request: TranscriptRequest):
    return save_conversation(request)


@app.post("/analyze/batch")
def analyze_batch(requests: list[TranscriptRequest]):
    if not requests:
        raise HTTPException(
            status_code=400,
            detail="At least one conversation is required"
        )

    if len(requests) > 1000:
        raise HTTPException(
            status_code=400,
            detail="A maximum of 1000 conversations is allowed per batch"
        )

    results = []

    for request in requests:
        try:
            results.append(save_conversation(request))
        except HTTPException as error:
            results.append({
                "conversation_id": request.conversation_id,
                "status": "ERROR",
                "detail": error.detail
            })

    return {
        "total_conversations": len(requests),
        "successful": sum(
            1 for result in results if result["status"] != "ERROR"
        ),
        "failed": sum(
            1 for result in results if result["status"] == "ERROR"
        ),
        "results": results
    }


@app.get("/conversations")
def get_conversations():
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT conversation_id, transcript, status,
                   violation_count, created_at
            FROM conversations
            ORDER BY id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


@app.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: str):
    connection = get_connection()

    try:
        conversation = connection.execute(
            """
            SELECT conversation_id, transcript, status,
                   violation_count, created_at
            FROM conversations
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        ).fetchone()

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )

        violations = connection.execute(
            """
            SELECT rule_id, category, severity, evidence, created_at
            FROM violations
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        ).fetchall()

        result = dict(conversation)
        result["violations"] = [dict(row) for row in violations]

        return result

    finally:
        connection.close()


@app.get("/stats")
def get_statistics():
    connection = get_connection()

    try:
        total = connection.execute(
            "SELECT COUNT(*) FROM conversations"
        ).fetchone()[0]

        safe = connection.execute(
            "SELECT COUNT(*) FROM conversations WHERE status = 'SAFE'"
        ).fetchone()[0]

        flagged = connection.execute(
            "SELECT COUNT(*) FROM conversations WHERE status = 'VIOLATION_DETECTED'"
        ).fetchone()[0]

        total_violations = connection.execute(
            "SELECT COUNT(*) FROM violations"
        ).fetchone()[0]

        severity_rows = connection.execute(
            """
            SELECT severity, COUNT(*) AS count
            FROM violations
            GROUP BY severity
            """
        ).fetchall()

        category_rows = connection.execute(
            """
            SELECT category, COUNT(*) AS count
            FROM violations
            GROUP BY category
            """
        ).fetchall()

        severity_breakdown = {
            "CRITICAL": 0,
            "HIGH": 0,
            "MEDIUM": 0
        }

        for row in severity_rows:
            severity_breakdown[row["severity"]] = row["count"]

        category_breakdown = {
            row["category"]: row["count"]
            for row in category_rows
        }

        return {
            "total_conversations": total,
            "safe_conversations": safe,
            "flagged_conversations": flagged,
            "total_violations": total_violations,
            "severity_breakdown": severity_breakdown,
            "category_breakdown": category_breakdown
        }

    finally:
        connection.close()
