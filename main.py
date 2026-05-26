import customtkinter as ctk
import sqlite3
from tkinter import messagebox, filedialog
import pyperclip 
import datetime
import os

# --- Database Initialization ---
def init_db():
    conn = sqlite3.connect("prompt_book_final.db")
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS prompts 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       title TEXT, content TEXT, category TEXT, date TEXT)''')
    
    cursor.execute("SELECT COUNT(*) FROM prompts")
    if cursor.fetchone()[0] == 0:
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        defaults = [
            ("Creative Storyteller", "Write a captivating sci-fi story about...", "Creative", now),
            ("Code Review Expert", "Analyze this code for security vulnerabilities:", "Coding", now),
            ("SEO Meta Generator", "Create high-performing meta descriptions for...", "Marketing", now)
        ]
        cursor.executemany("INSERT INTO prompts (title, content, category, date) VALUES (?, ?, ?, ?)", defaults)
    conn.commit()
    conn.close()

class PromptBookFinal(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Prompt Book Ultimate v3.0")
        self.geometry("1150x720")
        ctk.set_appearance_mode("dark")
        self.selected_id = None
        
        init_db()

        # Layout Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR SECTION ---
        self.sidebar = ctk.CTkFrame(self, width=300, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.logo = ctk.CTkLabel(self.sidebar, text="PROMPT BOOK", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo.pack(pady=30)

        # Search Bar
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.load_prompts())
        self.search_entry = ctk.CTkEntry(self.sidebar, placeholder_text="🔍 Search prompts...", textvariable=self.search_var)
        self.search_entry.pack(padx=20, pady=(0, 10), fill="x")

        # Dynamic Category Filter (ComboBox)
        self.cat_filter = ctk.CTkComboBox(self.sidebar, values=["All Categories"], command=lambda x: self.load_prompts())
        self.cat_filter.set("All Categories")
        self.cat_filter.pack(padx=20, pady=10, fill="x")

        # Scrollable List of Prompts
        self.prompt_list_frame = ctk.CTkScrollableFrame(self.sidebar, label_text="Your Library", fg_color="transparent")
        self.prompt_list_frame.pack(padx=10, pady=10, fill="both", expand=True)

        # Dark Mode Switcher
        self.theme_switch = ctk.CTkSwitch(self.sidebar, text="Dark Mode", command=self.toggle_theme)
        self.theme_switch.select()
        self.theme_switch.pack(pady=20)

        # --- MAIN EDITOR SECTION ---
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.grid(row=0, column=1, padx=25, pady=25, sticky="nsew")

        # Header Actions (Title & Copy)
        self.header_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(0, 15))

        self.title_entry = ctk.CTkEntry(self.header_frame, placeholder_text="Prompt Title...", font=("Segoe UI", 20, "bold"), height=50)
        self.title_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.copy_btn = ctk.CTkButton(self.header_frame, text="📋 Copy", width=90, fg_color="#546e7a", command=self.copy_to_clipboard)
        self.copy_btn.pack(side="right")

        # Info Actions (Category & Real-time Stats)
        self.info_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.info_frame.pack(fill="x", pady=5)

        self.cat_entry = ctk.CTkEntry(self.info_frame, placeholder_text="Add/Edit Category", width=220)
        self.cat_entry.pack(side="left", padx=(0, 10))

        self.stats_label = ctk.CTkLabel(self.info_frame, text="Words: 0 | Chars: 0", font=("Arial", 13))
        self.stats_label.pack(side="right")

        # Large Textbox for Prompt Content
        self.content_box = ctk.CTkTextbox(self.main_container, font=("Consolas", 16), undo=True, wrap="word")
        self.content_box.pack(fill="both", expand=True, pady=10)
        self.content_box.bind("<KeyRelease>", self.update_stats)

        # Primary Action Buttons
        self.actions_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.actions_frame.pack(fill="x", pady=10)

        self.btn_save = ctk.CTkButton(self.actions_frame, text="Save / Update", fg_color="#2ecc71", hover_color="#27ae60", command=self.save_prompt)
        self.btn_save.pack(side="left", padx=5)

        self.btn_new = ctk.CTkButton(self.actions_frame, text="New Blank", fg_color="#f39c12", hover_color="#e67e22", command=self.clear_ui)
        self.btn_new.pack(side="left", padx=5)

        self.btn_delete = ctk.CTkButton(self.actions_frame, text="Delete", fg_color="#e74c3c", hover_color="#c0392b", command=self.delete_prompt)
        self.btn_delete.pack(side="left", padx=5)

        self.btn_export = ctk.CTkButton(self.actions_frame, text="Export .txt", fg_color="#3498db", command=self.export_single)
        self.btn_export.pack(side="right", padx=5)

        self.btn_bulk = ctk.CTkButton(self.actions_frame, text="Bulk Backup", fg_color="#9b59b6", command=self.export_all)
        self.btn_bulk.pack(side="right", padx=5)

        # Status Footer
        self.status_bar = ctk.CTkLabel(self, text="Application Ready", anchor="w", padx=25, fg_color=("#dbdbdb", "#2b2b2b"), height=30)
        self.status_bar.grid(row=1, column=0, columnspan=2, sticky="ew")

        # Initial Application Load
        self.refresh_categories()
        self.load_prompts()

    # --- FUNCTIONALITY ---

    def refresh_categories(self):
        """Database থেকে ইউনিক ক্যাটাগরি নিয়ে ড্রপডাউন রিফ্রেশ করে"""
        conn = sqlite3.connect("prompt_book_final.db")
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM prompts WHERE category != ''")
        categories = [row[0] for row in cursor.fetchall()]
        conn.close()

        updated_list = ["All Categories"] + sorted(categories)
        self.cat_filter.configure(values=updated_list)
        
        # যদি বর্তমান ফিল্টার ক্যাটাগরি ডিলিট হয়ে যায় তবে রিসেট হবে
        if self.cat_filter.get() not in updated_list:
            self.cat_filter.set("All Categories")

    def load_prompts(self):
        """সার্চ এবং ফিল্টার অনুযায়ী প্রম্পট লিস্ট লোড করে"""
        for widget in self.prompt_list_frame.winfo_children():
            widget.destroy()

        search_q = self.search_var.get().strip()
        cat_q = self.cat_filter.get()

        conn = sqlite3.connect("prompt_book_final.db")
        cursor = conn.cursor()
        
        sql = "SELECT id, title FROM prompts WHERE title LIKE ?"
        params = [f'%{search_q}%']
        
        if cat_q != "All Categories":
            sql += " AND category = ?"
            params.append(cat_q)

        cursor.execute(sql, params)
        rows = cursor.fetchall()
        
        for pid, title in rows:
            btn = ctk.CTkButton(self.prompt_list_frame, text=f" ➤ {title}", anchor="w", fg_color="transparent", 
                                text_color=("black", "white"), hover_color=("#cfcfcf", "#3d3d3d"),
                                command=lambda i=pid: self.fetch_details(i))
            btn.pack(fill="x", pady=1)
        
        self.status_bar.configure(text=f"Database Connected | Total Prompts: {len(rows)}")
        conn.close()

    def fetch_details(self, pid):
        self.selected_id = pid
        conn = sqlite3.connect("prompt_book_final.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM prompts WHERE id=?", (pid,))
        data = cursor.fetchone()
        conn.close()

        if data:
            self.title_entry.delete(0, "end")
            self.title_entry.insert(0, data[1])
            self.content_box.delete("1.0", "end")
            self.content_box.insert("1.0", data[2])
            self.cat_entry.delete(0, "end")
            self.cat_entry.insert(0, data[3])
            self.update_stats()
            self.status_bar.configure(text=f"Editing: {data[1]}")

    def save_prompt(self):
        title = self.title_entry.get().strip()
        content = self.content_box.get("1.0", "end-1c").strip()
        category = self.cat_entry.get().strip() or "General"
        date_now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

        if not title or not content:
            messagebox.showwarning("Warning", "Title and Content are mandatory!")
            return

        conn = sqlite3.connect("prompt_book_final.db")
        cursor = conn.cursor()
        
        try:
            if self.selected_id:
                cursor.execute("UPDATE prompts SET title=?, content=?, category=?, date=? WHERE id=?", 
                               (title, content, category, date_now, self.selected_id))
                msg = "Prompt Updated!"
            else:
                cursor.execute("INSERT INTO prompts (title, content, category, date) VALUES (?, ?, ?, ?)", 
                               (title, content, category, date_now))
                msg = "New Prompt Saved!"
            
            conn.commit()
            messagebox.showinfo("Success", msg)
            self.refresh_categories()
            self.load_prompts()
            self.clear_ui()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            conn.close()

    def delete_prompt(self):
        if not self.selected_id: return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this prompt?"):
            conn = sqlite3.connect("prompt_book_final.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM prompts WHERE id=?", (self.selected_id,))
            conn.commit()
            conn.close()
            
            self.clear_ui()
            self.refresh_categories()
            self.load_prompts()

    def clear_ui(self):
        self.selected_id = None
        self.title_entry.delete(0, "end")
        self.cat_entry.delete(0, "end")
        self.content_box.delete("1.0", "end")
        self.update_stats()
        self.status_bar.configure(text="Ready for new input")

    def copy_to_clipboard(self):
        content = self.content_box.get("1.0", "end-1c").strip()
        if content:
            pyperclip.copy(content)
            self.status_bar.configure(text="Copied to clipboard!")
        else:
            messagebox.showwarning("Empty", "Nothing to copy!")

    def update_stats(self, event=None):
        content = self.content_box.get("1.0", "end-1c").strip()
        self.stats_label.configure(text=f"Words: {len(content.split())} | Chars: {len(content)}")

    def toggle_theme(self):
        ctk.set_appearance_mode("dark" if self.theme_switch.get() else "light")

    def export_single(self):
        title = self.title_entry.get().strip() or "Untitled_Prompt"
        content = self.content_box.get("1.0", "end-1c").strip()
        if not content: return
        
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=f"{title}.txt")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"PROMPT TITLE: {title}\nCATEGORY: {self.cat_entry.get()}\n")
                f.write("-" * 40 + "\n\n" + content)
            messagebox.showinfo("Export Success", f"Saved to {os.path.basename(path)}")

    def export_all(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="Prompts_Full_Backup.txt")
        if path:
            conn = sqlite3.connect("prompt_book_final.db")
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM prompts")
            rows = cursor.fetchall()
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"PROMPT BOOK BACKUP - {datetime.datetime.now()}\n")
                f.write("=" * 50 + "\n\n")
                for row in rows:
                    f.write(f"TITLE: {row[1]}\nCAT: {row[3]}\nDATE: {row[4]}\nCONTENT:\n{row[2]}\n")
                    f.write("\n" + "-"*30 + "\n\n")
            conn.close()
            messagebox.showinfo("Backup Success", "All data backed up successfully!")

if __name__ == "__main__":
    app = PromptBookFinal()
    app.mainloop()