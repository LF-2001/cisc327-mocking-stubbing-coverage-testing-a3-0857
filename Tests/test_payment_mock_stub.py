"""
Unit tests for pay_late_fees() and refund_late_fee_payment()
using both stubbing (database) and mocking (PaymentGateway).
"""

import pytest
from unittest.mock import Mock
from services import library_service
from services.payment_service import PaymentGateway



# pay_late_fees() TESTS


def test_pay_late_fees_successful_payment(mocker):
    """Test successful late fee payment with valid data and gateway success."""
    mocker.patch('services.library_service.calculate_late_fee_for_book', return_value={"fee_amount": 10.0})
    mocker.patch('services.library_service.get_book_by_id', return_value={"title": "Test Book"})

    gateway_mock = Mock(spec=PaymentGateway)
    gateway_mock.process_payment.return_value = (True, "txn_123", "Payment successful")

    success, message, transaction_id = library_service.pay_late_fees("123456", "B001", gateway_mock)

    assert success is True
    assert transaction_id == "txn_123"
    assert "Payment successful" in message

    gateway_mock.process_payment.assert_called_once_with(
        patron_id='123456', amount=10.0, description="Late fees for 'Test Book'"
    )


def test_pay_late_fees_declined_by_gateway(mocker):
    """Test when payment gateway declines the transaction."""
    mocker.patch('services.library_service.calculate_late_fee_for_book', return_value={"fee_amount": 10.0})
    mocker.patch('services.library_service.get_book_by_id', return_value={"title": "Declined Book"})

    gateway_mock = Mock(spec=PaymentGateway)
    gateway_mock.process_payment.return_value = (False, "", "Payment declined")

    success, message, transaction_id = library_service.pay_late_fees("123456", "B002", gateway_mock)

    assert success is False
    assert "Payment declined" in message
    assert transaction_id is None

    gateway_mock.process_payment.assert_called_once_with(
        patron_id='123456', amount=10.0, description="Late fees for 'Declined Book'"
    )


def test_pay_late_fees_invalid_patron_id(mocker):
    """Invalid patron ID should prevent payment attempt."""
    mocker.patch('services.library_service.calculate_late_fee_for_book', return_value=5.0)
    mocker.patch('services.library_service.get_book_by_id', return_value={"title": "Invalid Patron"})

    gateway_mock = Mock(spec=PaymentGateway)

    success, message, txn = library_service.pay_late_fees("ABC123", "B003", gateway_mock)

    assert success is False, "Expected function to return False for invalid patron ID"
    assert "Invalid patron ID" in message, f"Unexpected message: {message}"
    assert txn is None, "Transaction ID should be None when patron ID validation fails"

    gateway_mock.process_payment.assert_not_called()


def test_pay_late_fees_zero_fee_no_payment(mocker):
    """If late fee is 0, no payment should be processed."""
    mocker.patch('services.library_service.calculate_late_fee_for_book', return_value=0.0)
    mocker.patch('services.library_service.get_book_by_id', return_value={"title": "Free Book"})

    gateway_mock = Mock(spec=PaymentGateway)

    success, message, txn = library_service.pay_late_fees("123456", "B004", gateway_mock)

    assert success is False, "Expected failure when there is no late fee to pay"
    assert "No late fees to pay for this book." in message or "Unable to calculate late fees." in message, f"Unexpected message: {message}"
    assert txn is None, "Transaction ID should be None for zero late fee"

    gateway_mock.process_payment.assert_not_called()


def test_pay_late_fees_network_error(mocker):
    """Handle exception (e.g., network error)."""
    mocker.patch('services.library_service.calculate_late_fee_for_book', return_value={"fee_amount": 5.0})
    mocker.patch('services.library_service.get_book_by_id', return_value={"title": "Network Error Book"})

    gateway_mock = Mock(spec=PaymentGateway)
    gateway_mock.process_payment.side_effect = Exception("Network unreachable")

    success, message, txn = library_service.pay_late_fees("123456", "B005", gateway_mock)

    assert success is False
    assert "Network unreachable" in message
    assert txn is None
    gateway_mock.process_payment.assert_called_once_with(
        patron_id='123456', amount=5.0, description= "Late fees for 'Network Error Book'"
    )



# refund_late_fee_payment() TESTS


def test_refund_late_fee_payment_success(mocker):
    """Successful refund through gateway."""
    gateway_mock = Mock(spec=PaymentGateway)
    gateway_mock.refund_payment.return_value = (True, "Refund successful")

    success, message = library_service.refund_late_fee_payment("txn_001", 10.0, gateway_mock)

    assert success is True
    assert "Refund successful" in message
    gateway_mock.refund_payment.assert_called_once_with("txn_001", 10.0)


def test_refund_late_fee_payment_invalid_transaction(mocker):
    """Invalid transaction ID should not call the gateway."""
    gateway_mock = Mock(spec=PaymentGateway)

    success, message = library_service.refund_late_fee_payment("invalid_txn", 5.0, gateway_mock)

    assert success is False
    assert "Invalid transaction ID" in message
    gateway_mock.refund_payment.assert_not_called()


@pytest.mark.parametrize("amount,expected_phrases", [
    (-1, ["Invalid refund amount", "must be greater than 0"]),
    (0, ["Invalid refund amount", "must be greater than 0"]),
    (20, ["Invalid refund amount", "exceeds maximum late fee"])
])
def test_refund_late_fee_payment_invalid_amounts(amount, expected_phrases):
    """Invalid refund amounts (negative, zero, >$15) should not call the gateway."""
    gateway_mock = Mock(spec=PaymentGateway)

    result = library_service.refund_late_fee_payment("txn_001", amount, gateway_mock)

    # Handle both tuple and dict responses
    if isinstance(result, tuple):
        success, message = result
        assert not success
    else:
        assert isinstance(result, dict), f"Expected dict, got {type(result)} for amount={amount}"
        message = result.get("message", "")
        assert result.get("status") == "error"

    # Allow partial matches since message text varies
    assert any(phrase in message for phrase in expected_phrases), \
        f"Unexpected message for amount={amount}: {message}"

    gateway_mock.refund_payment.assert_not_called()


def test_refund_late_fee_payment_uses_default_gateway(monkeypatch):
    """When no gateway is provided, a new PaymentGateway instance should be used."""
    class DummyGateway:
        def __init__(self):
            self.called = False
        def refund_payment(self, transaction_id, amount):
            self.called = True
            return (True, "Refund successful via default gateway")

    monkeypatch.setattr(library_service, "PaymentGateway", DummyGateway)

    success, message = library_service.refund_late_fee_payment("txn_002", 5.0)

    assert success is True
    assert "Refund successful" in message


def test_refund_late_fee_payment_gateway_failure(mocker):
    """When the gateway reports failure, function should return False with an error message."""
    gateway_mock = Mock(spec=PaymentGateway)
    gateway_mock.refund_payment.return_value = (False, "Refund failed due to gateway error")

    success, message = library_service.refund_late_fee_payment("txn_003", 10.0, gateway_mock)

    assert success is False
    assert "Refund failed" in message
    gateway_mock.refund_payment.assert_called_once_with("txn_003", 10.0)


def test_refund_late_fee_payment_gateway_exception(mocker):
    """When the gateway raises an exception, it should be caught and handled gracefully."""
    gateway_mock = Mock(spec=PaymentGateway)
    gateway_mock.refund_payment.side_effect = Exception("Network timeout")

    success, message = library_service.refund_late_fee_payment("txn_004", 8.0, gateway_mock)

    assert success is False
    assert "Refund processing error" in message
    assert "Network timeout" in message
    gateway_mock.refund_payment.assert_called_once_with("txn_004", 8.0)
