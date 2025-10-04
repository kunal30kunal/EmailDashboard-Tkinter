# backend/dummy_data.py
def get_dummy_emails(start_date, end_date):
    """Return a list of dummy emails"""
    dummy = [
        {"name": "Alice", "email": "alice@example.com", "subject": "Project Update", "body": "Hello, here is the update..."},
        {"name": "Bob", "email": "bob@example.com", "subject": "Meeting Reminder", "body": "Don’t forget our meeting tomorrow."},
        {"name": "Charlie", "email": "charlie@example.com", "subject": "Invoice Attached", "body": "Please find attached invoice for last month..."}
    ]
    return dummy
