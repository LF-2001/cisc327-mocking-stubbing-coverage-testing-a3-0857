"""
Library Service Module - Business Logic Functions
Contains all the core business logic for the Library Management System
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from database import (
    get_book_by_id, get_book_by_isbn, get_patron_borrow_count,
    insert_book, insert_borrow_record, update_book_availability,
    update_borrow_record_return_date, get_all_books, get_patron_borrowed_books, get_db_connection
)
from services.payment_service import PaymentGateway

def add_book_to_catalog(title: str, author: str, isbn: str, total_copies: int) -> Tuple[bool, str]:
    """
    Add a new book to the catalog.
    Implements R1: Book Catalog Management
    
    Args:
        title: Book title (max 200 chars)
        author: Book author (max 100 chars)
        isbn: 13-digit ISBN
        total_copies: Number of copies (positive integer)
        
    Returns:
        tuple: (success: bool, message: str)
    """
    # Input validation
    if not title or not title.strip():
        return False, "Title is required."
    
    if len(title.strip()) > 200:
        return False, "Title must be less than 200 characters."
    
    if not author or not author.strip():
        return False, "Author is required."
    
    if len(author.strip()) > 100:
        return False, "Author must be less than 100 characters."
    
    if len(isbn) != 13:
        return False, "ISBN must be exactly 13 digits."
    
    if not isinstance(total_copies, int) or total_copies <= 0:
        return False, "Total copies must be a positive integer."
    
    # Check for duplicate ISBN
    existing = get_book_by_isbn(isbn)
    if existing:
        return False, "A book with this ISBN already exists."
    
    # Insert new book
    success = insert_book(title.strip(), author.strip(), isbn, total_copies, total_copies)
    if success:
        return True, f'Book "{title.strip()}" has been successfully added to the catalog.'
    else:
        return False, "Database error occurred while adding the book."

def borrow_book_by_patron(patron_id: str, book_id: int) -> Tuple[bool, str]:
    """
    Allow a patron to borrow a book.
    Implements R3 as per requirements  
    
    Args:
        patron_id: 6-digit library card ID
        book_id: ID of the book to borrow
        
    Returns:
        tuple: (success: bool, message: str)
    """
    if not patron_id or not patron_id.isdigit() or len(patron_id) != 6:
        return False, "Invalid patron ID. Must be exactly 6 digits."
    

    book = get_book_by_id(book_id)
    if not book:
        return False, "Book not found."
    
    if book['available_copies'] <= 0:
        return False, "This book is currently not available."
    
    # Check patron's current borrowed books count
    current_borrowed = get_patron_borrow_count(patron_id)
    
    if current_borrowed > 5:
        return False, "You have reached the maximum borrowing limit of 5 books."
    
    # Create borrow record
    borrow_date = datetime.now()
    due_date = borrow_date + timedelta(days=14)
    
    # Insert borrow record and update availability
    borrow_success = insert_borrow_record(patron_id, book_id, borrow_date, due_date)
    if not borrow_success:
        return False, "Database error occurred while creating borrow record."
    
    availability_success = update_book_availability(book_id, -1)
    if not availability_success:
        return False, "Database error occurred while updating book availability."
    
    return True, f'Successfully borrowed "{book["title"]}". Due date: {due_date.strftime("%Y-%m-%d")}.'

def return_book_by_patron(patron_id: str, book_id: int) -> Tuple[bool, str]:
   
    if not patron_id or not patron_id.isdigit() or len(patron_id) != 6:
        return False, "Invalid patron ID. Must be exactly 6 digits."
    
    
    book = get_book_by_id(book_id)
    if not book:
        return False, "Book not found."
    
    
    borrowed_books = get_patron_borrowed_books(patron_id)
    is_borrowed = False
    for book in borrowed_books:
        if book['book_id'] == book_id:
            is_borrowed = True
    
    if not is_borrowed:
        return False, "Book not borrowed by this patron"
    
    late_fee = calculate_late_fee_for_book(patron_id, book_id)
    fee_amount = late_fee.get('fee_amount', 0.0)
    days_overdue = late_fee.get('days_overdue', 0)
    
    return_success = update_borrow_record_return_date(patron_id, book_id, datetime.now())
    if not return_success:
        return False, "Error in updating return date in database"
    
    availability_success = update_book_availability(book_id, +1)
    if not availability_success:
        return False, "Database error occurred while updating book availability."

    
    if fee_amount > 0 and days_overdue > 0:
        return True, f"Book returned successfully. Late fee: ${fee_amount} for {days_overdue} day(s) overdue."
    else:
        return True, "Book returned successfully, no late fees"


def calculate_late_fee_for_book(patron_id: str, book_id: int) -> Dict:
    
    conn = get_db_connection()
    record = conn.execute('''
        SELECT borrow_date, due_date, return_date
        FROM borrow_records
        WHERE patron_id = ? AND book_id = ? AND return_date IS NULL
    ''', (patron_id, book_id)).fetchone()
    conn.close()

    if not record:
        return {
            'fee_amount': 0.00,
            'days_overdue': 0,
            'status': 'No active borrow record found for this patron and book.'
        }
    
    due_date = datetime.fromisoformat(record['due_date'])
    now = datetime.now()

    if now <= due_date:
        return {
            'fee_amount': 0.0,
            'days_overdue': 0,
            'status': 'Book is not overdue'
        }

    days_overdue = (now - due_date).days

    if days_overdue <= 7:
        fee = days_overdue * 0.50
    else:
        fee = (7 * 0.50) + ((days_overdue - 7) * 1.00)

    fee = min(fee, 15.00) 

    return {
        'fee_amount': fee,
        'days_overdue': days_overdue,
        'status': 'Late fee calculated successfully'
    }

def search_books_in_catalog(search_term: str, search_type: str) -> List[Dict]:
    conn = get_db_connection()

    
    search_type = search_type.lower()

    if search_type == 'title':
        query = '''
            SELECT * FROM books
            WHERE LOWER(title) LIKE ?
            ORDER BY title
        '''
        args = (f"%{search_term.lower()}%",)

    elif search_type == 'author':
        query = '''
            SELECT * FROM books
            WHERE LOWER(author) LIKE ?
            ORDER BY title
        '''
        args = (f"%{search_term.lower()}%",)

    elif search_type == 'isbn':
        query = '''
            SELECT * FROM books
            WHERE isbn = ?
        '''
        args = (search_term,)

    else:
        conn.close()
        return []  

    results = conn.execute(query, args).fetchall()
    conn.close()

    return [dict(row) for row in results]

def get_patron_status_report(patron_id: str) -> Dict:
    conn = get_db_connection()

    current_records = conn.execute('''
        SELECT br.*, b.title, b.author
        FROM borrow_records br
        JOIN books b ON br.book_id = b.id
        WHERE br.patron_id = ? AND br.return_date IS NULL
        ORDER BY br.due_date
    ''', (patron_id,)).fetchall()

    current_borrowed = []
    total_late_fees = 0.0
    now = datetime.now()

    for rec in current_records:
        due_date = datetime.fromisoformat(rec['due_date'])
        days_overdue = (now - due_date).days if now > due_date else 0

        if days_overdue > 0:
            if days_overdue <= 7:
                fee = days_overdue * 0.50
            else:
                fee = (7 * 0.50) + ((days_overdue - 7) * 1.00)
            fee = min(fee, 15.00)
            total_late_fees += fee
        else:
            days_overdue = 0
            fee = 0.0

        current_borrowed.append({
            'book_id': rec['book_id'],
            'title': rec['title'],
            'author': rec['author'],
            'borrow_date': rec['borrow_date'],
            'due_date': rec['due_date'],
            'is_overdue': days_overdue > 0,
            'days_overdue': days_overdue,
            'late_fee': round(fee, 2)
        })

    num_currently_borrowed = len(current_borrowed)

    history_records = conn.execute('''
        SELECT br.*, b.title, b.author
        FROM borrow_records br
        JOIN books b ON br.book_id = b.id
        WHERE br.patron_id = ?
        ORDER BY br.borrow_date DESC
    ''', (patron_id,)).fetchall()

    borrowing_history = []
    for rec in history_records:
        borrowing_history.append({
            'book_id': rec['book_id'],
            'title': rec['title'],
            'author': rec['author'],
            'borrow_date': rec['borrow_date'],
            'due_date': rec['due_date'],
            'return_date': rec['return_date']
        })

    conn.close()

    return {
        'patron_id': patron_id,
        'currently_borrowed_books': current_borrowed,
        'total_late_fees': round(total_late_fees, 2),
        'books_currently_borrowed': num_currently_borrowed,
        'borrowing_history': borrowing_history
    }

def pay_late_fees(patron_id: str, book_id: int, payment_gateway: PaymentGateway = None) -> Tuple[bool, str, Optional[str]]:
    """
    Process payment for late fees using external payment gateway.
    
    NEW FEATURE FOR ASSIGNMENT 3: Demonstrates need for mocking/stubbing
    This function depends on an external payment service that should be mocked in tests.
    
    Args:
        patron_id: 6-digit library card ID
        book_id: ID of the book with late fees
        payment_gateway: Payment gateway instance (injectable for testing)
        
    Returns:
        tuple: (success: bool, message: str, transaction_id: Optional[str])
        
    Example for you to mock:
        # In tests, mock the payment gateway:
        mock_gateway = Mock(spec=PaymentGateway)
        mock_gateway.process_payment.return_value = (True, "txn_123", "Success")
        success, msg, txn = pay_late_fees("123456", 1, mock_gateway)
    """
    # Validate patron ID
    if not patron_id or not patron_id.isdigit() or len(patron_id) != 6:
        return False, "Invalid patron ID. Must be exactly 6 digits.", None
    
    # Calculate late fee first
    fee_info = calculate_late_fee_for_book(patron_id, book_id)
    
    # Check if there's a fee to pay
    if not fee_info or 'fee_amount' not in fee_info:
        return False, "Unable to calculate late fees.", None
    
    fee_amount = fee_info.get('fee_amount', 0.0)
    
    if fee_amount <= 0:
        return False, "No late fees to pay for this book.", None
    
    # Get book details for payment description
    book = get_book_by_id(book_id)
    if not book:
        return False, "Book not found.", None
    
    # Use provided gateway or create new one
    if payment_gateway is None:
        payment_gateway = PaymentGateway()
    
    # Process payment through external gateway
    # THIS IS WHAT YOU SHOULD MOCK IN THEIR TESTS!
    try:
        success, transaction_id, message = payment_gateway.process_payment(
            patron_id=patron_id,
            amount=fee_amount,
            description=f"Late fees for '{book['title']}'"
        )
        
        if success:
            return True, f"Payment successful! {message}", transaction_id
        else:
            return False, f"Payment failed: {message}", None
            
    except Exception as e:
        # Handle payment gateway errors
        return False, f"Payment processing error: {str(e)}", None
    

def refund_late_fee_payment(transaction_id: str, amount: float, payment_gateway: PaymentGateway = None) -> Tuple[bool, str]:
    """
    Refund a late fee payment (e.g., if book was returned on time but fees were charged in error).
    
    NEW FEATURE FOR ASSIGNMENT 3: Another function requiring mocking
    
    Args:
        transaction_id: Original transaction ID to refund
        amount: Amount to refund
        payment_gateway: Payment gateway instance (injectable for testing)
        
    Returns:
        tuple: (success: bool, message: str)
    """
    # Validate inputs
    if not transaction_id or not transaction_id.startswith("txn_"):
        return False, "Invalid transaction ID."
    
    if amount <= 0:
        return False, "Refund amount must be greater than 0."
    
    if amount > 15.00:  # Maximum late fee per book
        return False, "Refund amount exceeds maximum late fee."
    
    # Use provided gateway or create new one
    if payment_gateway is None:
        payment_gateway = PaymentGateway()
    
    # Process refund through external gateway
    # THIS IS WHAT YOU SHOULD MOCK IN YOUR TESTS!
    try:
        success, message = payment_gateway.refund_payment(transaction_id, amount)
        
        if success:
            return True, message
        else:
            return False, f"Refund failed: {message}"
            
    except Exception as e:
        return False, f"Refund processing error: {str(e)}"