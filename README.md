# Library Loans Manager

A Python application for managing a small library's books, members and loans. It has two interfaces, a text-based command-line version and a Tkinter graphical version, which both use the same core module, so the lending rules are written once and behave identically in both.

Developed for CSC-44102 (Keele University).

## Features

**Books**
- Add a book (ISBN, title, author, genre, year, number of copies), with validation and a unique ISBN check
- Remove a book (refused while any copy is on loan)
- Change the number of copies (cannot go below zero or below the number currently borrowed)
- Search books by title (partial, case-insensitive); the CLI can also find a book by ISBN
- View all books with available / total copies

**Members**
- Register a member with an automatically generated ID (`M001`, `M002`, ...)
- Find a member by ID

**Loans**
- Borrow a book (maximum 3 active loans per member; 14-day loan period)
- Return a book (a loan cannot be returned twice)
- Renew a loan once for a further 14 days (not allowed if overdue or already returned)
- View a member's loans (active and returned)
- List overdue loans, sorted by due date (oldest first)

**Data**
- All data is saved to text files after every change and loaded again when the program starts
- A missing data file is treated as an empty library; invalid lines are skipped and counted

## Requirements

- Python 3 (Tkinter is included with standard Python installations)
- [pytest](https://docs.pytest.org/) (only needed to run the tests)

Check that Tkinter works:

```
python -m tkinter
```

A small window should open.

## Getting started

Clone the repository:

```
git clone https://github.com/mykebyte/CSC-44102.git
cd CSC-44102
```

On Windows, use `py` instead of `python` in the commands below if `python` is not recognised.

### Run the text-based version

```
python cli.py
```

### Run the GUI version

```
python gui.py
```

### Run the tests

```
python -m pip install pytest
python -m pytest -v
```

## Project structure

| File | Purpose |
|---|---|
| `library_core.py` | Core logic: `Book`, `User`, `Loan` and `LibraryManager` classes, lending rules, saving and loading |
| `cli.py` | Text-based (command-line) interface |
| `gui.py` | Tkinter graphical interface |
| `test_library.py` | Tests for books, members, borrowing and overdue loans |
| `test_loan.py` | Tests for returning and renewing loans |
| `test_persistence.py` | Tests for saving and loading data |

## Data files

The program creates three text files in the project folder on the first save:

- `books.txt`
- `members.txt`
- `loans.txt`

Each line is one record, with fields separated by `|`. Dates are stored as `YYYY-MM-DD`. These files are listed in `.gitignore` and are not part of the repository. On the first run, the program reports that no saved data is available.

## GenAI acknowledgement

I acknowledge the use of ChatGPT (version Astra 6, OpenAI, https://chatgpt.com/) and Claude (Claude Opus 5.5, Anthropic, https://claude.ai/). For the application code and report (Assessment 1), GenAI was used only to review drafts of my work and provide feedback. For the Git and GitHub work (Assessment 2), GenAI helped me draft this README, write pull request descriptions, set up `.gitignore` and learn Git commands.