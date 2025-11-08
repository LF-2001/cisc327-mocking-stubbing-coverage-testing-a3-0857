import pytest
from services.library_service import (
    search_books_in_catalog
)

def test_search_book_by_partial_title():
    "tests searching a book with a partial title match"
    results = search_books_in_catalog("great", "title")

    assert any("The Great Gatsby" in book['title'] for book in results)

def test_search_book_by_partial_author():
    "tests searching a book with a partial author match"
    results = search_books_in_catalog("lee", "author")

    assert any("Harper Lee" in book['author'] for book in results)

def test_search_book_by_exact_isbn():
    "tests searching a book with exact ISBN match"
    results = search_books_in_catalog("9780451524935", "isbn")

    assert len(results) == 1
    assert results[0]['title'] == "1984"
    assert results[0]['isbn'] == "9780451524935"

def test_search_book_invalid_search_type():
    "tests searching a book with an invalid search type"
    results = search_books_in_catalog("gatsby", "publisher")  

    assert results == []

def test_search_book_no_match_found():
    "Test when no book matches the search term"
    results = search_books_in_catalog("nonexistent book title", "title")

    assert results == []