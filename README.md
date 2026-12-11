# Bookstore Management System

A standalone desktop application designed for a small bookstore to manage daily inventory operations, customer purchases, and sales reporting. Built using **Python**, **Tkinter (`ttk`)**, and **SQLite**, following the **Waterfall Software Development Life Cycle (SDLC)** model.

## Table of Contents

1. Project Overview
2. Waterfall SDLC Alignment
3. Key Features
4. System Architecture and Database Schema
5. Project Structure
6. Installation and Usage
7. Testing

## Project Overview

Small bookstores require an accurate, fast, and easy-to-use solution to track book inventory and process daily sales without relying on manual ledgers or complex cloud infrastructure. The **Bookstore Management System** provides an all-in-one offline desktop interface with role-separated workflows for store administrators and customers.

## Waterfall SDLC Alignment

This project was engineered following the sequential phases of the **Waterfall Model**:

1. **Requirement Analysis:** Defined functional requirements (CRUD operations for books, customer search/checkout, automatic stock deduction, and sales report generation) and non-functional requirements (data integrity, local persistence, and intuitive desktop UI).
2. **System Design:** Designed a relational SQLite database schema (`books` and `sales` tables with foreign-key constraints) and structured the codebase using a clean separation between presentation (`main.py`), business logic (`bookstore_service.py`), and data persistence (`database.py`).
3. **Implementation:** Developed the desktop GUI using Python's `tkinter`/`ttk` framework and connected it to an embedded SQLite database.
4. **Testing:** Verified core functionality, edge cases (e.g., out-of-stock purchase prevention, negative price validation, deletion protection on sold books), and database updates across both the source scripts and compiled executable.
5. **Deployment and Maintenance:** Packaged the application into a standalone Windows executable (`BookstoreManagementSystem.exe`) via PyInstaller so it runs without requiring a Python installation on the target machine.

## Key Features

### Admin: Book Records Management

* **Add New Books:** Record new inventory items with Title, Author, Price, and Stock Quantity.
* **Edit Existing Records:** Select any book from the inventory table to update its details or restock quantities.
* **Delete Records:** Remove outdated book entries (protected by referential integrity checks if sales history exists).

### Customer: Browse and Purchase

* **Catalog Browsing:** View all available books, prices, and real-time stock counts.
* **Instant Search:** Filter books dynamically by **Title** or **Author**.
* **Automated Checkout:** Select a book and quantity to complete a purchase; stock levels automatically deduct upon checkout and prevent orders exceeding available inventory.

### Sales Reports

* **Transaction History:** View a chronological log of all completed sales including Sale ID, Book Title, Author, Quantity Sold, Total Price, and UTC Timestamp.
* **Summary Metrics:** Automatically calculates **Total Transactions**, **Total Units Sold**, and **Total Revenue**.

## System Architecture and Database Schema

The application uses an embedded **SQLite** database (`bookstore.db`) with foreign-key enforcement enabled (`PRAGMA foreign_keys = ON`):

* **`books` Table:**
  * `id` (`INTEGER`, Primary Key, Auto-increment)
  * `title` (`TEXT`, Not Null)
  * `author` (`TEXT`, Not Null)
  * `price` (`REAL`, Not Null, `>= 0`)
  * `stock` (`INTEGER`, Not Null, `>= 0`)

* **`sales` Table:**
  * `id` (`INTEGER`, Primary Key, Auto-increment)
  * `book_id` (`INTEGER`, Foreign Key referencing `books.id`)
  * `quantity` (`INTEGER`, Not Null, `> 0`)
  * `total_price` (`REAL`, Not Null, `>= 0`)
  * `sale_date` (`TIMESTAMP`, Default `CURRENT_TIMESTAMP`)

## Project Structure

```text
BookstoreManagementSystem/
├── BookstoreManagementSystem.exe   # Standalone Windows desktop executable
├── bookstore.db                    # Local SQLite database file
├── bookstore_service.py            # Business logic layer (CRUD, search, purchase, reporting)
├── database.py                     # SQLite connection, schema setup, and sample seed data
├── main.py                         # Desktop GUI (Menu bar, Admin, Customer, and Reports tabs)
└── README.md                       # Project documentation
```

## Installation and Usage

### Option A: Run the Standalone Desktop Executable (Windows)

1. Open the project folder.
2. Double-click **`BookstoreManagementSystem.exe`**.
3. The application reads from and saves all inventory and sales changes directly to **`bookstore.db`** in the same directory.

### Option B: Run from Python Source Code

1. Ensure **Python 3.9+** is installed on your system.
2. Open a terminal or command prompt inside the project folder.
3. Launch the application:

```bash
python main.py
```

## Testing

The application was verified against the following functional test scenarios:

* Adding, editing, and deleting book records with input validation.
* Searching books by partial or full title and author names.
* Completing valid customer purchases and verifying automatic stock deduction and revenue calculation.
* Blocking purchases when the requested quantity exceeds available stock.
* Ensuring data persistence in `bookstore.db` across application restarts.
