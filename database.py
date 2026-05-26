import sqlite3

def initialize_db():
    conn = sqlite3.connect("prompts.db")
    cursor = conn.cursor()
    
    # প্রম্পট টেবিল তৈরি
    cursor.execute('''CREATE TABLE IF NOT EXISTS prompts 
                   (id INTEGER PRIMARY KEY, title TEXT, content TEXT, category TEXT, is_default BOOLEAN)''')
    
    # চেক করা হচ্ছে আগে থেকে ডাটা আছে কিনা
    cursor.execute("SELECT COUNT(*) FROM prompts")
    if cursor.fetchone()[0] == 0:
        # আপনার দেওয়া কিছু ডিফল্ট প্রম্পট এখানে অ্যাড করুন
        default_prompts = [
            ("Logo Concept", "Create a minimalist logo for a [Business_Type] using [Primary_Color] and [Secondary_Color].", "Design", True),
            ("Stock Image Keywords", "Generate 50 SEO keywords for a photo of [Subject] in [Environment].", "Stock", True),
            ("JSX Scripting Help", "Write an Adobe Illustrator ExtendScript to [Action] for all selected objects.", "Automation", True),
            ("Python Debugger", "Fix this Python code and explain why it failed: [Code_Snippet]", "Coding", True)
        ]
        cursor.executemany("INSERT INTO prompts (title, content, category, is_default) VALUES (?, ?, ?, ?)", default_prompts)
    
    conn.commit()
    conn.close()

def fetch_all_prompts():
    conn = sqlite3.connect("prompts.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, content, category FROM prompts")
    data = cursor.fetchall()
    conn.close()
    return data