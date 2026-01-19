# gui_app.py

import tkinter as tk
from tkinter import messagebox
import psycopg2
import re

from business_layer import In450Business


class In450App:
    def __init__(self, root):
        self.root = root
        self.root.title("IN450 Unit 9 Secure Data Access App")

        self.biz = None

        self.build_login_frame()

        self.main_frame = None

    # LOGIN SCREEN
    def build_login_frame(self):
        self.login_frame = tk.Frame(self.root)
        self.login_frame.pack(padx=10, pady=10)

        # Server
        tk.Label(self.login_frame, text="Server:").grid(row=0, column=0, sticky="e")
        self.entry_server = tk.Entry(self.login_frame)
        self.entry_server.grid(row=0, column=1)
        self.entry_server.insert(0, "localhost")

        # Database
        tk.Label(self.login_frame, text="Database:").grid(row=1, column=0, sticky="e")
        self.entry_database = tk.Entry(self.login_frame)
        self.entry_database.grid(row=1, column=1)
        self.entry_database.insert(0, "postgres")

        # User
        tk.Label(self.login_frame, text="User:").grid(row=2, column=0, sticky="e")
        self.entry_user = tk.Entry(self.login_frame)
        self.entry_user.grid(row=2, column=1)

        # Password
        tk.Label(self.login_frame, text="Password:").grid(row=3, column=0, sticky="e")
        self.entry_password = tk.Entry(self.login_frame, show="*")
        self.entry_password.grid(row=3, column=1)

        # Login button
        btn_login = tk.Button(self.login_frame, text="Login", command=self.handle_login)
        btn_login.grid(row=4, column=0, columnspan=2, pady=10)

    def handle_login(self):
        server = self.entry_server.get().strip()
        database = self.entry_database.get().strip()
        user = self.entry_user.get().strip()
        password = self.entry_password.get().strip()

        if not server or not database or not user:
            messagebox.showerror("Login Error", "Please fill in all fields.")
            return

        # Security Change: Input Validation
        if not re.match(r"^[a-zA-Z0-9_.]+$", server):
            messagebox.showerror("Security Alert", "Invalid characters in Server Name.")
            return
        if not re.match(r"^[a-zA-Z0-9_]+$", database):
            messagebox.showerror("Security Alert", "Invalid characters in Database Name.")
            return

        try:
            self.biz = In450Business(server, database, user, password)
        except psycopg2.OperationalError as e:
            # Security Change: Generic Error Message
            print(f"INTERNAL LOG - DB CONN ERROR: {e}")
            messagebox.showerror("Login Error", "Could not connect to database. Please check credentials.")
            self.biz = None
            return
        except Exception as e:
            print(f"INTERNAL LOG - UNEXPECTED ERROR: {e}")
            messagebox.showerror("Login Error", "An unexpected system error occurred.")
            self.biz = None
            return

        messagebox.showinfo("Login Successful", f"Logged in as {user}")

        self.login_frame.destroy()
        self.build_main_frame()

    # MAIN APP SCREEN
    def build_main_frame(self):
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(padx=10, pady=10)

        # Frame for buttons
        button_frame = tk.Frame(self.main_frame)
        button_frame.pack(pady=10)

        btn_count_a = tk.Button(button_frame, text="Count IN450a rows", command=self.show_in450a_count)
        btn_names_b = tk.Button(button_frame, text="Show IN450b names", command=self.show_in450b_names)
        btn_count_c = tk.Button(button_frame, text="Count IN450c rows", command=self.show_in450c_count)
        btn_show_b = tk.Button(button_frame, text="Show IN450b data", command=self.show_in450b_data)

        btn_count_a.grid(row=0, column=0, padx=5, pady=5)
        btn_names_b.grid(row=0, column=1, padx=5, pady=5)
        btn_count_c.grid(row=0, column=2, padx=5, pady=5)
        btn_show_b.grid(row=0, column=3, padx=5, pady=5)

        # Security Change: Search UI for SQL Injection Demo
        search_frame = tk.Frame(self.main_frame)
        search_frame.pack(pady=10)
        tk.Label(search_frame, text="Search Last Name:").pack(side=tk.LEFT, padx=5)
        self.entry_search = tk.Entry(search_frame)
        self.entry_search.pack(side=tk.LEFT, padx=5)
        btn_search = tk.Button(search_frame, text="Search", command=self.handle_search)
        btn_search.pack(side=tk.LEFT, padx=5)

        # Text box for showing results
        self.text = tk.Text(self.main_frame, width=100, height=20)
        self.text.pack(padx=10, pady=10)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def clear_text(self):
        self.text.delete("1.0", tk.END)

    # BUTTON HANDLERS
    def show_in450a_count(self):
        try:
            count = self.biz.get_in450a_row_count()
            messagebox.showinfo("IN450a Row Count", f"Number of rows in IN450a: {count}")
        except Exception as e:
            print(f"INTERNAL LOG: {e}")
            messagebox.showerror("Error", "An error occurred while retrieving data.")

    def show_in450b_names(self):
        self.clear_text()
        try:
            rows = self.biz.get_in450b_names()
            for first, last in rows:
                self.text.insert(tk.END, f"{first} {last}\n")
        except Exception as e:
            print(f"INTERNAL LOG: {e}")
            messagebox.showerror("Error", "An error occurred while retrieving data.")

    def show_in450c_count(self):
        try:
            count = self.biz.get_in450c_row_count()
            messagebox.showinfo("IN450c Row Count", f"Number of rows in IN450c: {count}")
        except Exception as e:
            print(f"INTERNAL LOG: {e}")
            messagebox.showerror("Error", "An error occurred while retrieving data.")

    def show_in450b_data(self):
        self.clear_text()
        try:
            rows = self.biz.get_in450b_all()
            for row in rows:
                self.text.insert(tk.END, f"{row}\n")
        except Exception as e:
            print(f"INTERNAL LOG: {e}")
            messagebox.showerror("Error", "An error occurred while retrieving data.")

    def handle_search(self):
        self.clear_text()
        term = self.entry_search.get().strip()
        if not term:
            messagebox.showwarning("Input Required", "Please enter a last name to search.")
            return

        try:
            rows = self.biz.search_in450b_by_lastname(term)
            if not rows:
                self.text.insert(tk.END, "No results found.")
            for row in rows:
                self.text.insert(tk.END, f"{row}\n")
        except Exception as e:
            print(f"INTERNAL LOG: {e}")
            messagebox.showerror("Error", "An error occurred during search.")

    # CLEANUP
    def on_close(self):
        if self.biz:
            self.biz.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = In450App(root)
    root.mainloop()