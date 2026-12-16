"""Tkinter user interface (same look and buttons as upstream main.py, no business logic inside)."""
import tkinter as tk
from tkinter import messagebox, simpledialog

from . import config, presenter
from .db import connect
from .repository import LibraryRepository
from .services import LibraryService

BASE, WHITE, BLUE, RED, ORANGE = "#C1E1C1", "#ffffff", "#0FB5B5", "#FF4500", "#FFA400"
FONT = "bold"


class LibraryApp:
    def __init__(self, root, service, confirm=messagebox.askokcancel, ask_borrower=None):
        self.root = root
        self.service = service
        self.confirm = confirm
        self.ask_borrower = ask_borrower or self._ask_borrower_dialog
        self.rows = []
        self._build_main_window()
        self.show(self.service.list_all())

    # ---------- layout ----------
    def _build_main_window(self):
        root = self.root
        root.title("Library Management App")
        root.configure(bg=BASE, border=5)
        root.geometry("750x420")
        self.search_by = tk.StringVar(root, value="1. Book Name")
        self.search_text = tk.StringVar(root)
        tk.Label(root, text="Search:", bg=BASE, font=FONT).grid(row=0, column=0, sticky="w", padx=43)
        tk.Label(root, text="by:", bg=BASE, font=FONT).grid(row=0, column=3, sticky="w", padx=13)
        tk.Entry(root, textvariable=self.search_text, bg=WHITE, width=45, font=FONT).grid(
            row=1, column=0, columnspan=3)
        tk.OptionMenu(root, self.search_by, *presenter.SEARCH_OPTIONS).grid(
            row=1, column=3, sticky="w", padx=10)
        self.listbox = tk.Listbox(root, width=70, height=20, bg=WHITE, activestyle="none",
                                  selectmode=tk.BROWSE, selectbackground=ORANGE)
        self.listbox.grid(row=2, column=1, rowspan=6, columnspan=3, pady=15, padx=10, sticky="e")
        buttons = [("SEARCH", self.on_search, BLUE, "ne"), ("Add Book", self.open_add_dialog, BLUE, "se"),
                   ("Remove Book", self.remove_selected, BLUE, "ne"),
                   ("Borrow Book", self.borrow_selected, BLUE, "se"),
                   ("Return Book", self.return_selected, BLUE, "ne"),
                   ("Clear Database", self.clear_database, RED, "sw")]
        for row, (text, command, colour, sticky) in enumerate(buttons, start=2):
            fg = WHITE if colour == RED else None
            tk.Button(root, text=text, command=command, bg=colour, fg=fg, font=FONT).grid(
                row=row, column=0, pady=5, sticky=sticky)

    # ---------- display ----------
    def show(self, books):
        self.rows = presenter.build_rows(self.service, books)
        self.listbox.delete(0, "end")
        for index, row in enumerate(self.rows):
            self.listbox.insert("end", row.text)
            if row.borrowed:
                self.listbox.itemconfig(index, fg=presenter.GREY, selectforeground=presenter.GREY)

    def refresh(self):
        self.on_search()

    def selected_book_id(self):
        selection = self.listbox.curselection()
        return self.rows[selection[0]].book_id if selection else None

    # ---------- actions ----------
    def on_search(self):
        field = presenter.SEARCH_OPTIONS[self.search_by.get()]
        self.show(self.service.search(field, self.search_text.get()))

    def add_book(self, name, author, genre, shelf):
        self.service.add_book(name, author, genre, shelf)
        self.show(self.service.list_all())

    def remove_selected(self):
        book_id = self.selected_book_id()
        if book_id is not None:
            self.service.delete_book(book_id)
            self.refresh()

    def borrow_selected(self):
        book_id = self.selected_book_id()
        if book_id is None:
            return
        borrower = self.ask_borrower()
        if borrower is None:          # dialog cancelled
            return
        self.service.borrow(book_id, borrower)
        self.refresh()

    def return_selected(self):
        book_id = self.selected_book_id()
        if book_id is not None:
            self.service.return_book(book_id)
            self.refresh()

    def clear_database(self):
        if self.confirm("Confirm", "This will delete every item from the database"):
            self.service.clear()
            self.show([])

    # ---------- dialogs ----------
    def _ask_borrower_dialog(self):  # pragma: no cover - modal dialog, replaced in tests
        return simpledialog.askstring("Borrow Book", "Borrower name:", parent=self.root)

    def open_add_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Book")
        dialog.configure(bg=BASE, border=5)
        dialog.geometry("350x150")
        fields = {}
        for row, label in enumerate(("Book Name", "Author", "Genre", "Shelf")):
            tk.Label(dialog, text=label + ": ", bg=BASE, font=FONT).grid(
                row=row, column=0, padx=5, sticky="e")
            fields[label] = tk.StringVar(dialog)
            tk.Entry(dialog, textvariable=fields[label], bg=WHITE, width=20, font=FONT).grid(
                row=row, column=1, sticky="w")

        def submit():
            self.add_book(*(fields[k].get() for k in ("Book Name", "Author", "Genre", "Shelf")))
            dialog.destroy()
        tk.Button(dialog, text="Add", width=10, command=submit, bg=ORANGE, font=FONT).grid(row=4, column=1)
        return dialog, fields, submit


def main(db_path=config.DB_PATH, icon_path="icon.png"):  # pragma: no cover - interactive entry point
    conn = connect(db_path)
    root = tk.Tk()
    try:
        root.iconphoto(False, tk.PhotoImage(file=icon_path))  # icon from flaticon.com (upstream)
    except tk.TclError:
        pass                       # icon is optional; upstream crashed without it
    LibraryApp(root, LibraryService(LibraryRepository(conn)))
    root.mainloop()
    conn.close()
