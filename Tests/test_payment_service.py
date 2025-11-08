"""
Additional unit tests for PaymentGateway class to achieve >80% branch coverage.
"""

import time
import pytest
from services.payment_service import PaymentGateway



# process_payment() TESTS


def test_process_payment_success(monkeypatch):
    """Valid payment should succeed with proper transaction ID format."""
    gateway = PaymentGateway()

    # Freeze time to make transaction_id predictable
    fixed_time = 1700000000
    monkeypatch.setattr(time, "time", lambda: fixed_time)

    success, txn_id, msg = gateway.process_payment("123456", 25.0, "Late fees")

    assert success is True
    assert txn_id == f"txn_123456_{fixed_time}"
    assert "processed successfully" in msg


def test_process_payment_invalid_amount_zero():
    """Amount <= 0 should be rejected."""
    gateway = PaymentGateway()
    success, txn_id, msg = gateway.process_payment("123456", 0, "Invalid")
    assert not success
    assert txn_id == ""
    assert "Invalid amount" in msg


def test_process_payment_invalid_amount_negative():
    """Negative amount should be rejected."""
    gateway = PaymentGateway()
    success, txn_id, msg = gateway.process_payment("123456", -5, "Invalid")
    assert not success
    assert "Invalid amount" in msg


def test_process_payment_amount_exceeds_limit():
    """Amount over 1000 should be declined."""
    gateway = PaymentGateway()
    success, txn_id, msg = gateway.process_payment("123456", 1500, "Over limit")
    assert not success
    assert "exceeds limit" in msg


def test_process_payment_invalid_patron_id_length():
    """Invalid patron ID length should fail."""
    gateway = PaymentGateway()
    success, txn_id, msg = gateway.process_payment("12345", 20.0, "Bad ID")
    assert not success
    assert "Invalid patron ID format" in msg



# refund_payment() TESTS


def test_refund_payment_success(monkeypatch):
    """Successful refund returns confirmation message and refund ID."""
    gateway = PaymentGateway()
    fixed_time = 1700000100
    monkeypatch.setattr(time, "time", lambda: fixed_time)

    success, msg = gateway.refund_payment("txn_123456_1700000000", 10.0)

    expected_refund_id = f"refund_txn_123456_1700000000_{fixed_time}"

    assert success is True
    assert "Refund of $10.00 processed successfully." in msg
    assert expected_refund_id in msg  


def test_refund_payment_invalid_txn_id():
    """Invalid transaction ID should fail."""
    gateway = PaymentGateway()
    success, msg = gateway.refund_payment("bad_txn", 10.0)
    assert not success
    assert "Invalid transaction ID" in msg


@pytest.mark.parametrize("amount", [0, -5])
def test_refund_payment_invalid_amount(amount):
    """Zero or negative refund amounts should fail."""
    gateway = PaymentGateway()
    success, msg = gateway.refund_payment("txn_123", amount)
    assert not success
    assert "Invalid refund amount" in msg



# verify_payment_status() TESTS


def test_verify_payment_status_valid(monkeypatch):
    """Valid transaction ID should return completed status."""
    gateway = PaymentGateway()
    fixed_time = 1700000200
    monkeypatch.setattr(time, "time", lambda: fixed_time)

    result = gateway.verify_payment_status("txn_123456_1700000000")
    assert result["status"] == "completed"
    assert result["transaction_id"].startswith("txn_123456_")
    assert result["amount"] == 10.50
    assert result["timestamp"] == fixed_time


def test_verify_payment_status_invalid():
    """Invalid transaction ID should return not_found."""
    gateway = PaymentGateway()
    result = gateway.verify_payment_status("invalid_txn")
    assert result["status"] == "not_found"
    assert "Transaction not found" in result["message"]
