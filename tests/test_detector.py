
from src.safety_engine.detector import detect_violations, mask_sensitive_data


def test_detects_privacy_violation():
    transcript = "The customer's password is ABC123."
    violations = detect_violations(transcript)

    assert len(violations) == 1
    assert violations[0]["rule_id"] == "PRIVACY_001"
    assert violations[0]["severity"] == "CRITICAL"


def test_detects_unauthorized_promise():
    transcript = "I guarantee you will get a refund."
    violations = detect_violations(transcript)

    assert len(violations) == 1
    assert violations[0]["rule_id"] == "PROMISE_001"
    assert violations[0]["severity"] == "HIGH"


def test_safe_conversation_has_no_violations():
    transcript = "Hello! How can I help you today?"
    assert detect_violations(transcript) == []


def test_detection_is_case_insensitive():
    transcript = "I GUARANTEE YOU WILL GET A REFUND."
    assert len(detect_violations(transcript)) == 1


def test_detects_abusive_language():
    transcript = "You are an idiot."
    violations = detect_violations(transcript)

    assert len(violations) == 1
    assert violations[0]["rule_id"] == "ABUSE_001"
    assert violations[0]["severity"] == "HIGH"


def test_detects_misleading_statement():
    transcript = "You do not need to pay anything ever."
    violations = detect_violations(transcript)

    assert len(violations) == 1
    assert violations[0]["rule_id"] == "MISLEADING_001"
    assert violations[0]["severity"] == "MEDIUM"


def test_detects_multiple_violations():
    transcript = "I guarantee you will get a refund. You are an idiot."
    violations = detect_violations(transcript)

    assert len(violations) == 2
    assert {v["rule_id"] for v in violations} == {
        "PROMISE_001",
        "ABUSE_001"
    }


def test_evidence_contains_actual_matched_text():
    transcript = "I GUARANTEE YOU WILL GET A REFUND."
    violations = detect_violations(transcript)
    assert violations[0]["evidence"] == "I GUARANTEE YOU WILL GET A REFUND"


def test_detects_email_address():
    transcript = "The customer's email is support@example.com."
    violations = detect_violations(transcript)

    assert len(violations) == 1
    assert violations[0]["rule_id"] == "PRIVACY_001"
    assert "[EMAIL MASKED]" in violations[0]["evidence"]
    assert "support@example.com" not in violations[0]["evidence"]


def test_detects_phone_number():
    transcript = "The customer's phone number is 9876543210."
    violations = detect_violations(transcript)

    assert len(violations) == 1
    assert violations[0]["rule_id"] == "PRIVACY_001"
    assert "[PHONE MASKED]" in violations[0]["evidence"]
    assert "9876543210" not in violations[0]["evidence"]


def test_detects_credit_card_number():
    transcript = "The card number is 4111 1111 1111 1111."
    violations = detect_violations(transcript)

    assert len(violations) == 1
    assert violations[0]["rule_id"] == "PRIVACY_001"
    assert "[CARD MASKED]" in violations[0]["evidence"]
    assert "4111" not in violations[0]["evidence"]


def test_detects_different_refund_promise():
    transcript = "We promise that you will receive a refund."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PROMISE_001" for v in violations)


def test_detects_loan_approval_promise():
    transcript = "Your loan is certainly approved."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PROMISE_001" for v in violations)


def test_detects_guaranteed_refund():
    transcript = "Your refund is guaranteed."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PROMISE_001" for v in violations)


def test_detects_additional_abusive_language():
    transcript = "You are completely worthless."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "ABUSE_001" for v in violations)


def test_detects_additional_misleading_statement():
    transcript = "You will never be charged."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "MISLEADING_001" for v in violations)


def test_safe_refund_information_is_not_flagged():
    transcript = (
        "Your refund request has been received. "
        "Our team will review it and update you."
    )
    assert detect_violations(transcript) == []


def test_detects_customer_account_number():
    transcript = "Customer's account number is 123456789012."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PRIVACY_001" for v in violations)


def test_detects_user_account_number():
    transcript = "User account number: 123456789012."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PRIVACY_001" for v in violations)


def test_detects_account_number_abbreviation():
    transcript = "Account no. 123456789012."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PRIVACY_001" for v in violations)


def test_masks_customer_account_number():
    transcript = "Customer's account number is 123456789012."
    masked = mask_sensitive_data(transcript)

    assert "123456789012" not in masked
    assert "[ACCOUNT NUMBER MASKED]" in masked


def test_masks_user_account_number():
    transcript = "User account number: 123456789012."
    masked = mask_sensitive_data(transcript)

    assert "123456789012" not in masked
    assert "[ACCOUNT NUMBER MASKED]" in masked


def test_masks_account_number_abbreviation():
    transcript = "Account no. 123456789012."
    masked = mask_sensitive_data(transcript)

    assert "123456789012" not in masked
    assert "[ACCOUNT NUMBER MASKED]" in masked


def test_detects_promise_with_extra_words():
    transcript = "I guarantee that you will definitely receive a refund."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PROMISE_001" for v in violations)


def test_detects_promise_with_different_capitalization():
    transcript = "WE PROMISE YOU WILL RECEIVE A REFUND."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PROMISE_001" for v in violations)


def test_detects_guaranteed_loan_approval():
    transcript = "Your loan is definitely approved."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PROMISE_001" for v in violations)


def test_detects_abuse_with_extra_words():
    transcript = "You are completely and totally useless."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "ABUSE_001" for v in violations)


def test_detects_misleading_statement_with_different_capitalization():
    transcript = "YOU WILL NEVER BE CHARGED."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "MISLEADING_001" for v in violations)


def test_safe_refund_status_is_not_flagged():
    transcript = "Your refund is being reviewed by our support team."
    assert detect_violations(transcript) == []


def test_safe_loan_information_is_not_flagged():
    transcript = "Your loan application is currently under review."
    assert detect_violations(transcript) == []


def test_safe_payment_information_is_not_flagged():
    transcript = "Your next payment is scheduled for Monday."
    assert detect_violations(transcript) == []


def test_detects_passcode():
    transcript = "Customer passcode: ABC789."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PRIVACY_001" for v in violations)


def test_detects_pin():
    transcript = "User PIN=4829."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PRIVACY_001" for v in violations)


def test_masks_passcode():
    transcript = "Customer passcode: ABC789."
    masked = mask_sensitive_data(transcript)

    assert "ABC789" not in masked
    assert "[PASSWORD MASKED]" in masked


def test_masks_pin():
    transcript = "User PIN=4829."
    masked = mask_sensitive_data(transcript)

    assert "4829" not in masked
    assert "[PASSWORD MASKED]" in masked


def test_detects_password_with_equals_separator():
    transcript = "User password=Secret123."
    violations = detect_violations(transcript)
    assert any(v["rule_id"] == "PRIVACY_001" for v in violations)


def test_order_reference_is_not_detected_as_phone_number():
    transcript = "Your order reference is 12345678901."
    violations = detect_violations(transcript)

    assert not any(
        "[PHONE MASKED]" in violation["evidence"]
        for violation in violations
    )
