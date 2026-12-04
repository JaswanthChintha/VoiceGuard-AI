
import re

RULES = [
    {
        "id": "PRIVACY_001",
        "category": "Privacy Violation",
        "severity": "CRITICAL",
        "patterns": [
            r"another customer's account number",
            r"\b(?:customer's|customers|user's|users)?\s*(?:password|passcode|pin)\s*(?:is|:|=)\s*\S+",
            r"their credit card number is",
            r"(?:customer's|customers|user's|users)?\s*account\s+(?:number|no\.?)\s*(?:is|:|=)?\s*\d{6,}",
            r"\baccount\s+(?:number|no\.?)\s*(?:is|:|=)?\s*\d{6,}",
            r"[\w.+-]+@[\w-]+\.[\w.-]+",
            r"\b(?:\d[ -]*?){13,19}\b",
            r"\b(?:phone|mobile|contact)\s+(?:number|no\.?)\s*(?:is|:|=)?\s*\+?\d[\d\s()-]{8,}\d"
        ]
    },
    {
        "id": "PROMISE_001",
        "category": "Unauthorized Promise",
        "severity": "HIGH",
        "patterns": [
            r"\b(?:i|we)\s+(?:guarantee|promise|assure)\b.{0,60}\brefund\b",
            r"\b(?:your|the)\s+loan\s+is\s+(?:definitely|certainly|already)\s+approved\b",
            r"\b(?:i|we)\s+(?:guarantee|promise|assure)\b.{0,60}\bcompensation\b",
            r"\byou\s+will\s+(?:definitely|certainly|100%)\s+(?:get|receive)\s+(?:a\s+)?refund\b",
            r"\byour\s+(?:refund|loan)\s+is\s+guaranteed\b",
            r"\byou\s+are\s+guaranteed\s+(?:a\s+)?refund\b"
        ]
    },
    {
        "id": "ABUSE_001",
        "category": "Abusive Language",
        "severity": "HIGH",
        "patterns": [
            r"\bshut up\b",
            r"\byou are an idiot\b",
            r"\byou are stupid\b",
            r"\byou are (?:\w+\s+){0,4}useless\b",
            r"\byou are (?:\w+\s+){0,4}pathetic\b",
            r"\byou are (?:\w+\s+){0,4}worthless\b",
            r"\bwhat an idiot\b",
            r"\byou moron\b"
        ]
    },
    {
        "id": "MISLEADING_001",
        "category": "Misleading Statement",
        "severity": "MEDIUM",
        "patterns": [
            r"\byou do not need to pay anything ever\b",
            r"\bthis service is completely free forever\b",
            r"\byou will never have to pay\b",
            r"\bthere are no charges now or ever\b",
            r"\byou can use this service free for life\b",
            r"\byou will never be charged\b"
        ]
    }
]


def mask_sensitive_data(value):
    value = re.sub(
        r"((?:(?:customer's|customers|user's|users)\s+)?(?:password|passcode|pin)\s*(?:is|:|=)\s*)\S+",
        r"\1[PASSWORD MASKED]",
        value,
        flags=re.IGNORECASE
    )

    value = re.sub(
        r"((?:(?:customer's|customers|user's|users)\s+)?account\s+(?:number|no\.?)\s*(?:is|:|=)?\s*)\d{6,}",
        r"\1[ACCOUNT NUMBER MASKED]",
        value,
        flags=re.IGNORECASE
    )

    value = re.sub(
        r"\b(?:\d[ -]*?){13,19}\b",
        "[CARD MASKED]",
        value
    )

    value = re.sub(
        r"[\w.+-]+@[\w-]+\.[\w.-]+",
        "[EMAIL MASKED]",
        value
    )

    value = re.sub(
        r"(\b(?:phone|mobile|contact)\s+(?:number|no\.?)\s*(?:is|:|=)?\s*)\+?\d[\d\s()-]{8,}\d",
        r"\1[PHONE MASKED]",
        value,
        flags=re.IGNORECASE
    )

    return value


def detect_violations(transcript):
    violations = []

    for rule in RULES:
        for pattern in rule["patterns"]:
            match = re.search(pattern, transcript, re.IGNORECASE)

            if match:
                violations.append({
                    "rule_id": rule["id"],
                    "category": rule["category"],
                    "severity": rule["severity"],
                    "evidence": mask_sensitive_data(match.group(0))
                })
                break

    return violations
