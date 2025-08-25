import pyperclip
import time
import sqlite3
import re
from datetime import datetime

# -------------------------
# DATABASE SETUP
# -------------------------
conn = sqlite3.connect("clipboard.db")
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
# ADD TO DATABASE
# -------------------------
def add_to_history(text):
    clip_type = classify_clipboard_item(text)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO clipboard (text, type, timestamp) VALUES (?, ?, ?)",
        (text, clip_type, ts),
    )
    conn.commit()
    print(f"Saved: {clip_type} -> {text[:50]}")


# -------------------------
# SEARCH FUNCTION
# -------------------------


def search_history(keyword):
    cursor.execute(
        "SELECT id, type, timestamp, text FROM clipboard WHERE text LIKE ? ORDER BY id DESC",
        (f"%{keyword}%",),
    )
    results = cursor.fetchall()
    print(f"\nSearch results for '{keyword}':")
    for row in results:
        print(f"[{row[0]}] {row[1]} @ {row[2]} -> {row[3][:50]}")
    if not results:
        print("No matches found.")
        return

    # Ask if user wants to copy something back
    choice = input(
        "\nEnter ID to copy back to clipboard (or press Enter to skip): "
    ).strip()
    if choice.isdigit():
        cursor.execute("SELECT text FROM clipboard WHERE id = ?", (choice,))
        row = cursor.fetchone()
        if row:
            pyperclip.copy(row[0])
            print(f"Copied ID {choice} back to clipboard!")
        else:
            print("Invalid ID.")


# -------------------------
# MAIN LISTENER
# -------------------------
def main():
    print("Listening to clipboard... Press Ctrl+C to stop.")
    last_text = ""
    try:
        while True:
            text = pyperclip.paste()
            if text != last_text and text.strip() != "":
                last_text = text
                add_to_history(text)
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopped listening.")
        while True:
            keyword = input("\nEnter search keyword (or 'exit'): ").strip()
            if keyword.lower() == "exit":
                break
            search_history(keyword)


if __name__ == "__main__":
    main()
