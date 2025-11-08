import pytest
from services.library_service import (
    return_book_by_patron, borrow_book_by_patron
)
def test_return_book_valid_input():
    "Test returning a book with valid input"
    borrow_book_by_patron("000000", 2)
    success, message = return_book_by_patron("000000", 2)
    
    assert success == True
    assert "returned successfully" in message.lower()

def test_return_book_invalid_patron_ID():
    "Test returning a book with invalid patron id"
    success, message = return_book_by_patron("Invalid ID", 1)
    
    assert success == False
    assert "Invalid patron ID" in message

def test_return_book_not_borrowed_by_patron():
    "Test returning a book that has not been borrowed by the patron"
    success, message = return_book_by_patron("234567", 1)
    
    assert success == False
    assert "book not borrowed by this patron" in message.lower()

def test_return_book_invalid_book_ID():
    "Test returning a book with invalid book ID"
    success, message = return_book_by_patron("123456", -1)
    
    assert success == False
    assert "Book not found" in message
