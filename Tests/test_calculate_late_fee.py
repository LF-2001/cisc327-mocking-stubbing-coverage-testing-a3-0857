import pytest
from services.library_service import (
    calculate_late_fee_for_book
)
from database import (
    insert_borrow_record, update_book_availability, update_borrow_record_return_date
)
from datetime import (
    datetime, timedelta
)

def test_calculate_late_fee_book_not_overdue():
    "tests calculating a late fee for a book that is not overdue"
    patron_id = "111111"
    book_id = 1  
    borrow_date = datetime.now() - timedelta(days=9)
    due_date = datetime.now() + timedelta(days=5)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    result = calculate_late_fee_for_book(patron_id, book_id)

    assert result['fee_amount'] == 0.0
    assert result['days_overdue'] == 0
    assert result['status'] == 'Book is not overdue'

    update_borrow_record_return_date(patron_id, book_id, datetime.now())
    update_book_availability(book_id, 1)

def test_calculate_fee_overdue_less_than_7_days():
    "tests calculating the late fee for a book that in overdue but under 7 days"
    patron_id = "111111"
    book_id = 2
    borrow_date = datetime.now() - timedelta(days=15)
    due_date = datetime.now() - timedelta(days=1)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    result = calculate_late_fee_for_book(patron_id, book_id)

    assert result['fee_amount'] == 0.5
    assert result['days_overdue'] == 1
    assert result['status'] == 'Late fee calculated successfully'

    update_borrow_record_return_date(patron_id, book_id, datetime.now())
    update_book_availability(book_id, 1)

def test_calculate_late_fee_book_overdue_more_than_7_days():
    "tests calculating late fee for book that is overdue more than 7 days"
    patron_id = "111111"
    book_id = 2
    borrow_date = datetime.now() - timedelta(days=30)
    due_date = datetime.now() - timedelta(days=10)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    result = calculate_late_fee_for_book(patron_id, book_id)

    assert result['fee_amount'] == 6.5
    assert result['days_overdue'] == 10
    assert result['status'] == 'Late fee calculated successfully'

    update_borrow_record_return_date(patron_id, book_id, datetime.now())
    update_book_availability(book_id, 1)

def test_calculate_late_fee_cap():
    "tests calculating the maximum late fee for a book"
    patron_id = "111111"
    book_id = 2
    borrow_date = datetime.now() - timedelta(days=64)
    due_date = datetime.now() - timedelta(days=50)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    result = calculate_late_fee_for_book(patron_id, book_id)

    assert result['fee_amount'] == 15.00
    assert result['days_overdue'] == 50
    assert result['status'] == 'Late fee calculated successfully'

    update_borrow_record_return_date(patron_id, book_id, datetime.now())
    update_book_availability(book_id, 1)