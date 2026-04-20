
import sqlite3

def create_database():
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()

    # Create Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')

    # Create Books Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            copies INTEGER NOT NULL
        )
    ''')

    # Create Transactions Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            book_id INTEGER,
            status TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (book_id) REFERENCES books(book_id)
        )
    ''')

    conn.commit()
    conn.close()

create_database()

# user management ***************************************************************

def add_user(name, password, role):
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO users (name, password, role) VALUES (?, ?, ?)', (name, password, role))
    conn.commit()
    conn.close()

def delete_user(user_id):
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM users WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

# booking ***************************************************************************

def add_book(title, author, copies):
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO books (title, author, copies) VALUES (?, ?, ?)', (title, author, copies))
    conn.commit()
    conn.close()

def view_books():
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM books')
    books = cursor.fetchall()
    conn.close()
    return books

def delete_book(book_id):
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM books WHERE book_id = ?', (book_id,))
    conn.commit()
    conn.close()

# borrow and return ********************************************************

def request_book(user_id, book_id):
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()

    # Check if the book is available
    cursor.execute('SELECT copies FROM books WHERE book_id = ?', (book_id,))
    copies = cursor.fetchone()

    if copies and copies[0] > 0:
        cursor.execute('INSERT INTO transactions (user_id, book_id, status) VALUES (?, ?, ?)', (user_id, book_id, 'issued'))
        cursor.execute('UPDATE books SET copies = copies - 1 WHERE book_id = ?', (book_id,))
        conn.commit()
        result = "Book issued successfully."
    else:
        result = "Book not available."

    conn.close()
    return result

def return_book(transaction_id):
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()

    cursor.execute('SELECT book_id FROM transactions WHERE transaction_id = ?', (transaction_id,))
    book_id = cursor.fetchone()

    if book_id:
        cursor.execute('DELETE FROM transactions WHERE transaction_id = ?', (transaction_id,))
        cursor.execute('UPDATE books SET copies = copies + 1 WHERE book_id = ?', (book_id[0],))
        conn.commit()
        result = "Book returned successfully."
    else:
        result = "Transaction not found."

    conn.close()
    return result

# report generation ***************************************************************

def most_issued_books():
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT books.title, COUNT(transactions.book_id) as issue_count
        FROM transactions
        JOIN books ON transactions.book_id = books.book_id
        GROUP BY transactions.book_id
        ORDER BY issue_count DESC
    ''')
    results = cursor.fetchall()
    return results

def view_all_users():
    conn = sqlite3.connect('library_management.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users')
    users = cursor.fetchall()
    conn.close()
    return users

# def view_all_books():
#     conn = sqlite3.connect('library_management.db')
#     cursor = conn.cursor()
#     cursor.execute('SELECT * FROM books')
#     books = cursor.fetchall()
#     conn.close()
#     return books

def print_table(data, headers):
    # Print the table header
    print(f"{headers[0]:<20} {headers[1]:<20} {headers[2]:<20} {headers[3]:<20}")
    print('-' * 80)

    # Print the table rows
    for row in data:
        print(f"{row[0]:<20} {row[1]:<20} {row[2]:<20} {row[3]:<20}")

def main():
    while True:
        print("\nLibrary Management System")
        print("1. Add User")
        print("2. Delete User")
        print("3. Add Book")
        print("4. View Books")
        print("5. Delete Book")
        print("6. Request Book")
        print("7. Return Book")
        print("8. Most Issued Books")
        print("9. View All Users")
        # print("10. View All Books")
        print("10. Exit")

        choice = input("Enter your choice: ")

        if choice == '1':
            name = input("Enter name: ")
            password = input("Enter password: ")
            role = input("Enter role (admin/student/librarian): ")
            add_user(name, password, role)
            print("User added successfully.")

        elif choice == '2':
            user_id = int(input("Enter user ID to delete: "))
            delete_user(user_id)
            print("User deleted successfully.")

        elif choice == '3':
            title = input("Enter book title: ")
            author = input("Enter book author: ")
            copies = int(input("Enter number of copies: "))
            add_book(title, author, copies)
            print("Book added successfully.")

        elif choice == '4':
            books = view_books()
            print("Books in the catalog:")
            for book in books:
                print(f"ID: {book[0]}, Title: {book[1]}, Author: {book[2]}, Copies: {book[3]}")

        elif choice == '5':
            book_id = int(input("Enter book ID to delete: "))
            delete_book(book_id)
            print("Book deleted successfully.")

        elif choice == '6':
            user_id = int(input("Enter your user ID: "))
            book_id = int(input("Enter book ID to request: "))
            result = request_book(user_id, book_id)
            print(result)

        elif choice == '7':
            transaction_id = int(input("Enter transaction ID to return: "))
            result = return_book(transaction_id)
            print(result)

        elif choice == '8':
            print("Most Issued Books:")
            books = most_issued_books()
            for book in books:
                print(f"Title: {book[0]}, Issued Count: {book[1]}")

        elif choice == '9':
            users = view_all_users()
            print_table(users, ('User ID', 'Name', 'Password', 'Role'))

        # elif choice == '10':
        #     books = view_all_books()
        #     print_table(books, ('Book ID', 'Title', 'Author', 'Copies'))

        elif choice == '10':
            print("Exiting...")
            break

        else:
             print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
