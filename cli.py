# GenAI acknowledgement:
# I acknowledge the use of ChatGPT (version Astra 6, OpenAI, https://chatgpt.com/)
# and Claude (Claude Opus 5.5, Anthropic, https://claude.ai/) to review a
# draft of my work and provide feedback.

from library_core import LibraryManager
from library_core import Book, LibraryManager

BOOKS = "books.txt"
MEMBERS= "members.txt"
LOANS = "loans.txt"

def show_book(book):
    """Show detials of book"""
    print(f'ISBN: {book.ISBN} | title: {book.title} | author: {book.author} | genre: {book.genre}| year: {book.year} | avaliable_copies: {book.avaliable_copies} / {book.total_copies} avaliable.  ')

def add_book_option(lib):
    """Gets book details, adds to library"""
    ISBN = get_non_empty_input("ISBN: ")
    title = get_non_empty_input("title: ")
    author = get_non_empty_input("author: ")
    genre = get_non_empty_input("genre: ")
    year = get_whole_no("year: ",0)
    copies = get_whole_no("copies: ",0)

    try: 
        book = Book(ISBN, title, author, genre, year, copies)
    except ValueError as error:
        print(f"Couldn't add book: {error}")
        return

    success,message = lib.add_book(book)
    print(message)

    if success:
        save(lib)

def view_book_options(lib):
    """Shows all books currently in library"""
    if not lib.books:
        print("No books found")
        return
    
    for book in lib.books:
        show_book(book)


def get_non_empty_input(prompt):
    """Keeps asking the user for text, until something is entered."""
    while True:
        answer = input(prompt).strip()
        if answer != "":
            return answer
        print("Please enter, answer cannot be blank")

def get_whole_no(prompt, minimum=None):
    """Keeps asking for a whole number; check it meets the minimum if there is a minimum."""
    while True:
        answer = input(prompt).strip()

        try:
            number = int(answer)
        except ValueError:
            print("Please enter a valid whole number: ")
            continue

        if minimum is not None and number < minimum:
            print(f"Enter a number of at leastm {minimum}, Thanks") 
            continue   

        return number

def save(lib):
    """saves all data, warns if it fails else rerturns if it worked"""
    success, message = lib.save_data(BOOKS, MEMBERS, LOANS)

    if not success:
        print(f'Error: change message cant be saved: {message}')

    return success
    


def books_menu(lib):
    """loops the menu options until the user reverts"""
    while True:
        print("\nBooks")
        print("1. Add a book")
        print("2. View books")
        print("3. Search books")
        print("4. Remove a book")
        print("5. Update copies")
        print("6. Back")

        answer = input("Enter a command: ").strip()

        if answer == "1":
            add_book_option(lib)
        elif answer == "2":
            view_book_options(lib)
        elif answer == "3":
            search_books_option(lib)
        elif answer == "4":
            remove_book_option(lib)
        elif answer == "5":
            update_copies_option(lib)
        elif answer == "6":
            return

        else:
            print("Try again")

        
def convert_member_id(prompt):
    """Get member ID and converts it"""
    answer = get_non_empty_input(prompt)
    return answer.upper()

def show_member(member):
    """Show details of a member ID and convert it"""
    print(f'ID: {member.member_id} | Name: {member.name} | email: {member.email}')

def show_loan(loan):
    """show detials of loan"""
    if loan.check_overdue():
        status = "OVERDUE"
    elif loan.is_active:
        status = "Active"
    else:
        status = "Returned"

    print(f'title: {loan.book.title} | member: {loan.user.name} | loan: {loan.loan_date} | due date: {loan.due_date} | Status: {status}')

def add_member_option(lib):
    """Gets member detials, adding them to library"""
    name = get_non_empty_input("Name: ")
    email = get_non_empty_input("Email: ")

    success, message, user = lib.create_user(name, email)
    print(message)

    if success:
        save(lib)
        print(f'Member ID: {user.member_id}')

def view_members_option(lib):
    """ show all members in library"""
    if not lib.users:
        print("No members found")
        return
    for member in lib.users:
        show_member(member)

def search_member_option(lib):
    """finds member using their ID"""
    member_id = convert_member_id("Member ID: ")
    member = lib.search_user(member_id)

    if member is None:
        print("Member not found")
    else:
        show_member(member)

def member_loans_option(lib):
    """shows all loans belonging to a member"""
    member_id = convert_member_id("Member ID: ")

    if lib.search_user(member_id) is None:
        print("Member not found")
        return
    
    loans = lib.get_user_loans(member_id)

    if not loans:
        print("member has no loans")
        return
    
    for loan in loans:
        show_loan(loan)

def get_member_and_isbn():
    """asks for member ID + ISBN, but returns both"""
    member_id = convert_member_id("Member ID: ")
    ISBN = get_non_empty_input("ISBN: ")

    return member_id, ISBN

def borrow_option(lib):
    """allows members to borrow a book"""
    member_id, ISBN = get_member_and_isbn()

    member = lib.search_user(member_id)

    if member is None:
        print("Member not found")
        return
    book  = lib.find_book(ISBN)

    if book is None:
        print("Book not found")
        return
    
    success, message, loan = lib.borrow_book(member, book)
    print(message)

    if success:
        save(lib)

        print(f'Due date: {loan.due_date}')

def return_option(lib):
    """returns a book borrowed by a member"""
    member_id, ISBN = get_member_and_isbn()
    loan = lib.find_active_loan(member_id, ISBN)

    if loan is None:
        print("no active loan found")
        return
    
    was_overdue = loan.check_overdue()

    success, message = lib.return_book(loan)
    print(message)

    if success:
        save(lib)
        
        if was_overdue:
            print(f'Book returned late')

def renew_option(lib):
    """renew an active loan"""

    member_id, ISBN = get_member_and_isbn()
    loan = lib.find_active_loan(member_id, ISBN)

    if loan is None:
        print("no active oan found")
        return

    success, message = lib.renew_loan(loan)
    print(message)

    if success:
        save(lib)

        print(f'New due date: {loan.due_date}')


def overdue_option(lib):
    """Shows all overdue loans, starting with the oldest"""
    overdue_loans = lib.get_overdue_loans()

    if not overdue_loans:
        print("No overdue loans")
        return
    
    for loan in overdue_loans:
        show_loan(loan)


def loans_menu(lib):
    """loops the menu options until the user reverts"""
    while True:
        print("\nLoans")
        print("1. Borrow a book")
        print("2. Return a book")
        print("3. Renew a loan")
        print("4. Overdue loans")
        print("5. Back")

        answer = input("Enter a command: ").strip()

        if answer == "1":
            borrow_option(lib)
        elif answer == "2":
            return_option(lib)
        elif answer == "3":
            renew_option(lib)
        elif answer == "4":
            overdue_option(lib)
        elif answer == "5":
            return
        else:
            print("Try again")







def search_books_option(lib):
    """Lets user search for a book by title or ISBN"""
    print("1 - seach by title")
    print("2 - seach by ISBN")

    answer = input("Enter a command: ").strip()

    if answer == "1":
        title=get_non_empty_input("Title, or the first few characters: ")
        found_books = lib.search_book(title)

        if not found_books:
            print("No matching books")
            return
        
        for book in found_books:
            show_book(book)

    elif answer == "2":
        ISBN = get_non_empty_input("ISBN: ")
        book = lib.find_book(ISBN)

        if book is None:
            print("Book not found")
        else:
            show_book(book)

    else:
        print("try again")

def remove_book_option(lib):
    """Removes a book, via its ISBN"""
    ISBN = get_non_empty_input("ISBN: ")
    success, message = lib.remove_book(ISBN)
    print(message)

    if success:
        save(lib)


def update_copies_option(lib):
    """Allows the user to up or down the copies"""
    ISBN = get_non_empty_input("ISBN: ")
    book = lib.find_book(ISBN)

    if book is None:
        print("Book not found")
        return
    
    show_book(book)

    change = get_whole_no("Change in copies: ")
    success, message = book.update_quantity(change)

    print(message)

    if success:
        save(lib)

        show_book(book)

def members_menu(lib):
    """loops the menu options until the user reverts"""
    while True:
        print("\nMembers")
        print("1. Add a member")
        print("2. View members")
        print("3. Search member")
        print("4. View member loans")
        print("5. Back")

        answer = input("Enter a command: ").strip()

        if answer == "1":
            add_member_option(lib)
        elif answer == "2":
            view_members_option(lib)
        elif answer == "3":
            search_member_option(lib)
        elif answer == "4":
            member_loans_option(lib)
        elif answer == "5":
            return
        else:
            print("Try again")



def main():
    """Loads the saved data and runs the main menu loop"""
    lib = LibraryManager()
    success, message = lib.load_data(BOOKS, MEMBERS, LOANS)
    print(message)

    while True:
        print("\nLibrary Management System")
        print("1. Books")
        print("2. Members")
        print("3. Loans")
        print("4. Save and exit")

        choice = str(input("Enter a command: ")).strip()

        if choice == "1":
            books_menu(lib)
        elif choice == "2":
            members_menu(lib)
        elif choice == "3":
            loans_menu(lib)
        elif choice == "4":
            if save(lib):
                print("Data saved.. Closing..")
                break
        else:
            print("Try again")


if __name__ == "__main__":
    main()




