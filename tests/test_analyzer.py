import pytest

from checker.analyzer import (
    analyze_answer,
    SUPPORTED,
    PARTIALLY_SUPPORTED,
    NOT_SUPPORTED
)


REFERENCE = """
Customers can request a refund within 30 days of purchase.
Refunds are processed within 5 to 7 business days after approval.
Digital products are non-refundable.
Customers must provide their original purchase receipt when requesting a refund.
Refund requests must be submitted through the official customer support portal.
"""


def test_supported_claim():
    answer = "Customers can request a refund within 30 days of purchase."

    results = analyze_answer(REFERENCE, answer)

    assert len(results) == 1
    assert results[0]["verdict"] == SUPPORTED


def test_unsupported_claim():
    answer = "Customers receive free shipping on every order."

    results = analyze_answer(REFERENCE, answer)

    assert len(results) == 1
    assert results[0]["verdict"] == NOT_SUPPORTED


def test_partially_supported_claim():
    answer = "Refunds are processed within 5 business days after approval."

    results = analyze_answer(REFERENCE, answer)

    assert len(results) == 1
    assert results[0]["verdict"] == PARTIALLY_SUPPORTED


def test_multiple_claims():
    answer = (
        "Customers can request a refund within 30 days of purchase. "
        "Digital products are non-refundable."
    )

    results = analyze_answer(REFERENCE, answer)

    assert len(results) == 2
    assert all(result["verdict"] == SUPPORTED for result in results)


def test_empty_reference():
    with pytest.raises(ValueError):
        analyze_answer("", "Customers can request a refund.")

def test_contradicted_claim():
    answer = "Customers can request a refund within 90 days of purchase."

    results = analyze_answer(REFERENCE, answer)

    from checker.analyzer import CONTRADICTED

    assert results[0]["verdict"] == CONTRADICTED

from checker.analyzer import find_missing_facts


def test_missing_fact_detection():
    answer = "Customers can request a refund within 30 days of purchase."

    missing = find_missing_facts(REFERENCE, answer)

    missing_text = [item["fact"] for item in missing]

    assert any(
        "Digital products are non-refundable" in fact
        for fact in missing_text
    )