import pytest
from services.library_service import (
    get_patron_status_report
)
from database import (
    insert_borrow_record, update_book_availability, update_borrow_record_return_date
)
from datetime import (
    datetime, timedelta
)


def test_patron_status_report_with_one_active_borrow():
    "Test status report for patron with one active book borrowed that in not overdue"
    
    patron_id = "777777"
    book_id = 1
    borrow_date = datetime.now() - timedelta(days=2)
    due_date = datetime.now() + timedelta(days=12)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    report = get_patron_status_report(patron_id)

    assert report['books_currently_borrowed'] == 1
    assert report['currently_borrowed_books'][0]['is_overdue'] == False
    assert report['total_late_fees'] == 0.0

    update_borrow_record_return_date(patron_id, book_id, datetime.now())
    update_book_availability(book_id, 1)

def test_patron_status_report_with_one_overdue_borrow():
    "tests status report of a patron with one overdue book"
    patron_id = "777777"
    book_id = 2
    borrow_date = datetime.now() - timedelta(days=14)
    due_date = datetime.now() - timedelta(days=7)  

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    report = get_patron_status_report(patron_id)

    assert report['books_currently_borrowed'] == 1
    assert report['currently_borrowed_books'][0]['is_overdue'] == True
    assert report['currently_borrowed_books'][0]['days_overdue'] == 7
    assert report['currently_borrowed_books'][0]['late_fee'] == 3.5
    assert report['total_late_fees'] == 3.5

    update_borrow_record_return_date(patron_id, book_id, datetime.now())
    update_book_availability(book_id, 1)

def test_patron_status_with_multiple_current_borrows():
    "Test status report when patron has multiple currently borrowed books, some overdue"

    patron_id = "777777"
    book_1 = 1  # overdue
    book_2 = 3  # not overdue

    insert_borrow_record(patron_id, book_1, datetime.now() - timedelta(days=24), datetime.now() - timedelta(days=10))
    update_book_availability(book_1, -1)

    insert_borrow_record(patron_id, book_2, datetime.now() - timedelta(days=2), datetime.now() + timedelta(days=10))
    update_book_availability(book_2, -1)

    report = get_patron_status_report(patron_id)

    assert report['books_currently_borrowed'] == 2
    assert len(report['currently_borrowed_books']) == 2
    assert report['currently_borrowed_books'][0]['is_overdue'] == True
    assert report['currently_borrowed_books'][1]['is_overdue'] == False
    assert report['currently_borrowed_books'][0]['days_overdue'] == 10
    assert report['currently_borrowed_books'][1]['days_overdue'] == 0
    assert report['total_late_fees'] > 0.0

   
    update_borrow_record_return_date(patron_id, book_1, datetime.now())
    update_book_availability(book_1, 1)
    update_borrow_record_return_date(patron_id, book_2, datetime.now())
    update_book_availability(book_2, 1)

def test_patron_status_report_no_history():
    "Test status report for a patron with no borrowing history"

    patron_id = "999999" 

    report = get_patron_status_report(patron_id)

    assert report['books_currently_borrowed'] == 0
    assert report['total_late_fees'] == 0.0
    assert report['currently_borrowed_books'] == []
    assert report['borrowing_history'] == []
