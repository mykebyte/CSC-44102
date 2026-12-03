# GenAI acknowledgement:
# I acknowledge the use of ChatGPT (version Astra 6, OpenAI, https://chatgpt.com/)
# and Claude (Claude Opus 5.5, Anthropic, https://claude.ai/) to review a
# draft of my work and provide feedback.


import tkinter as tk
from tkinter import ttk, messagebox

from library_core import LibraryManager, Book

BOOKS = "books.txt"
MEMBERS = "members.txt"
LOANS = "loans.txt"

class LibraryApp(tk.Frame):
    """Main window for library system
    
    class structure from: https://docs.python.org/3/library/tkinter.html"""

    def __init__(self, master=None):
        tk.Frame.__init__(self, master)

        self.lib = LibraryManager()

        self.grid()

        self.loaded = self.load()
        if not self.loaded:
            return

        self.create_widgets()




        #save data when window is closed
        master.protocol("WM_DELETE_WINDOW", self.close_app)

    def create_widgets(self):
        """sets up tabs for books, members and loans"""

        notebook = ttk.Notebook(self)
        notebook.grid(row=0, column=0, padx=10, pady=10)

        ##### TAB SEPERATING #####
        
        self.book_tab = ttk.Frame(notebook, padding=10)
        self.members_tab = ttk.Frame(notebook, padding=10)
        self.loans_tab = ttk.Frame(notebook, padding=10)

        ##### ADDING TABS #####

        notebook.add(self.book_tab, text="Books")
        notebook.add(self.members_tab, text="Members")
        notebook.add(self.loans_tab, text="Loans")

        self.create_books_tab()
        self.create_members_tab()
        self.create_loans_tab()

    def load(self):
        """loads saved books, members and loans"""

        success, message = self.lib.load_data(BOOKS, MEMBERS, LOANS)

        if success:
            messagebox.showinfo("Data loaded", message)
        else:
            messagebox.showerror("Load failed", message)
        return success

    def save(self):
        """saves my library data"""

        success, message = self.lib.save_data(BOOKS, MEMBERS, LOANS)

        if not success:
            messagebox.showerror("Save failed", message)
        return success

    def close_app(self):
        """saves before closing window """

        if self.save():
            self.master.destroy()     

        ### HELPERS ###

    def show_result(self, title, success, message):
        """Helps find if an action successful or not"""

        if success:
            messagebox.showinfo(title, message)
        else:
            messagebox.showerror(title, message) 

        return success

    def read_text(self, entry, field):
        """read text from input, + check its not empty"""
        #returns None instead of looping, like CLI does, - a loop waiting for input just blocks teh Tkinter event loop
        val = entry.get().strip()

        if not val:
            messagebox.showerror(f"invalid input: ", f"{field} cant be blank")
            return None
        return val

    def read_whole_no(self, entry, field,minimum=None):
        """Reads a whole number & checks it meets the minimum requirements"""
        #returns None on bad input, so window doesnt freeze
        val = self.read_text(entry, field)

        if val is None:
            return None
        
        try:
            no = int(val)
        except ValueError:
            messagebox.showerror(f"invalid input", f"{field} must be whole no. ")
            return None

        if minimum is not None and no < minimum:
            messagebox.showerror(f"invalid input", f"{field} must be at least: {minimum}")
            return None
        
        return no
    
    def read_member_id(self, entry):
        """read ID, convert to uppercase"""
        member_id = self.read_text(entry, "Member ID")

        if member_id is None:
            return None
        
        return member_id.upper()
    
    def after_change(self):
        """save the data and updates books table"""

        if self.save():
            self.refresh_books()
            self.refresh_members()
            self.refresh_loans()

            return True
        

        return False
            
            
            
        
            
    def make_entry(self, parent, text, row, column, width=25):
        """creates label + entry box"""

        ttk.Label(parent, text=text).grid( row=row, column=column,padx=5,pady=3,sticky="w")
        entry = ttk.Entry(parent, width=width)
        entry.grid(row=row,column=column+1,padx=5,pady=3)

        return entry 

    def create_loans_tab(self):
        """Creates the loans tab with member id and ISBN entry boxes with buttons, and a table which displays the loan detials"""

        form= ttk.Frame(self.loans_tab)
        form.grid(row = 0, column = 0, sticky = "w")

        self.loan_member_entry = self.make_entry(form,  "Member ID", 0, 0)
        self.loan_isbn_entry = self.make_entry(form, "ISBN", 0, 2, 15)

        buttons =ttk.Frame(self.loans_tab)

        buttons.grid(row= 1, column = 0, sticky = "w", pady =10)

        ttk.Button(buttons, text=  "Borrow", command=self.borrow_loan_clicked).grid(row =0, column=0, padx= 5)
        ttk.Button(buttons, text = "Return", command=self.return_loan_clicked).grid(row =0, column=1, padx= 5)
        ttk.Button(buttons, text = "Renew", command=self.renew_loan_clicked).grid(row =0, column=2, padx= 5)


        ttk.Button(buttons, text = "Member's loans",command=self.member_loans_clicked).grid(row =0, column=3, padx= 5)
        ttk.Button(buttons, text = "Overdue",command=self.overdue_loans_clicked).grid(row =0, column=4, padx= 5)
        ttk.Button(buttons, text = "Show all", command = self.refresh_loans).grid(row =0, column=5, padx= 5)

        table_frame = ttk.Frame(self.loans_tab)
        table_frame.grid(row =2, column=0, sticky="nsew")

        columns = ("member_id", "name", "ISBN", "title", "loan_date", "due_date", "renewals", "status")

        self.loans_table = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)

        headings = {
            "member_id":        ("Member ID", 90),
            "name":             ("Name", 120),
            "ISBN":             ("ISBN", 90),
            "title":            ("Title", 160),
            "loan_date":         ("Loan date", 100),
            "due_date":          ("Due date", 100),
            "renewals":          ("Renewals", 80),
            "status":           ("Status", 90)
        }

        for column in columns:
            name, width =headings[column]
            self.loans_table.heading(column, text = name)
            self.loans_table.column(column, width = width)

        scrollbar = ttk.Scrollbar(table_frame, orient = "vertical",command = self.loans_table.yview)

        self.loans_table.configure(yscrollcommand=scrollbar.set)

        self.loans_table.grid(row = 0, column = 0, sticky="nsew")
        scrollbar.grid(row =0, column=1, sticky="ns")

        self.refresh_loans()    

    def create_books_tab(self):
        """creates the book form buttons and table"""

        form = ttk.Frame(self.book_tab)
        form.grid(row=0, column=0, sticky="w")

        self.isbn_entry = self.make_entry(form,     "ISBN",0,0)
        self.title_entry = self.make_entry(form,    "Title",1,0)
        self.author_entry = self.make_entry(form,   "Author",2,0)
        self.genre_entry = self.make_entry(form,    "Genre",0,2,15)
        self.year_entry = self.make_entry(form,     "Year",1,2,15)
        self.copies_entry = self.make_entry(form,   "Copies",2,2,15)
        self.amount_entry = self.make_entry(form,   "Amount",3,2,15)

        buttons = ttk.Frame(self.book_tab)
        buttons.grid(row=1,column=0,sticky="w",pady="10")

        ttk.Button(buttons, text="Add", command= self.add_book_clicked).grid(row=0,column=0, padx=5)
        ttk.Button(buttons, text="Remove", command=self.remove_book_clicked).grid(row=0,column=1, padx=5)

        
        ttk.Button(buttons, text="Change quantity",command = self.change_quantity_clicked).grid(row = 0,column = 2, padx = 5) 
        ttk.Button(buttons, text="Search",command = self.search_books_clicked).grid(row=0,column=3, padx=5) 
        ttk.Button(buttons, text="Show all",command = self.refresh_books).grid(row=0,column=4, padx=5)

        table_frame = ttk.Frame(self.book_tab)
        table_frame.grid(row=2, column=0, sticky="nsew")

        columns = ("isbn", "title", "author", "genre", "year", "available")

        self.books_table = ttk.Treeview(table_frame, columns = columns, show = "headings", height=10)

        headings = {
                "isbn":            ("ISBN", 90),
                "title":           ("Title", 200),
                "author":          ("Author", 140),
                "genre":           ("Genre", 100),
                "year":            ("Year", 60),
                "available":       ("Available", 80)
                }
        
        for column in columns:
            name, width = headings[column]
            self.books_table.heading(column, text=name)
            self.books_table.column(column, width = width)

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical",
            command = self.books_table.yview
        )

        self.books_table.configure(yscrollcommand=scrollbar.set)

        self.books_table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.refresh_books()

    def create_members_tab(self):
        """creates the member form, buttons and table"""

        form=ttk.Frame(self.members_tab)
        form.grid(row=0,column=0, sticky="w")

        self.name_entry = self.make_entry(form, "Name",0,0)
        self.email_entry=self.make_entry(form, "Email",1,0)
        self.member_id_entry = self.make_entry(form, "Member ID",0,2,15)

        # Creates buttons for member actions
        buttons = ttk.Frame(self.members_tab)
        buttons.grid(row = 1,column=0,sticky="w",pady = "10")

        ttk.Button(buttons, text="Create member", command =  self.create_member_clicked).grid(row=0,column = 0, padx = 5)
        ttk.Button(buttons, text="Find member", command = self.find_member_clicked).grid(row=0,column = 1,padx = 5)

        ttk.Button(buttons, text="Show all", command = self.refresh_members).grid(row=0,column=2, padx=5)



        #Creates the member table
        table_frame=ttk.Frame(self.members_tab)
        table_frame.grid(row=2, column=0,sticky = "nsew")

        columns = ("member_id", "name", "email", "loans")

        self.members_table=ttk.Treeview(table_frame, columns=columns,show="headings", height = 10)

        headings = {
            "member_id":    ("Member ID", 100),
            "name":         ("Name", 180),
            "email":         ("Email", 200),
            "loans":         ("Active loans", 100)
        }

        for column in columns:
            name, width = headings[column]
            self.members_table.heading(column,text=name)
            self.members_table.column(column, width = width)

        scrollbar=ttk.Scrollbar(table_frame, orient="vertical", command = self.members_table.yview)

        self.members_table.configure(yscrollcommand = scrollbar.set)

        self.members_table.grid(row = 0,column = 0,sticky = "nsew")
        scrollbar.grid(row = 0, column = 1,sticky = "ns")
        self.refresh_members()


       
    def refresh_books(self, books=None):
        """Updates the table with the current books, sorted by title."""

        if books is None:
            books = self.lib.books

        self.books_table.delete(*self.books_table.get_children())

        for book in sorted(books, key=lambda book: book.title.lower()):
            available = str(book.avaliable_copies) + " / " + str(book.total_copies)

            # Unique ISBN; can be used as teh rows id in table
            self.books_table.insert("", "end", iid=book.ISBN,values=(book.ISBN, book.title, book.author,book.genre, book.year, available))
   
    def refresh_members(self, members=None):
        """updates the members table"""

        if members is None:
            members = self.lib.users

        self.members_table.delete(*self.members_table.get_children())

        # sorts members by their ID
        for user in sorted(members, key=lambda user: user.member_id):
            loans =user.active_loan_count()

            self.members_table.insert("", "end", iid=user.member_id,values=(user.member_id, user.name, user.email, loans))
    
    def refresh_loans(self, loans=None):
        """updates the loans table with  current loans + shows  each member:
         - book,
         - loan dates,
         - renewals
         - current status 
        
        Loans are sorted by due date ,with the earliest due first."""

        if loans is None:
            loans = self.lib.loans

        self.loans_table.delete(*self.loans_table.get_children())

        for loan in sorted(loans, key=lambda l: l.due_date):

            # returned is checked first so a returned loan is never overdue, even past due date.
            if not loan.is_active:
                status = "Returned"
            elif loan.check_overdue():
                status = "OVERDUE"
            else:
                status = "Active"

            # no lid: same book can be borrowed more than once
            self.loans_table.insert("", "end", values=(
                loan.user.member_id,
                loan.user.name,
                loan.book.ISBN,
                loan.book.title,
                loan.loan_date,
                loan.due_date,
                loan.renewals,
                status
            ))

    def borrow_loan_clicked(self):
        """Borrows a book for a member using their ID and the book's ISBN."""

        member_id = self.read_member_id(self.loan_member_entry)
        if member_id is None:
            return

        isbn = self.read_text(self.loan_isbn_entry, "ISBN")
        if isbn is None:
            return


        #find actual member + book objects using their ID
        user = self.lib.search_user(member_id)
        if user is None:
            messagebox.showerror("Borrow book", "Member not found")
            return

        book = self.lib.find_book(isbn)
        if book is None:
            messagebox.showerror("Borrow book", "Book not found")
            return

        success, message, loan = self.lib.borrow_book(user, book)

        if self.show_result("Borrow book", success, message):
            self.after_change()

    def return_loan_clicked(self):
        """Returns an active loan using the member ID and ISBN."""

        member_id = self.read_member_id(self.loan_member_entry)
        if member_id is None:
            return

        isbn =self.read_text(self.loan_isbn_entry, "ISBN")
        if isbn is None:
            return

        loan = self.lib.find_active_loan(member_id , isbn)

        if loan is None:
            messagebox.showerror("Return book", "No active loan found")
            return

        success, message = self.lib.return_book(loan)

        if self.show_result("Return book", success, message):
            self.after_change()

    def renew_loan_clicked(self):
        """Renews an active loan using the member ID and ISBN."""

        member_id = self.read_member_id(self.loan_member_entry)
        if member_id is None:
            return

        isbn =self.read_text(self.loan_isbn_entry, "ISBN")
        if isbn is None:
            return

        loan = self.lib.find_active_loan(member_id , isbn)

        if loan is None:
            messagebox.showerror("Renew loan", "No active loan found")
            return

        success, message = self.lib.renew_loan(loan)

        if self.show_result("Renew loan", success, message):
            self.after_change()

    def member_loans_clicked(self):
        """shows all loans belonging to a member using their ID."""

        member_id = self.read_member_id(self.loan_member_entry)
        if member_id is None:
            return

        user =self.lib.search_user(member_id)

        if user is None:
            messagebox.showerror("Member's loans" , "Member not found")
            return

        # find loans belonging to the member
        member_loans = self.lib.get_user_loans(member_id)

        if not member_loans:
            messagebox.showinfo("Member's loans", "This member has no loans")
            return

        self.refresh_loans(member_loans)

    def overdue_loans_clicked(self):
        """shows all loans that are currently overdue."""

        # find loans  that are active + overdue 
        overdue_loans =self.lib.get_overdue_loans()

        if not overdue_loans:
            messagebox.showinfo("Overdue loans", "There are no overdue loans")
            return

        self.refresh_loans(overdue_loans)

    def create_member_clicked(self):
        """gets  name + email + creates a new member"""

        name = self.read_text(self.name_entry, "Name")
        if name is None:
            return

        email = self.read_text(self.email_entry, "Email")
        if email is None:
            return

        success, message, user = self.lib.create_user(name,email)

        if success:
            message = message + f". Member ID: {user.member_id}"

        if self.show_result("Create member", success, message):
            if self.after_change():
                self.name_entry.delete(0, tk.END)
                self.email_entry.delete(0, tk.END)

    def find_member_clicked(self):
        """finds a member using their ID"""

        member_id = self.read_member_id(self.member_id_entry)
        if member_id is None:
            return

        user = self.lib.search_user(member_id)

        if user is None:
            messagebox.showerror("Find member", "Member not found")
            return

        # shows the member found in the table
        self.refresh_members([user])

    def add_book_clicked(self):
        """gets the details from the form and adds the book if its acceptable
        """

        isbn = self.read_text(self.isbn_entry, "ISBN")

        if isbn is None:
            return

        title = self.read_text(self.title_entry, "Title")
        if title is None:
            return

        author = self.read_text(self.author_entry, "Author")
        if author is None:
            return

        genre = self.read_text(self.genre_entry, "Genre")
        if genre is None:
            return

        year = self.read_whole_no(self.year_entry, "Year", 0)
        if year is None:
            return

        copies = self.read_whole_no(self.copies_entry, "Copies", 0)
        if copies is None:
            return

        try:
            # creates book + catches invalid details
            book = Book(isbn, title, author, genre, year, copies)
        except ValueError as error:
            messagebox.showerror("Add book", str(error))
            return

        success, message = self.lib.add_book(book)

        if self.show_result("Add book", success, message):
            if self.after_change():
                self.clear_book_form()

    def remove_book_clicked(self):
        """removes a book using its ISBN"""

        isbn = self.read_text(self.isbn_entry, "ISBN")
        if isbn is None:
            return

        # Ask is necessary since removinga  book cannot be undone
        confirm = messagebox.askyesno("Remove book", "Are you sure you want to remove this book?")

        if not confirm:
            return

        success, message = self.lib.remove_book(isbn)

        if self.show_result("Remove book", success, message):
            if self.after_change():
                self.isbn_entry.delete(0, tk.END)


    def change_quantity_clicked(self):
        """Changes the number of copies of the selected book via its ISBN"""

        isbn = self.read_text(self.isbn_entry , "ISBN")
        if isbn is None:
            return


        amount = self.read_whole_no(self.amount_entry, "Amount")
        if amount is None:
            return
        book = self.lib.find_book(isbn)
        if book is None:
            messagebox.showerror("Change quantity", "Book not found")
            return

        success, message= book.update_quantity(amount)

        if self.show_result("Change quantity", success, message):
            if self.after_change():
                self.amount_entry.delete(0, tk.END)      


    def search_books_clicked(self):
        """searches for books using the title"""

        text = self.read_text(self.title_entry, "Title")
        if text is None:
            return

        results=self.lib.search_book(text)

        if not results:
            messagebox.showinfo("Search", "No books found")
            return

        self.refresh_books(results) 

    def clear_book_form(self):
        """clears all the book entry boxes"""

        self.isbn_entry.delete(0, tk.END)
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.copies_entry.delete(0, tk.END)



def main():
    """Creates the window, and starts the GUI"""
    root = tk.Tk()
    root.title("Library")

    app = LibraryApp(master=root)
    if not app.loaded:
        root.destroy()
        return

    app.mainloop()

if __name__ == "__main__":
    main()
