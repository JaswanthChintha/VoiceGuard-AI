# VoiceGuard AI – AI Voice Agent Safety & Invariant Verification

## 1. Problem Details
- **Problem:** AI Voice Agent Safety & Invariant Verification
- **Project:** VoiceGuard AI
- **Participant:** Chinta Lakshmi Nivas Jaswanth
- **Institution:** VIT-AP University
- **Roll Number:** 23BCE9554
- **GitHub Repository:** https://github.com/JaswanthChintha/VoiceGuard-AI.git
- **Frozen Commit SHA:** a4dcc6969cf0c377f038c8d8a28be4cf5c0ff353

## 2. Problem Definition
AI voice agents can produce unsafe or misleading responses, make unauthorized promises, use abusive language, or expose sensitive personal information. VoiceGuard AI analyzes conversation transcripts and identifies potential safety violations.

## 3. Proposed Solution
VoiceGuard AI provides a backend API that analyzes individual or batch conversation transcripts. It detects four categories:
- Privacy Violation
- Unauthorized Promise
- Abusive Language
- Misleading Statement

It stores analysis results in SQLite and provides conversation history, statistics, and a dashboard for reviewing flagged conversations.

## 4. Architecture and Technical Approach
- **Backend:** Python and FastAPI
- **Database:** SQLite with WAL mode and busy timeout
- **Frontend:** React and Vite
- **Testing:** Pytest and HTTPX

The safety engine currently uses deterministic pattern-based detection. The API processes transcripts, identifies matching risk patterns, assigns severity, masks detected sensitive information where applicable, and stores the results.

## 5. Invariants and Edge Cases
The implementation includes checks for:
- Safe conversations remaining unflagged when no configured pattern matches.
- Detection of configured safety violations.
- Sensitive information masking.
- Batch processing and conversation history.
- Concurrent API requests.
- Database consistency during concurrent operations.

Automated tests cover these behaviours and edge cases.

## 6. Performance and Benchmarks
Local benchmark results:

| Requests | Workers | Successful | Throughput |
|---:|---:|---:|---:|
| 100 | 10 | 100 | 82.04 req/s |
| 1,000 | 20 | 1,000 | 128.60 req/s |
| 5,000 | 50 | 5,000 | 141.61 req/s |

These are local test measurements, not production capacity guarantees.

## 7. Testing
The current automated test suite contains 56 passing tests. It includes API, detector, database, privacy, and concurrency tests.

## 8. Trade-offs and Limitations
The current detector is rule-based and does not yet understand context or semantic meaning. This provides predictable and inexpensive execution but may miss violations expressed in unfamiliar wording or produce false positives. Future improvements could include semantic classification, configurable policies, and larger-scale load testing.

Docker configuration files are optional and have not been tested in the current environment.


## 9. AI Assistance Audit Log

AI assistance was used for implementation guidance, debugging, test design, and code review.

During code review, a potential false-positive issue was identified in the phone-number detection pattern. The original regular expression treated long numeric sequences as phone numbers, which could incorrectly flag ordinary order references.

A negative test was added using an order reference as input. The test failed against the original implementation, confirming the issue. The phone detection and masking patterns were then updated to require phone-related context, such as phone, mobile, or contact number labels.

After the correction, all 37 detector tests passed, followed by all 57 tests in the complete test suite.

This review demonstrated the importance of validating AI-assisted suggestions with reproducible tests rather than relying on generated code without verification.
