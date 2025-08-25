# Context-Aware Clipboard Manager

A lightweight **clipboard history manager** for Windows that automatically categorizes your copied content (URLs, code snippets, passwords, etc.) and lets you **search and restore** clipboard entries easily through a clean GUI.

---

## **Why this project?**
Most people copy/paste multiple items daily, but the clipboard only remembers the **last** thing you copied. This tool solves that problem by:
- **Storing your entire clipboard history**
- **Auto-tagging content** (URL, code, password?)
- **Allowing quick search and one-click restore**
- **Running silently in the background with real-time updates**

---

## **Features**
- 📝 **Real-time clipboard monitoring** (auto-save every copy)
- 🔖 **Smart classification** using regex rules:
  - URLs → `http://` / `https://`
  - Code snippets → detect keywords or braces
  - Passwords → detect high-entropy tokens
- 🔎 **Fast search bar** to filter clipboard history
- 📋 **One-click restore**: Double-click any entry to copy it back
- 💾 **Persistent history** stored in SQLite (never lose past clips)
- 🎨 **GUI interface** built with Tkinter
- (Optional) **Password masking or auto-expiry** for sensitive content

---

## **Tech Stack**
- **Language:** Python 3.x  
- **Clipboard Access:** [pyperclip](https://pypi.org/project/pyperclip/)  
- **Database:** SQLite (built-in, no extra setup)  
- **GUI:** Tkinter (standard Python library)  
- **Threading:** Background listener for real-time updates  

---

## **Installation & Usage**

### **1. Clone the repository**
```bash
git clone https://github.com/<your-username>/context-aware-clipboard-manager.git
cd context-aware-clipboard-manager
