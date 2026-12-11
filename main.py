import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from database import init_db
from bookstore_service import BookstoreService


def resource_path(relative_path: str) -> Path:
    """Resolve asset paths both in development and inside a PyInstaller bundle."""
    base_path = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base_path / relative_path


class BookstoreDesktopApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Bookstore Management System")
        self.root.geometry("1040x680")
        self.root.minsize(900, 600)
        self.root.configure(bg="#F3F5F9")

        icon_file = resource_path("assets/bookstore.ico")
        if icon_file.exists():
            try:
                self.root.iconbitmap(str(icon_file))
            except Exception:
                pass

        init_db()
        self.service = BookstoreService()
        self.selected_book_id = None
        self.status_var = tk.StringVar(value="Ready")

        self._configure_styles()
        self._build_menu()
        self._build_ui()
        self.refresh_all()

    def _configure_styles(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("Main.TFrame", background="#F3F5F9")
        style.configure("Card.TLabelframe", background="#FFFFFF", borderwidth=1, relief="solid")
        style.configure("Card.TLabelframe.Label", background="#FFFFFF", foreground="#1E293B", font=("Segoe UI", 10, "bold"))
        style.configure("Header.TFrame", background="#1E293B")
        style.configure("HeaderTitle.TLabel", background="#1E293B", foreground="#FFFFFF", font=("Segoe UI", 16, "bold"))
        style.configure("HeaderSub.TLabel", background="#1E293B", foreground="#CBD5E1", font=("Segoe UI", 9))
        style.configure("Metric.TLabel", font=("Segoe UI", 10, "bold"), foreground="#0F172A")
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 9), background="#FFFFFF", fieldbackground="#FFFFFF")
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#E2E8F0", foreground="#0F172A")
        style.configure("Accent.TButton", font=("Segoe UI", 9, "bold"), padding=(12, 6))
        style.configure("TButton", font=("Segoe UI", 9), padding=(10, 5))

    def _build_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Refresh Data", command=self.refresh_all, accelerator="F5")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=file_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="Admin: Book Records", command=lambda: self.notebook.select(0))
        view_menu.add_command(label="Customer: Browse & Buy", command=lambda: self.notebook.select(1))
        view_menu.add_command(label="Sales Reports", command=lambda: self.notebook.select(2))
        menubar.add_cascade(label="Navigate", menu=view_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)
        self.root.bind("<F5>", lambda _e: self.refresh_all())

    def show_about(self):
        messagebox.showinfo(
            "About Bookstore Management System",
            "Bookstore Management System v1.0\n"
            "Desktop Application (Python + Tkinter + SQLite)\n"
            "Built with the Waterfall SDLC Model.",
        )

    def _build_ui(self):
        # Top App Banner
        banner = ttk.Frame(self.root, style="Header.TFrame", padding=(18, 12))
        banner.pack(fill="x")

        ttk.Label(banner, text="Bookstore Management System", style="HeaderTitle.TLabel").pack(anchor="w")
        ttk.Label(
            banner,
            text="Inventory Control  •  Customer Point-of-Sale  •  Automated Stock & Sales Reporting",
            style="HeaderSub.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        # Main Notebook
        container = ttk.Frame(self.root, style="Main.TFrame", padding=(12, 10, 12, 6))
        container.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(container)
        self.notebook.pack(fill="both", expand=True)

        self.admin_tab = ttk.Frame(self.notebook, style="Main.TFrame", padding=10)
        self.customer_tab = ttk.Frame(self.notebook, style="Main.TFrame", padding=10)
        self.reports_tab = ttk.Frame(self.notebook, style="Main.TFrame", padding=10)

        self.notebook.add(self.admin_tab, text="  Admin: Book Records  ")
        self.notebook.add(self.customer_tab, text="  Customer: Browse & Buy  ")
        self.notebook.add(self.reports_tab, text="  Sales Reports  ")

        self._build_admin_tab()
        self._build_customer_tab()
        self._build_reports_tab()

        # Bottom Status Bar
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg="#E2E8F0",
            fg="#1E293B",
            font=("Segoe UI", 9),
            padx=10,
            pady=3,
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    # ==================== ADMIN TAB ====================
    def _build_admin_tab(self):
        form_frame = ttk.LabelFrame(self.admin_tab, text="Manage Book Record", style="Card.TLabelframe", padding=12)
        form_frame.pack(fill="x", pady=(0, 10))

        self.title_var = tk.StringVar()
        self.author_var = tk.StringVar()
        self.price_var = tk.StringVar()
        self.stock_var = tk.StringVar()

        ttk.Label(form_frame, text="Title:", background="#FFFFFF").grid(row=0, column=0, sticky="w", padx=(0, 6), pady=4)
        ttk.Entry(form_frame, textvariable=self.title_var, width=34).grid(row=0, column=1, sticky="ew", padx=(0, 18), pady=4)

        ttk.Label(form_frame, text="Author:", background="#FFFFFF").grid(row=0, column=2, sticky="w", padx=(0, 6), pady=4)
        ttk.Entry(form_frame, textvariable=self.author_var, width=30).grid(row=0, column=3, sticky="ew", pady=4)

        ttk.Label(form_frame, text="Price ($):", background="#FFFFFF").grid(row=1, column=0, sticky="w", padx=(0, 6), pady=4)
        ttk.Entry(form_frame, textvariable=self.price_var, width=18).grid(row=1, column=1, sticky="w", padx=(0, 18), pady=4)

        ttk.Label(form_frame, text="Stock Qty:", background="#FFFFFF").grid(row=1, column=2, sticky="w", padx=(0, 6), pady=4)
        ttk.Entry(form_frame, textvariable=self.stock_var, width=18).grid(row=1, column=3, sticky="w", pady=4)

        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, sticky="w", pady=(10, 0))

        ttk.Button(btn_frame, text="Add Book", style="Accent.TButton", command=self.handle_add_book).pack(side="left", padx=(0, 8))
        ttk.Button(btn_frame, text="Save Changes", command=self.handle_edit_book).pack(side="left", padx=(0, 8))
        ttk.Button(btn_frame, text="Delete Book", command=self.handle_delete_book).pack(side="left", padx=(0, 8))
        ttk.Button(btn_frame, text="Clear Form", command=self.clear_admin_form).pack(side="left")

        table_frame = ttk.LabelFrame(
            self.admin_tab,
            text="Book Inventory (Select a row to edit or delete)",
            style="Card.TLabelframe",
            padding=10,
        )
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "title", "author", "price", "stock")
        self.admin_tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        self.admin_tree.heading("id", text="ID")
        self.admin_tree.heading("title", text="Book Title")
        self.admin_tree.heading("author", text="Author")
        self.admin_tree.heading("price", text="Price ($)")
        self.admin_tree.heading("stock", text="Stock")

        self.admin_tree.column("id", width=55, anchor="center")
        self.admin_tree.column("title", width=340, anchor="w")
        self.admin_tree.column("author", width=240, anchor="w")
        self.admin_tree.column("price", width=110, anchor="e")
        self.admin_tree.column("stock", width=95, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.admin_tree.yview)
        self.admin_tree.configure(yscrollcommand=scrollbar.set)
        self.admin_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.admin_tree.bind("<<TreeviewSelect>>", self.on_admin_row_select)

    # ==================== CUSTOMER TAB ====================
    def _build_customer_tab(self):
        search_frame = ttk.LabelFrame(
            self.customer_tab,
            text="Search Catalog by Title or Author",
            style="Card.TLabelframe",
            padding=10,
        )
        search_frame.pack(fill="x", pady=(0, 10))

        self.search_var = tk.StringVar()
        ttk.Label(search_frame, text="Search:", background="#FFFFFF").pack(side="left", padx=(0, 6))
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=42)
        search_entry.pack(side="left", padx=(0, 8))
        search_entry.bind("<Return>", lambda _e: self.refresh_customer_books())

        ttk.Button(search_frame, text="Search", style="Accent.TButton", command=self.refresh_customer_books).pack(side="left", padx=(0, 6))
        ttk.Button(search_frame, text="Show All", command=self.reset_search).pack(side="left")

        catalog_frame = ttk.LabelFrame(
            self.customer_tab,
            text="Available Books",
            style="Card.TLabelframe",
            padding=10,
        )
        catalog_frame.pack(fill="both", expand=True, pady=(0, 10))

        columns = ("id", "title", "author", "price", "stock")
        self.customer_tree = ttk.Treeview(catalog_frame, columns=columns, show="headings", selectmode="browse")
        self.customer_tree.heading("id", text="ID")
        self.customer_tree.heading("title", text="Book Title")
        self.customer_tree.heading("author", text="Author")
        self.customer_tree.heading("price", text="Price ($)")
        self.customer_tree.heading("stock", text="Available Stock")

        self.customer_tree.column("id", width=55, anchor="center")
        self.customer_tree.column("title", width=340, anchor="w")
        self.customer_tree.column("author", width=240, anchor="w")
        self.customer_tree.column("price", width=110, anchor="e")
        self.customer_tree.column("stock", width=120, anchor="center")

        c_scroll = ttk.Scrollbar(catalog_frame, orient="vertical", command=self.customer_tree.yview)
        self.customer_tree.configure(yscrollcommand=c_scroll.set)
        self.customer_tree.pack(side="left", fill="both", expand=True)
        c_scroll.pack(side="right", fill="y")

        purchase_frame = ttk.LabelFrame(
            self.customer_tab,
            text="Checkout Selected Book",
            style="Card.TLabelframe",
            padding=10,
        )
        purchase_frame.pack(fill="x")

        self.buy_qty_var = tk.StringVar(value="1")
        ttk.Label(purchase_frame, text="Quantity:", background="#FFFFFF").pack(side="left", padx=(0, 6))
        ttk.Entry(purchase_frame, textvariable=self.buy_qty_var, width=10).pack(side="left", padx=(0, 12))
        ttk.Button(purchase_frame, text="Complete Purchase", style="Accent.TButton", command=self.handle_purchase).pack(side="left")

    # ==================== REPORTS TAB ====================
    def _build_reports_tab(self):
        top_bar = ttk.Frame(self.reports_tab, style="Main.TFrame")
        top_bar.pack(fill="x", pady=(0, 10))

        ttk.Button(top_bar, text="Generate / Refresh Sales Report", style="Accent.TButton", command=self.refresh_sales_report).pack(side="left")

        self.summary_var = tk.StringVar(value="Transactions: 0  |  Units Sold: 0  |  Total Revenue: $0.00")
        ttk.Label(top_bar, textvariable=self.summary_var, style="Metric.TLabel").pack(side="right")

        report_frame = ttk.LabelFrame(
            self.reports_tab,
            text="Sales Transactions",
            style="Card.TLabelframe",
            padding=10,
        )
        report_frame.pack(fill="both", expand=True)

        columns = ("sale_id", "book_id", "title", "author", "quantity", "total_price", "sale_date")
        self.sales_tree = ttk.Treeview(report_frame, columns=columns, show="headings", selectmode="browse")
        self.sales_tree.heading("sale_id", text="Sale #")
        self.sales_tree.heading("book_id", text="Book ID")
        self.sales_tree.heading("title", text="Book Title")
        self.sales_tree.heading("author", text="Author")
        self.sales_tree.heading("quantity", text="Qty")
        self.sales_tree.heading("total_price", text="Total ($)")
        self.sales_tree.heading("sale_date", text="Sale Date (UTC)")

        self.sales_tree.column("sale_id", width=65, anchor="center")
        self.sales_tree.column("book_id", width=70, anchor="center")
        self.sales_tree.column("title", width=260, anchor="w")
        self.sales_tree.column("author", width=180, anchor="w")
        self.sales_tree.column("quantity", width=65, anchor="center")
        self.sales_tree.column("total_price", width=100, anchor="e")
        self.sales_tree.column("sale_date", width=175, anchor="center")

        s_scroll = ttk.Scrollbar(report_frame, orient="vertical", command=self.sales_tree.yview)
        self.sales_tree.configure(yscrollcommand=s_scroll.set)
        self.sales_tree.pack(side="left", fill="both", expand=True)
        s_scroll.pack(side="right", fill="y")

    # ==================== EVENT HANDLERS ====================
    def refresh_all(self):
        self.refresh_admin_books()
        self.refresh_customer_books()
        self.refresh_sales_report()
        self.status_var.set("Database synced.")

    def refresh_admin_books(self):
        for row in self.admin_tree.get_children():
            self.admin_tree.delete(row)
        for book in self.service.get_books():
            self.admin_tree.insert(
                "",
                "end",
                values=(
                    book["id"],
                    book["title"],
                    book["author"],
                    f"{book['price']:.2f}",
                    book["stock"],
                ),
            )

    def refresh_customer_books(self):
        for row in self.customer_tree.get_children():
            self.customer_tree.delete(row)
        query = self.search_var.get()
        books = self.service.get_books(query)
        for book in books:
            self.customer_tree.insert(
                "",
                "end",
                values=(
                    book["id"],
                    book["title"],
                    book["author"],
                    f"{book['price']:.2f}",
                    book["stock"],
                ),
            )
        if query.strip():
            self.status_var.set(f"Showing {len(books)} matching book(s) for '{query.strip()}'.")

    def reset_search(self):
        self.search_var.set("")
        self.refresh_customer_books()
        self.status_var.set("Search cleared.")

    def refresh_sales_report(self):
        for row in self.sales_tree.get_children():
            self.sales_tree.delete(row)

        report = self.service.generate_sales_report()
        for item in report["transactions"]:
            self.sales_tree.insert(
                "",
                "end",
                values=(
                    item["sale_id"],
                    item["book_id"],
                    item["title"],
                    item["author"],
                    item["quantity"],
                    f"{item['total_price']:.2f}",
                    item["sale_date"],
                ),
            )

        self.summary_var.set(
            f"Transactions: {report['total_transactions']}  |  "
            f"Units Sold: {report['total_units_sold']}  |  "
            f"Total Revenue: ${report['total_revenue']:.2f}"
        )

    def on_admin_row_select(self, _event):
        selected = self.admin_tree.selection()
        if not selected:
            return
        values = self.admin_tree.item(selected[0], "values")
        self.selected_book_id = int(values[0])
        self.title_var.set(values[1])
        self.author_var.set(values[2])
        self.price_var.set(values[3])
        self.stock_var.set(values[4])
        self.status_var.set(f"Selected Book ID #{self.selected_book_id}: {values[1]}")

    def clear_admin_form(self):
        self.selected_book_id = None
        self.title_var.set("")
        self.author_var.set("")
        self.price_var.set("")
        self.stock_var.set("")
        self.admin_tree.selection_remove(self.admin_tree.selection())
        self.status_var.set("Form cleared.")

    def _parse_admin_inputs(self):
        title = self.title_var.get()
        author = self.author_var.get()
        try:
            price = float(self.price_var.get())
            stock = int(self.stock_var.get())
        except ValueError:
            raise ValueError("Please enter valid numeric values for Price and Stock Quantity.")
        return title, author, price, stock

    def handle_add_book(self):
        try:
            title, author, price, stock = self._parse_admin_inputs()
            book_id = self.service.add_book(title, author, price, stock)
            self.refresh_admin_books()
            self.refresh_customer_books()
            self.clear_admin_form()
            self.status_var.set(f"Added book ID #{book_id}.")
            messagebox.showinfo("Success", f"Book added successfully (ID: {book_id}).")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def handle_edit_book(self):
        if self.selected_book_id is None:
            messagebox.showwarning("Selection Required", "Please select a book from the table to edit.")
            return
        try:
            title, author, price, stock = self._parse_admin_inputs()
            self.service.edit_book(self.selected_book_id, title, author, price, stock)
            self.refresh_admin_books()
            self.refresh_customer_books()
            self.status_var.set(f"Updated book ID #{self.selected_book_id}.")
            messagebox.showinfo("Success", "Book record updated successfully.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def handle_delete_book(self):
        if self.selected_book_id is None:
            messagebox.showwarning("Selection Required", "Please select a book from the table to delete.")
            return
        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this book record?",
        )
        if not confirm:
            return
        try:
            deleted_id = self.selected_book_id
            self.service.delete_book(deleted_id)
            self.refresh_admin_books()
            self.refresh_customer_books()
            self.clear_admin_form()
            self.status_var.set(f"Deleted book ID #{deleted_id}.")
            messagebox.showinfo("Success", "Book record deleted.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def handle_purchase(self):
        selected = self.customer_tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a book to purchase.")
            return

        values = self.customer_tree.item(selected[0], "values")
        book_id = int(values[0])

        try:
            qty = int(self.buy_qty_var.get())
            receipt = self.service.purchase_book(book_id, qty)
            self.refresh_all()
            self.status_var.set(f"Sale #{receipt['sale_id']} recorded (${receipt['total_price']:.2f}).")
            messagebox.showinfo(
                "Purchase Completed",
                f"Book: {receipt['title']}\n"
                f"Quantity: {receipt['quantity']}\n"
                f"Total Price: ${receipt['total_price']:.2f}\n"
                f"Remaining Stock: {receipt['remaining_stock']}",
            )
        except Exception as exc:
            messagebox.showerror("Purchase Failed", str(exc))


def main():
    root = tk.Tk()
    app = BookstoreDesktopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
