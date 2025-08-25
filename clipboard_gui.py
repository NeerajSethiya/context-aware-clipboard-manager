import pyperclip
import time
import sqlite3
import threading
import re
from datetime import datetime
import tkinter as tk
from tkinter import ttk

# -------------------------
# DATABASE SETUP
# -------------------------
conn = sqlite3.connect("clipboard.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute(
    """
CREATE TABLE IF NOT EXISTS clipboard (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    type TEXT,
    timestamp TEXT
)
"""
)
conn.commit()


# -------------------------
# CLASSIFIER FUNCTION
# -------------------------
def classify_clipboard_item(text):
    if re.match(r"https?://", text):
        return "url"
    elif re.search(r"(class |def |;|\{|\})", text):
        return "code"
    elif len(text) > 12 and " " not in text:
        return "password?"
    else:
        return "text"


# -------------------------
# DATABASE FUNCTIONS
# -------------------------
def add_to_history(text):
    clip_type = classify_clipboard_item(text)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO clipboard (text, type, timestamp) VALUES (?, ?, ?)",
        (text, clip_type, ts),
    )
    conn.commit()


def search_history(keyword=""):
    if keyword:
        cursor.execute(
            "SELECT id, type, timestamp, text FROM clipboard WHERE text LIKE ? ORDER BY id DESC",
            (f"%{keyword}%",),
        )
    else:
        cursor.execute(
            "SELECT id, type, timestamp, text FROM clipboard ORDER BY id DESC"
        )
    return cursor.fetchall()


# -------------------------
# CLIPBOARD LISTENER (THREAD)
# -------------------------
def clipboard_listener(update_callback):
    last_text = pyperclip.paste()
    while True:
        text = pyperclip.paste()
        if text != last_text and text.strip() != "":
            last_text = text
            add_to_history(text)
            update_callback()
        time.sleep(0.5)


# -------------------------
# GUI APPLICATION
# -------------------------
class ClipboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Context-Aware Clipboard Manager")
        self.root.geometry("700x400")

        # Search bar
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(root, textvariable=self.search_var, width=50)
        self.search_entry.pack(pady=5)
        self.search_entry.bind("<KeyRelease>", self.update_list)

        # Scrollable list
        self.tree = ttk.Treeview(
            root, columns=("type", "timestamp", "text"), show="headings"
        )
        self.tree.heading("type", text="Type")
        self.tree.heading("timestamp", text="Timestamp")
        self.tree.heading("text", text="Clipboard Content (preview)")
        self.tree.column("type", width=80)
        self.tree.column("timestamp", width=150)
        self.tree.column("text", width=450)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<Double-1>", self.copy_selected)

        self.update_list()

    def update_list(self, event=None):
        keyword = self.search_var.get().strip()
        rows = search_history(keyword)
        # Clear existing rows
        for row in self.tree.get_children():
            self.tree.delete(row)
        # Insert new rows
        for row in rows:
            preview = row[3][:80].replace("\n", " ")
            self.tree.insert("", tk.END, iid=row[0], values=(row[1], row[2], preview))

    def copy_selected(self, event):
        selected_item = self.tree.focus()
        if selected_item:
            cursor.execute("SELECT text FROM clipboard WHERE id = ?", (selected_item,))
            row = cursor.fetchone()
            if row:
                pyperclip.copy(row[0])
                tk.messagebox.showinfo("Copied", "Item copied back to clipboard!")


# -------------------------
# MAIN PROGRAM
# -------------------------
def main():
    root = tk.Tk()
    app = ClipboardApp(root)

    # Run clipboard listener in background
    listener_thread = threading.Thread(
        target=clipboard_listener, args=(app.update_list,), daemon=True
    )
    listener_thread.start()

    root.mainloop()


if __name__ == "__main__":
    main()
