|Function Name|Implementation Status|What Is Missing(If Anything)|
------------------------------------------------------------------
|add_book_to_catalog|Complete|NA|
|Book Catalog Display|Complete|NA|
|Book Borrowing Interface|Complete|NA|
|Book Return Processing   |Complete|NA|
|Late Fee Calculation API |Complete|NA|
|Book Search Functionality|Complete|NA|
|Patron Status Report     |Partial|Missing menu option button on homepage|


Summary of test scripts:
add_book_to_catalog:
    test 1: adds a book satisfying all of the conditions required, successfully adding the book to the catalog
    test 2: attempts to add a book with an ISBN that is too short
    test 3: attempts to add a book with no author inputted
    test 4: attempts to add a book with no book title inputted 
    test 5: attempts to add a book with negative copies available 

borrow_book_by_patron:
    test 1: attempts to successfully borrow a book with patron id of 6-digits and valid book id
    test 2: attempts to borrow a book with an invalid patron id
    test 3: attempts to borrow a book with a negative book id 
    test 4: attempts to borrow multiple books under the same patron id, exceeding the 5 book borrow limit 

return_book_by_patron:
    test 1: Test returning a book with valid input
    test 2: Test returning a book with invalid patron id
    test 3: Test returning a book that has not been borrowed by the patron
    test 4: Test returning a book with invalid book ID

calculate_late_fee_for_book:
    test 1: tests calculating a late fee for a book that is not overdue
    test 2: tests calculating the late fee for a book that in overdue but under 7 days
    test 3: tests calculating late fee for book that is overdue more than 7 days
    test 4: tests calculating the maximum late fee for a book

search_books_in_catalog:
    test 1: tests searching a book with a partial title match
    test 2: tests searching a book with a partial author match
    test 3: tests searching a book with a exact isbn match
    test 4: tests searching a book with an invalid search type
    test 5: Test when no book matches the search term

get_patron_status_report:
    test 1: Tests status report for patron with one active book borrowed that in not overdue
    test 2: Tests status report of a patron with one overdue book
    test 3: Tests status report when patron has multiple currently borrowed books, some overdue
    test 4: Tests status report for a patron with no borrowing history


AI Test Cases(ChatGPT):
add_book_to_catalog:
prompts:
    generate 5 comprehensive test cases for the following python function, be sure to test both positive and negative cases. The tests must account for all of the following requirements: R1: Add Book To Catalog The system shall provide a web interface to add new books to the catalog via a form with the following fields: - Title (required, max 200 characters) - Author (required, max 100 characters) - ISBN (required, exactly 13 digits) - Total copies (required, positive integer) - The system shall display success/error messages and redirect to the catalog view after successful addition. here is the function: (copy pasted add_book_to_catalog function)
    and here is the database that the function uses: (database.py)
    this is an example test case: (test_add_book_valid_input)

    output:
test 1:
    def test_add_book_valid_input():
    """Test adding a book with valid input."""
    isbn = "9999999999999"  # Use unique ISBN to avoid collisions
    success, message = add_book_to_catalog("Test Book", "Test Author", isbn, 5)
    
    assert success is True
    assert "successfully added" in message.lower()
    
    # Cleanup
    book = get_book_by_isbn(isbn)
    assert book is not None

test 2:
    def test_add_book_missing_title():
    """Test adding a book with missing title."""
    success, message = add_book_to_catalog("   ", "Author", "1234567890123", 2)
    
    assert success is False
    assert message == "Title is required."

test 3:
    def test_add_book_invalid_isbn_length():
    """Test adding a book with an invalid ISBN length."""
    success, message = add_book_to_catalog("Book", "Author", "12345", 1)
    
    assert success is False
    assert message == "ISBN must be exactly 13 digits."

test 4:
    def test_add_book_duplicate_isbn():
    """Test adding a book with an existing ISBN."""
    isbn = "9780743273565"  # ISBN from sample data (The Great Gatsby)
    
    success, message = add_book_to_catalog("Another Book", "Another Author", isbn, 2)
    
    assert success is False
    assert message == "A book with this ISBN already exists."

test 5:
    def test_add_book_zero_total_copies():
    """Test adding a book with zero copies."""
    success, message = add_book_to_catalog("Book Title", "Author Name", "1234567890123", 0)
    
    assert success is False
    assert message == "Total copies must be a positive integer."

borrow_book_by_patron
prompts:
    now generate tests for this function: (borrow_book_by_patron)
    testing for these requirements: R3: Book Borrowing Interface The system shall provide a borrowing interface to borrow books by patron ID: - Accepts patron ID and book ID as the form parameters - Validates patron ID (6-digit format) - Checks book availability and patron borrowing limits (max 5 books) - Creates borrowing record and updates available copies - Displays appropriate success/error messages
    this is an example test case: (borrow_book_valid_input)

test 1:
    def test_borrow_book_valid():
    """Test borrowing a book with valid patron ID and available book."""
    patron_id = "111111"
    book = get_book_by_id(1)  # The Great Gatsby from sample data
    original_available = book["available_copies"]
    
    success, message = borrow_book_by_patron(patron_id, 1)
    
    assert success is True
    assert "successfully borrowed" in message.lower()
    
    updated_book = get_book_by_id(1)
    assert updated_book["available_copies"] == original_available - 1

test 2:
    def test_borrow_book_invalid_patron_id():
    """Test borrowing a book with invalid patron ID format."""
    success, message = borrow_book_by_patron("123", 1)
    
    assert success is False
    assert message == "Invalid patron ID. Must be exactly 6 digits."

test 3:
    def test_borrow_book_not_found():
    """Test borrowing a non-existent book."""
    success, message = borrow_book_by_patron("123456", 9999)  # Assuming 9999 doesn't exist
    
    assert success is False
    assert message == "Book not found."
test 4:
    def test_borrow_book_unavailable():
    """Test borrowing a book with 0 available copies."""
    patron_id = "222222"
    
    # Book ID 3 ("1984") should be unavailable per add_sample_data()
    book = get_book_by_id(3)
    assert book["available_copies"] == 0
    
    success, message = borrow_book_by_patron(patron_id, 3)
    
    assert success is False
    assert message == "This book is currently not available."
test 5:
    def test_borrow_book_patron_limit_exceeded():
    """Test borrowing when patron already has 6 borrowed books."""
    patron_id = "333333"
    
    # Manually insert 6 borrow records for patron
    for i in range(6):
        book = get_book_by_id(2 if i % 2 == 0 else 1)  # Alternate between two books
        if book["available_copies"] > 0:
            from database import insert_borrow_record, update_book_availability
            borrow_date = datetime.now()
            due_date = borrow_date + timedelta(days=14)
            insert_borrow_record(patron_id, book["id"], borrow_date, due_date)
            update_book_availability(book["id"], -1)
    
    assert get_patron_borrow_count(patron_id) > 5
    
    # Now try borrowing another book
    success, message = borrow_book_by_patron(patron_id, 2)
    
    assert success is False
    assert message == "You have reached the maximum borrowing limit of 5 books."

return_book_by_patron:
prompts:
now, generate test cases for this function: (return_book_by_patron)
using these requirements: R4: Book Return Processing The system shall provide a return interface that includes: - Accepts patron ID and book ID as form parameters - Verifies the book was borrowed by the patron - Updates available copies and records return date - Calculates and displays any late fees owed
this is an example test case: (return_book_valid_input)


test 1:
def test_return_book_success_no_late_fee():
    """Test returning a book that was borrowed recently (no late fee)."""
    # First, borrow the book so it can be returned
    patron_id = "654321"
    book_id = 1  # The Great Gatsby
    from book_borrowing import borrow_book_by_patron
    borrow_success, _ = borrow_book_by_patron(patron_id, book_id)
    assert borrow_success is True

    # Then return the book
    from book_returning import return_book_by_patron  # adjust import as needed
    success, message = return_book_by_patron(patron_id, book_id)

    assert success is True
    assert "no late fees" in message.lower()
test 2:
def test_return_book_invalid_patron_id():
    """Test return with an invalid patron ID."""
    from book_returning import return_book_by_patron
    success, message = return_book_by_patron("12A", 1)
    
    assert success is False
    assert message == "Invalid patron ID. Must be exactly 6 digits."
test 3:
def test_return_book_not_found():
    """Test return of a non-existent book ID."""
    from book_returning import return_book_by_patron
    success, message = return_book_by_patron("123456", 9999)  # Assume book ID 9999 does not exist
    
    assert success is False
    assert message == "Book not found."
test 4:
def test_return_book_not_borrowed():
    """Test return attempt by patron who didn't borrow the book."""
    from book_returning import return_book_by_patron
    success, message = return_book_by_patron("654321", 3)  # 1984 borrowed by 123456, not 654321
    
    assert success is False
    assert message == "Book not borrowed by this patron"
test 5:
def test_return_book_with_late_fee():
    """Test returning a book that is overdue and incurs a late fee."""
    from database import insert_borrow_record, update_book_availability
    from datetime import datetime, timedelta
    from book_returning import return_book_by_patron

    patron_id = "555555"
    book_id = 2  # To Kill a Mockingbird
    
    # Simulate a borrow 20 days ago (6 days overdue assuming 14-day loan)
    borrow_date = datetime.now() - timedelta(days=20)
    due_date = borrow_date + timedelta(days=14)
    
    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)
    
    success, message = return_book_by_patron(patron_id, book_id)
    
    assert success is True
    assert "late fee" in message.lower()
    assert "day" in message.lower()

calculate_late_fee_for_book:
prompt;
now generate tests for this function: (calculate_late_fee_for_book)
with these requirements: R5: Late Fee Calculation API The system shall provide an API endpoint GET /api/late_fee/<patron_id>/<book_id> that includes the following. - Calculates late fees for overdue books based on: - Books due 14 days after borrowing - $0.50/day for first 7 days overdue - $1.00/day for each additional day after 7 days - Maximum $15.00 per book - Returns JSON response with fee amount and days overdue
this is an example test case: (calculate_late_fee_book_not_overdue)

test 1:
def test_calculate_late_fee_not_overdue():
    """Test fee calculation when book is not overdue."""
    patron_id = "111111"
    book_id = 1

    borrow_date = datetime.now() - timedelta(days=10)
    due_date = borrow_date + timedelta(days=14)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    fee = calculate_late_fee_for_book(patron_id, book_id)
    
    assert fee['fee_amount'] == 0.0
    assert fee['days_overdue'] == 0
    assert fee['status'] == 'Book is not overdue.'
test 2:
def test_calculate_late_fee_under_7_days():
    """Test fee for book overdue by 3 days ($0.50/day)."""
    patron_id = "222222"
    book_id = 2

    borrow_date = datetime.now() - timedelta(days=17)  # Due 3 days ago
    due_date = borrow_date + timedelta(days=14)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    fee = calculate_late_fee_for_book(patron_id, book_id)

    assert fee['fee_amount'] == 3 * 0.5
    assert fee['days_overdue'] == 3
    assert fee['status'] == 'Late fee calculated successfully.'
test 3:
def test_calculate_late_fee_over_7_days():
    """Test fee for book overdue by 10 days (7*$0.5 + 3*$1)."""
    patron_id = "333333"
    book_id = 1

    borrow_date = datetime.now() - timedelta(days=24)  # 10 days overdue
    due_date = borrow_date + timedelta(days=14)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    fee = calculate_late_fee_for_book(patron_id, book_id)

    expected_fee = (7 * 0.5) + (3 * 1.0)
    
    assert round(fee['fee_amount'], 2) == expected_fee
    assert fee['days_overdue'] == 10
    assert fee['status'] == 'Late fee calculated successfully.'
test 4:
def test_calculate_late_fee_max_cap():
    """Test that fee is capped at $15.00 for long overdue books."""
    patron_id = "444444"
    book_id = 2

    borrow_date = datetime.now() - timedelta(days=45)  # 31 days overdue
    due_date = borrow_date + timedelta(days=14)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    fee = calculate_late_fee_for_book(patron_id, book_id)

    assert round(fee['fee_amount'], 2) == 15.00
    assert fee['days_overdue'] >= 31
    assert fee['status'] == 'Late fee calculated successfully.'
test 5:
def test_calculate_late_fee_no_borrow_record():
    """Test when there is no active borrow record for this patron and book."""
    patron_id = "555555"
    book_id = 99  # Assume this doesn't exist

    fee = calculate_late_fee_for_book(patron_id, book_id)

    assert fee['fee_amount'] == 0.0
    assert fee['days_overdue'] == 0
    assert "no active borrow record" in fee['status'].lower()

search_books_in_catalog:
prompt: 
now generate tests for this function: (search_books_in_catalog)
with these requirements: R6: Book Search Functionality The system shall provide search functionality with the following parameters: - q: search term - type: search type (title, author, isbn) - Support partial matching for title/author (case-insensitive) - Support exact matching for ISBN - Return results in same format as catalog display
this is an example test case: (search_book_by_partial_title)

test 1:
def test_search_books_by_title_partial_case_insensitive():
    """Search books by partial, case-insensitive title match."""
    results = search_books_in_catalog("great", "title")

    assert isinstance(results, list)
    assert len(results) == 1
    assert results[0]['title'] == "The Great Gatsby"
test 2:
def test_search_books_by_author_partial_case_insensitive():
    """Search books by partial, case-insensitive author match."""
    results = search_books_in_catalog("lee", "author")

    assert isinstance(results, list)
    assert len(results) == 1
    assert results[0]['author'] == "Harper Lee"
test 3:
def test_search_books_by_isbn_exact():
    """Search books by exact ISBN (must match exactly)."""
    results = search_books_in_catalog("9780451524935", "isbn")

    assert isinstance(results, list)
    assert len(results) == 1
    assert results[0]['title'] == "1984"
test 4:
def test_search_books_by_isbn_partial_no_match():
    """Partial ISBN search should return no results."""
    results = search_books_in_catalog("978045", "isbn")

    assert isinstance(results, list)
    assert len(results) == 0
test 5:
def test_search_books_invalid_type():
    """Invalid search type should return empty list."""
    results = search_books_in_catalog("Mockingbird", "genre")  # Invalid type

    assert isinstance(results, list)
    assert len(results) == 0

test 6:
def test_search_books_multiple_title_matches():
    """Test when multiple books match the title search term."""
    from database import insert_book

    insert_book("War and Peace", "Leo Tolstoy", "1234567890124", 2, 2)
    insert_book("The Art of War", "Sun Tzu", "1234567890125", 1, 1)

    results = search_books_in_catalog("war", "title")

    titles = [book['title'] for book in results]

    assert "War and Peace" in titles
    assert "The Art of War" in titles
    assert len(results) >= 2

get_patron_status_report:
prompt:
now generate tests for the following function: (get_patron_status_report)
with these requirements: R7: Patron Status Report The system shall display patron status for a particular patron that includes the following: - Currently borrowed books with due dates - Total late fees owed - Number of books currently borrowed - Borrowing history
this is an example test case: (patron_status_report_no_history)

test 1:
def test_get_patron_status_no_borrow_records():
    """Patron has no borrow history."""
    patron_id = "900000"
    report = get_patron_status_report(patron_id)

    assert report['patron_id'] == patron_id
    assert report['books_currently_borrowed'] == 0
    assert report['total_late_fees'] == 0.0
    assert isinstance(report['currently_borrowed_books'], list)
    assert isinstance(report['borrowing_history'], list)
    assert len(report['currently_borrowed_books']) == 0
    assert len(report['borrowing_history']) == 0
test 2:
def test_get_patron_status_with_current_borrow():
    """Patron currently has a book borrowed, not overdue."""
    patron_id = "900001"
    book_id = 1
    borrow_date = datetime.now() - timedelta(days=5)
    due_date = borrow_date + timedelta(days=14)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    report = get_patron_status_report(patron_id)

    assert report['books_currently_borrowed'] == 1
    assert report['total_late_fees'] == 0.0
    assert len(report['currently_borrowed_books']) == 1

    current = report['currently_borrowed_books'][0]
    assert current['book_id'] == book_id
    assert current['is_overdue'] == False
    assert current['late_fee'] == 0.0
test 3:
def test_get_patron_status_with_overdue_book():
    """Patron currently has an overdue book."""
    patron_id = "900002"
    book_id = 2
    borrow_date = datetime.now() - timedelta(days=20)  # 6 days overdue
    due_date = borrow_date + timedelta(days=14)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)

    report = get_patron_status_report(patron_id)

    assert report['books_currently_borrowed'] == 1
    assert len(report['currently_borrowed_books']) == 1

    current = report['currently_borrowed_books'][0]
    assert current['is_overdue'] == True
    assert current['days_overdue'] == 6
    assert current['late_fee'] == round(6 * 0.5, 2)
    assert report['total_late_fees'] == round(6 * 0.5, 2)
test 4:
def test_get_patron_status_with_returned_book():
    """Returned books should appear in history, not in current borrows."""
    patron_id = "900003"
    book_id = 3
    borrow_date = datetime.now() - timedelta(days=20)
    due_date = borrow_date + timedelta(days=14)
    return_date = datetime.now() - timedelta(days=1)

    insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    update_book_availability(book_id, -1)
    update_borrow_record_return_date(patron_id, book_id, return_date)
    update_book_availability(book_id, +1)

    report = get_patron_status_report(patron_id)

    assert report['books_currently_borrowed'] == 0
    assert report['total_late_fees'] == 0.0
    assert len(report['currently_borrowed_books']) == 0
    assert len(report['borrowing_history']) >= 1

    history_entry = report['borrowing_history'][0]
    assert history_entry['return_date'] is not None
test 5:
def test_get_patron_status_multiple_books():
    """Check aggregate late fee and multiple borrowed books."""
    patron_id = "900004"
    
    # Book 1: On time
    book_id_1 = 1
    borrow_date_1 = datetime.now() - timedelta(days=5)
    due_date_1 = borrow_date_1 + timedelta(days=14)

    # Book 2: 10 days overdue
    book_id_2 = 2
    borrow_date_2 = datetime.now() - timedelta(days=24)
    due_date_2 = borrow_date_2 + timedelta(days=14)

    insert_borrow_record(patron_id, book_id_1, borrow_date_1, due_date_1)
    insert_borrow_record(patron_id, book_id_2, borrow_date_2, due_date_2)
    update_book_availability(book_id_1, -1)
    update_book_availability(book_id_2, -1)

    report = get_patron_status_report(patron_id)

    assert report['books_currently_borrowed'] == 2
    assert len(report['currently_borrowed_books']) == 2

    overdue_book = [b for b in report['currently_borrowed_books'] if b['book_id'] == book_id_2][0]
    assert overdue_book['is_overdue'] == True
    assert overdue_book['days_overdue'] >= 10

    # Fee: 7 * $0.5 + 3 * $1.0 = $6.5
    assert round(report['total_late_fees'], 2) == round((7 * 0.5) + (3 * 1.0), 2)



Test Case Analysis:
overall the test cases generated by ChatGPT were of a higher quality than the test cases written by me. The test cases that ChatGPT generated were more thorough when checking each output of the test cases was returning the expected value. On average the AI generated cases used more asserts to confirm each result in each test scenario. The AI also provided more coverage than the hand written test cases. the AI had to be limited to providing 5 test cases for each function or else it would generate far more test cases than were needed for the purposes of this assignment. 



