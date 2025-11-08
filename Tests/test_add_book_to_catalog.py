import pytest
from services.library_service import (
    add_book_to_catalog
)

def test_add_book_valid_input():
    """Test adding a book with valid input."""
    success, message = add_book_to_catalog("Test Book", "Test Author", "1111111111115", 5)
    
    assert success == True
    assert "successfully added" in message.lower()

def test_add_book_invalid_isbn_too_short():
    """Test adding a book with ISBN too short."""
    success, message = add_book_to_catalog("Test Book", "Test Author", "123456789", 5)
    
    assert success == False
    assert "13 digits" in message

def test_add_book_invalid_no_author():
    "Test adding a book with no author"
    success, message = add_book_to_catalog("Test Book","","1234567890123", 5)

    assert success == False
    assert "Author is required" in message

def test_add_book_invalid_no_title():
    "Test adding a book with no title"
    success, message = add_book_to_catalog("","Test Author","1234567890123", 5)

    assert success == False
    assert "Title is required" in message

def test_add_book_negative_copies():
    "Test adding a book with negative copies"
    success, message = add_book_to_catalog("Test Title","Test Author","1234567890123", -5)

    assert success == False
    assert "positive integer" in message

def test_add_book_duplicate_isbn():
    "Test adding a book with a pre-existing ISBN"
    success, message = add_book_to_catalog("Test Title","Test Author","1111111111115", 5)

    assert success == False
    assert "ISBN already exists." in message