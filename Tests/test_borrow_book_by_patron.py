import pytest
from services.library_service import (
    borrow_book_by_patron
)

def test_borrow_book_valid_input():
    "Test borrowing a book with valid input"
    success, message = borrow_book_by_patron("101010", 4)
    
    assert success == True
    assert "successfully borrowed" in message.lower()

def test_borrow_book_invalid_patron_ID():
    "Test borrowing a book with invalid patron id"
    success, message = borrow_book_by_patron("Invalid ID", 1)
    
    assert success == False
    assert "6 digits" in message

def test_borrow_book_invalid_book_ID():
    "Test borrowing a book with invalid book ID"
    success, message = borrow_book_by_patron("123456", -1)
    
    assert success == False
    assert "Book not found" in message

def test_borrow_book_exceed_borrow_limit():
    "Test borrowing a book with book ID"
    borrow_book_by_patron("123456", 1)
    borrow_book_by_patron("123456", 2)
    borrow_book_by_patron("123456", 3)
    borrow_book_by_patron("123456", 1)
    borrow_book_by_patron("123456", 1)
    success, message = borrow_book_by_patron("123456", 2)
    
    assert success == False
    assert "You have reached the maximum borrowing limit of 5 books" in message
