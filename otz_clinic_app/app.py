# # gui.py - OTZ Clinic Management System (Final Corrected)
# import sqlite3
# import os
# import tkinter as tk
# from tkinter import ttk, messagebox, filedialog  # Added filedialog for Excel upload
# import matplotlib.pyplot as plt
# from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
# from datetime import datetime
# import csv
# try:
#     from tkcalendar import DateEntry  # pip install tkcalendar
# except ImportError:
#     pass
# # Keep pandas here for Excel support
# try:
#     import pandas as pd
# except ImportError:
#     pass

# # --- Paths ---
# DB_PATH = "clinic_tracking_system/database/clinic_data.db"
# os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# # --- Helper: Connect to DB ---
# def get_connection():
#     return sqlite3.connect(DB_PATH)

# # --- Initialize Database ---
# def init_db():
#     conn = get_connection()
#     cursor = conn.cursor()

#     # Add date_of_birth column if not exists
#     try:
#         cursor.execute("ALTER TABLE patients ADD COLUMN date_of_birth TEXT")
#         print("✅ Added 'date_of_birth' column.")
#     except sqlite3.OperationalError:
#         print("🟢 Column 'date_of_birth' already exists.")

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS patients (
#             patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
#             clinic_number TEXT UNIQUE NOT NULL,
#             name TEXT NOT NULL,
#             age INTEGER,
#             gender TEXT,
#             phone TEXT,
#             registration_date TEXT NOT NULL,
#             date_of_birth TEXT,
#             status TEXT DEFAULT 'Active'
#         )
#     """)
#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS visits (
#             visit_id INTEGER PRIMARY KEY AUTOINCREMENT,
#             patient_id INTEGER NOT NULL,
#             visit_date TEXT NOT NULL,
#             purpose_drug_only BOOLEAN,
#             purpose_drugs_test BOOLEAN,
#             purpose_complaint BOOLEAN,
#             vl_test_ordered BOOLEAN,
#             vl_value INTEGER,
#             vl_status TEXT,
#             notes TEXT,
#             FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
#         )
#     """)
#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS appointments (
#             appt_id INTEGER PRIMARY KEY AUTOINCREMENT,
#             patient_id INTEGER NOT NULL,
#             appt_date TEXT NOT NULL,
#             reason TEXT,
#             status TEXT DEFAULT 'Scheduled',
#             FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
#         )
#     """)
#     conn.commit()
#     conn.close()

# init_db()

# # --- Function: Calculate Age from DOB ---
# def calculate_age(dob_str):
#     """Calculate age from DD-MM-YYYY string"""
#     try:
#         day, month, year = map(int, dob_str.split('-'))
#         birth = datetime(year, month, day)
#         today = datetime.now()
#         return today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
#     except:
#         return None

# # --- Update All Ages on Startup ---
# def update_all_ages():
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("SELECT patient_id, date_of_birth FROM patients WHERE date_of_birth IS NOT NULL")
#     rows = cursor.fetchall()
#     updated = 0
#     for pid, dob in rows:
#         new_age = calculate_age(dob)
#         if new_age is not None:
#             cursor.execute("UPDATE patients SET age = ? WHERE patient_id = ?", (new_age, pid))
#             updated += 1
#     conn.commit()
#     conn.close()
#     print(f"✅ Updated ages for {updated} patients")

# # --- Fix All Genders: Convert "F" → "Female", "M" → "Male" ---
# def fix_all_genders():
#     conn = get_connection()
#     cursor = conn.cursor()
#     # Fix all 'M' → 'Male'
#     cursor.execute("UPDATE patients SET gender = 'Male' WHERE gender = 'M'")
#     # Fix all 'F' → 'Female'
#     cursor.execute("UPDATE patients SET gender = 'Female' WHERE gender = 'F'")
#     conn.commit()
#     conn.close()
#     messagebox.showinfo("Success", "✅ All 'M' and 'F' converted to 'Male' and 'Female'")
#     show_charts()  # Refresh dashboard immediately

# # --- Get Graduated Count ---
# def get_graduated_count():
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("SELECT COUNT(*) FROM patients WHERE age >= 25 AND clinic_number LIKE 'MHP-%'")
#     result = cursor.fetchone()
#     conn.close()
#     return result[0] if result else 0

# # === MAIN WINDOW ===
# root = tk.Tk()
# root.title("🏥 OTZ Clinic Management System")
# root.geometry("1300x750")
# root.configure(bg='#f0f4f8')

# # Header
# header = tk.Label(root, text="OTZ CLINIC MANAGEMENT SYSTEM", 
#                   font=("Arial", 18, "bold"), bg="#003366", fg="white")
# header.pack(fill=tk.X, ipady=10)

# subheader = tk.Label(root, text="Patient Tracking • Viral Load • Graduation Alerts",
#                      font=("Arial", 10), bg="#003366", fg="lightgray")
# subheader.pack(fill=tk.X)

# # Today's Date
# today_str = datetime.now().strftime("%d-%m-%Y")
# date_label = tk.Label(root, text=f"📅 Today: {today_str}", 
#                       font=("Arial", 10), bg='#f0f4f8', fg='gray')
# date_label.pack(pady=5)

# # === STATS FRAME ===
# stats_frame = tk.Frame(root, bg='white', relief="solid", bd=1)
# stats_frame.place(x=20, y=80, width=1260, height=100)

# # We'll move stats setup to the end so all functions are defined first

# # === CHARTS FRAME ===
# charts_frame = tk.Frame(root, bg='white', relief="solid", bd=1)
# charts_frame.place(x=20, y=190, width=1260, height=450)

# def show_charts():
#     # Clear everything inside charts_frame
#     for widget in charts_frame.winfo_children():
#         widget.destroy()

#     fig = plt.Figure(figsize=(12, 8), dpi=80)
#     grid = fig.add_gridspec(3, 2, hspace=0.5)
#     conn = get_connection()
#     cursor = conn.cursor()

#     # 1. Gender Distribution (Pie)
#     ax1 = fig.add_subplot(grid[0, 0])
#     cursor.execute("SELECT gender, COUNT(*) FROM patients GROUP BY gender")
#     data = cursor.fetchall()
#     if data:
#         labels = [row[0] for row in data]
#         sizes = [row[1] for row in data]
#         ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=['#ff9999','#66b3ff','#99ff99'])
#         ax1.set_title("Gender Distribution")

#     # 2. Suppression by Gender
#     ax2 = fig.add_subplot(grid[0, 1])
#     cursor.execute("""
#         SELECT p.gender, 
#                SUM(CASE WHEN v.vl_status = 'Suppressed' THEN 1 ELSE 0 END),
#                COUNT(v.vl_value)
#         FROM patients p JOIN visits v ON p.patient_id = v.patient_id
#         WHERE v.vl_value IS NOT NULL
#         GROUP BY p.gender
#     """)
#     suppression_data = cursor.fetchall()
#     if suppression_data:
#         genders = []
#         rates = []
#         for gender, suppressed, total in suppression_data:
#             rate = (suppressed / total * 100) if total > 0 else 0
#             genders.append(gender)
#             rates.append(rate)
#         bars = ax2.bar(genders, rates, color=['#ff9999','#66b3ff','#99ff99'], alpha=0.8)
#         ax2.set_title("VL Suppression Rate by Gender")
#         ax2.set_ylabel("Rate (%)")
#         ax2.set_ylim(0, 100)
#         for bar, rate in zip(bars, rates):
#             ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
#                      f'{rate:.1f}%', ha='center', va='bottom')

#     # 3. Suppression by Age Group
#     ax3 = fig.add_subplot(grid[1:, :])
#     age_bins = [(5,9), (10,14), (15,19), (20,25)]
#     age_labels = ["5-9", "10-14", "15-19", "20-25"]
#     suppression_rates = []
#     for low, high in age_bins:
#         cursor.execute("""
#             SELECT 
#                 SUM(CASE WHEN v.vl_status = 'Suppressed' THEN 1 ELSE 0 END),
#                 COUNT(v.vl_value)
#             FROM patients p JOIN visits v ON p.patient_id = v.patient_id
#             WHERE v.vl_value IS NOT NULL AND p.age BETWEEN ? AND ?
#         """, (low, high))
#         suppressed, total = cursor.fetchone()
#         rate = (suppressed / total * 100) if total > 0 else 0
#         suppression_rates.append(rate)
#     bars3 = ax3.bar(age_labels, suppression_rates, color='skyblue', edgecolor='black')
#     ax3.set_title("Viral Load Suppression by Age Group")
#     ax3.set_ylabel("Suppression Rate (%)")
#     ax3.set_ylim(0, 100)
#     for bar, rate in zip(bars3, suppression_rates):
#         ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
#                  f'{rate:.1f}%', ha='center', va='bottom')

#     conn.close()

#     # Attach plot to Tkinter
#     canvas = FigureCanvasTkAgg(fig, master=charts_frame)
#     canvas.draw()
#     canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# show_charts()

# # === MENU BAR ===
# menubar = tk.Menu(root)
# root.config(menu=menubar)

# dashboard_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="🏠 Dashboard", menu=dashboard_menu)
# dashboard_menu.add_command(label="Refresh Charts", command=show_charts)
# dashboard_menu.add_separator()
# dashboard_menu.add_command(label="Exit", command=root.destroy)

# patient_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="👥 Patients", menu=patient_menu)

# vl_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="🧬 Viral Load", menu=vl_menu)

# appt_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="📅 Appointments", menu=appt_menu)

# export_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="📤 Export Data", menu=export_menu)

# help_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="ℹ️ Help", menu=help_menu)
# help_menu.add_command(label="About", 
#     command=lambda: messagebox.showinfo("About", "OTZ Clinic Management System\nBuilt for safe, offline patient tracking"))

# status_bar = tk.Label(root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W, bg='white', fg='gray')
# status_bar.pack(side=tk.BOTTOM, fill=tk.X)

# # === ALL FUNCTIONS BELOW ===

# def open_register_patient():
#     reg_window = tk.Toplevel(root)
#     reg_window.title("➕ Register New Patient")
#     reg_window.geometry("550x450")
#     reg_window.configure(bg='#f8f9fa')
#     reg_window.grab_set()
#     tk.Label(reg_window, text="Register New Patient", font=("Arial", 14, "bold"),
#              bg='#f8f9fa', fg="#003366").pack(pady=10)
#     tk.Label(reg_window, text="Clinic Number (e.g., MH-24-0009 or MHP-24-0008)",
#              bg='#f8f9fa').pack(pady=5)
#     hno_entry = tk.Entry(reg_window, width=30, font=("Arial", 10))
#     hno_entry.pack()
#     tk.Label(reg_window, text="Full Name", bg='#f8f9fa').pack(pady=5)
#     name_entry = tk.Entry(reg_window, width=30, font=("Arial", 10))
#     name_entry.pack()
#     # --- Date of Birth with Calendar ---
#     tk.Label(reg_window, text="Date of Birth", bg='#f8f9fa').pack(pady=5)
#     dob_entry = DateEntry(reg_window, width=27, background='darkblue',
#                           foreground='white', borderwidth=2, font=("Arial", 10),
#                           date_pattern='dd-mm-yyyy')  # Matches your system
#     dob_entry.pack(pady=5)
#     tk.Label(reg_window, text="Gender", bg='#f8f9fa').pack(pady=5)
#     gender_var = tk.StringVar(value="Male")
#     tk.Radiobutton(reg_window, text="Male", variable=gender_var, value="Male",
#                    bg='#f8f9fa').pack()
#     tk.Radiobutton(reg_window, text="Female", variable=gender_var, value="Female",
#                    bg='#f8f9fa').pack()
#     tk.Radiobutton(reg_window, text="Other", variable=gender_var, value="Other",
#                    bg='#f8f9fa').pack()
#     tk.Label(reg_window, text="Phone", bg='#f8f9fa').pack(pady=5)
#     phone_entry = tk.Entry(reg_window, width=30, font=("Arial", 10))
#     phone_entry.pack()
#     def save_patient():
#         hno = hno_entry.get().strip()
#         name = name_entry.get().strip()
#         dob = dob_entry.get()  # e.g., "15-03-2008"
#         gender = gender_var.get()
#         phone = phone_entry.get().strip()
#         reg_date = datetime.now().strftime("%d-%m-%Y")
#         if not hno or not name:
#             messagebox.showerror("Error", "Clinic Number and Name are required.")
#             return
#         age = calculate_age(dob)
#         if age is None:
#             messagebox.showerror("Error", "Invalid Date of Birth.")
#             return
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 INSERT INTO patients (clinic_number, name, age, gender, phone, registration_date, date_of_birth)
#                 VALUES (?, ?, ?, ?, ?, ?, ?)
#             """, (hno, name, age, gender, phone, reg_date, dob))
#             conn.commit()
#             conn.close()
#             messagebox.showinfo("Success", f"✅ Patient '{name}' registered! Age: {age}")
#             reg_window.destroy()
#             show_charts()  # Refresh dashboard
#         except sqlite3.IntegrityError:
#             messagebox.showerror("Error", f"Clinic number '{hno}' already exists.")
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(reg_window, text="💾 Save Patient", font=("Arial", 10, "bold"),
#               bg="#28a745", fg="white", command=save_patient).pack(pady=20)
#     tk.Button(reg_window, text="Cancel", font=("Arial", 10),
#               command=reg_window.destroy).pack()

# def open_search_and_visit():
#     search_window = tk.Toplevel(root)
#     search_window.title("🔍 Search Patient & Record Visit")
#     search_window.geometry("700x600")
#     search_window.configure(bg='#f8f9fa')
#     search_window.grab_set()
#     tk.Label(search_window, text="Search Patient", font=("Arial", 14, "bold"),
#              bg='#f8f9fa', fg="#003366").pack(pady=10)
#     tk.Label(search_window, text="Enter Name or Clinic Number:", bg='#f8f9fa').pack(pady=5)
#     search_entry = tk.Entry(search_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(search_window, width=80, height=10, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     search_results = []
    
#     def perform_search():
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         nonlocal search_results
#         search_results.clear()
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, clinic_number, name, age, gender, phone, registration_date
#                     FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, clinic_number, name, age, gender, phone, registration_date
#                     FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             updated_results = []
#             for row in results:
#                 patient_id = row[0]
#                 cursor.execute("""
#                     SELECT appt_date FROM appointments 
#                     WHERE patient_id = ? AND status = 'Scheduled' 
#                     ORDER BY appt_date ASC LIMIT 1
#                 """, (patient_id,))
#                 appt_row = cursor.fetchone()
#                 next_appt = appt_row[0] if appt_row else "None"
#                 updated_results.append(row + (next_appt,))
#             conn.close()
#             if not updated_results:
#                 result_listbox.insert(tk.END, "No patients found.")
#             else:
#                 for row in updated_results:
#                     next_appt = row[7]
#                     display_text = f"{row[1]} | {row[2]} | {row[3]} | {row[4]}"
#                     if next_appt != "None":
#                         display_text += f" | 📅 Next: {next_appt}"
#                     result_listbox.insert(tk.END, display_text)
#                 search_results.extend(updated_results)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
    
#     tk.Button(search_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
    
#     def start_visit():
#         selection = result_listbox.curselection()
#         if not selection:
#             messagebox.showwarning("Selection", "Please select a patient from the list.")
#             return
#         selected_row = search_results[selection[0]]
#         patient_id = selected_row[0]
#         name = selected_row[2]
        
#         visit_window = tk.Toplevel(search_window)
#         visit_window.title(f"Record Visit: {name}")
#         visit_window.geometry("500x400")
#         visit_window.configure(bg='white')
#         visit_window.grab_set()
        
#         tk.Label(visit_window, text=f"Record Visit for {name}",
#                  font=("Arial", 12, "bold"), bg='white').pack(pady=10)
        
#         # 🔥 CUSTOM DATE SELECTION
#         tk.Label(visit_window, text="Visit Date:", bg='white', font=("Arial", 10)).pack(pady=5)
#         date_entry = DateEntry(
#             visit_window,
#             date_pattern='dd-mm-yyyy',
#             font=("Arial", 10),
#             background='darkblue',
#             foreground='white'
#         )
#         date_entry.set_date(datetime.now())  # Default to today
#         date_entry.pack(pady=5)
        
#         tk.Label(visit_window, text="Purpose of Visit", bg='white', font=("Arial", 10, "bold")).pack(pady=5)
#         purpose_var = tk.StringVar(value="drug_only")
#         tk.Radiobutton(visit_window, text="💊 Drug Pickup Only", variable=purpose_var, value="drug_only",
#                        bg='white').pack(anchor='w', padx=20)
#         tk.Radiobutton(visit_window, text="💊+🧬 Drugs + Viral Load Test", variable=purpose_var, value="drugs_test",
#                        bg='white').pack(anchor='w', padx=20)
#         tk.Radiobutton(visit_window, text="⚠️ Complaint / Clinical Issue", variable=purpose_var, value="complaint",
#                        bg='white').pack(anchor='w', padx=20)
        
#         tk.Label(visit_window, text="Notes (optional)", bg='white').pack(pady=5)
#         notes_entry = tk.Entry(visit_window, width=40)
#         notes_entry.pack()
        
#         def save_visit():
#             purpose = purpose_var.get()
#             drug_only = 1 if purpose == "drug_only" else 0
#             drugs_test = 1 if purpose == "drugs_test" else 0
#             complaint = 1 if purpose == "complaint" else 0
#             vl_test_ordered = 1 if purpose == "drugs_test" else 0
#             visit_date = date_entry.get()  # ← This is now user-selected!
#             notes = notes_entry.get().strip()
            
#             try:
#                 conn = get_connection()
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     INSERT INTO visits 
#                     (patient_id, visit_date, purpose_drug_only, purpose_drugs_test, 
#                      purpose_complaint, vl_test_ordered, notes)
#                     VALUES (?, ?, ?, ?, ?, ?, ?)
#                 """, (patient_id, visit_date, drug_only, drugs_test, complaint, vl_test_ordered, notes))
#                 conn.commit()
#                 conn.close()
#                 messagebox.showinfo("Success", f"✅ Visit recorded for {name} on {visit_date}!")
#                 visit_window.destroy()
#                 search_window.destroy()
#                 show_charts()  # Refresh dashboard
#             except Exception as e:
#                 messagebox.showerror("Error", f"Failed to save visit: {e}")
                
#         tk.Button(visit_window, text="💾 Save Visit", bg="#28a745", fg="white",
#                   font=("Arial", 10, "bold"), command=save_visit).pack(pady=20)
#         tk.Button(visit_window, text="Cancel", command=visit_window.destroy).pack()
    
#     tk.Button(search_window, text="➡️ Record Visit for Selected", command=start_visit,
#               bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
#     tk.Button(search_window, text="Close", command=search_window.destroy).pack(pady=10)

# def open_view_all_clients():
#     clients_window = tk.Toplevel(root)
#     clients_window.title("📋 All Registered Patients")
#     clients_window.geometry("1000x600")
#     clients_window.configure(bg='white')
#     clients_window.grab_set()
#     tk.Label(clients_window, text="ALL REGISTERED PATIENTS", 
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     columns = ("Clinic No.", "Name", "Age", "Gender", "Phone", "Reg Date", "Next Appt")
#     tree = ttk.Treeview(clients_window, columns=columns, show="headings", height=25)
#     for col in columns:
#         tree.heading(col, text=col)
#         tree.column(col, width=100, anchor="center")
#     scrollbar = ttk.Scrollbar(clients_window, orient="vertical", command=tree.yview)
#     tree.configure(yscrollcommand=scrollbar.set)
#     scrollbar.pack(side="right", fill="y")
#     tree.pack(fill="both", expand=True, padx=20, pady=10)
#     visited_today = set()
#     today_str = datetime.now().strftime("%d-%m-%Y")
#     conn_temp = get_connection()
#     cursor_temp = conn_temp.cursor()
#     cursor_temp.execute("""
#         SELECT p.clinic_number FROM patients p
#         JOIN visits v ON p.patient_id = v.patient_id
#         WHERE v.visit_date = ?
#     """, (today_str,))
#     for row in cursor_temp.fetchall():
#         visited_today.add(row[0])
#     conn_temp.close()
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT p.clinic_number, p.name, p.age, p.gender, p.phone, p.registration_date,
#                    MIN(a.appt_date) as next_appt
#             FROM patients p
#             LEFT JOIN appointments a ON p.patient_id = a.patient_id AND a.status = 'Scheduled'
#             GROUP BY p.patient_id
#             ORDER BY p.registration_date DESC
#         """)
#         rows = cursor.fetchall()
#         conn.close()
#         for row in rows:
#             next_appt = row[6] if len(row) > 6 and row[6] else "None"
#             values = (row[0], row[1], row[2], row[3], row[4], row[5], next_appt)
#             item = tree.insert("", "end", values=values)
#             if row[0] in visited_today:
#                 tree.item(item, tags=('visited',))
#                 tree.tag_configure('visited', foreground='green')
#         def on_tree_click(event):
#             item = tree.identify('item', event.x, event.y)
#             column = tree.identify_column(event.x)
#             if column == "#7":  # Action column
#                 values = tree.item(item, "values")
#                 clinic_num = values[0]
#                 name = values[1]
#                 if clinic_num in visited_today:
#                     messagebox.showinfo("Already Visited", f"✅ {name} has already visited today.")
#                     return
#                 conn = get_connection()
#                 cursor = conn.cursor()
#                 cursor.execute("SELECT patient_id FROM patients WHERE clinic_number = ?", (clinic_num,))
#                 result = cursor.fetchone()
#                 if result:
#                     patient_id = result[0]
#                     today = datetime.now().strftime("%d-%m-%Y")
#                     cursor.execute("""
#                         INSERT INTO visits (patient_id, visit_date, purpose_drug_only, notes)
#                         VALUES (?, ?, 1, 'Quick visit mark')
#                     """, (patient_id, today))
#                     conn.commit()
#                     conn.close()
#                     visited_today.add(clinic_num)
#                     new_values = (*values[:-1], "✅ Done")
#                     tree.item(item, values=new_values)
#                     tree.item(item, tags=('visited',))
#                     tree.tag_configure('visited', foreground='green')
#                     messagebox.showinfo("Visit", f"✅ {name} marked as visited today.")
#                     show_charts()
#         tree.bind("<ButtonRelease-1>", on_tree_click)
#     except Exception as e:
#         messagebox.showerror("Error", f"Failed to load patients: {e}")
#     tk.Button(clients_window, text="Close", command=clients_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# def open_enter_vl_result():
#     try:
#         from tkcalendar import DateEntry
#     except ImportError:
#         messagebox.showerror("Error", "Please install tkcalendar: pip install tkcalendar")
#         return
#     vl_window = tk.Toplevel(root)
#     vl_window.title("🧬 Enter Viral Load Result")
#     vl_window.geometry("800x600")
#     vl_window.configure(bg='white')
#     vl_window.grab_set()
#     tk.Label(vl_window, text="Enter Viral Load Result (Lab Report)",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     tk.Label(vl_window, text="Search by Name or Enter Clinic Number:",
#              bg='white').pack(pady=5)
#     search_entry = tk.Entry(vl_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(vl_window, width=100, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_patient_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_patient_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_patient_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_patient_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_patient_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_patient_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(vl_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     def show_pending_tests():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please search and select a patient first.")
#             return
#         tests_window = tk.Toplevel(vl_window)
#         tests_window.title(f"Pending VL Results for {selected_patient_name}")
#         tests_window.geometry("700x500")
#         tests_window.configure(bg='white')
#         tk.Label(tests_window, text=f"Pending VL Tests - {selected_patient_name}",
#                  font=("Arial", 12, "bold"), bg='white').pack(pady=10)
#         test_listbox = tk.Listbox(tests_window, width=80, height=10, font=("Arial", 10))
#         test_listbox.pack(pady=10)
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT visit_id, visit_date
#                 FROM visits
#                 WHERE patient_id = ? AND vl_test_ordered = 1 AND vl_value IS NULL
#                 ORDER BY visit_date DESC
#             """, (selected_patient_id,))
#             pending_tests = cursor.fetchall()
#             conn.close()
#             if not pending_tests:
#                 test_listbox.insert(tk.END, "No pending VL tests found.")
#             else:
#                 for vid, vdate in pending_tests:
#                     test_listbox.insert(tk.END, f"ID: {vid} | Date: {vdate}")
#             tk.Label(tests_window, text="Test Date Received:", bg='white').pack(pady=5)
#             date_entry = DateEntry(tests_window, date_pattern='dd-mm-yyyy', font=("Arial", 10))
#             date_entry.set_date(datetime.now())
#             date_entry.pack()
#             tk.Label(tests_window, text="Viral Load (copies/mL):", bg='white').pack(pady=5)
#             vl_entry = tk.Entry(tests_window, width=20, font=("Arial", 10))
#             vl_entry.pack()
#             tk.Label(tests_window, text="Notes (optional):", bg='white').pack(pady=5)
#             notes_entry = tk.Entry(tests_window, width=40)
#             notes_entry.pack()
#             def save_vl():
#                 try:
#                     vl_value = int(vl_entry.get().strip())
#                 except:
#                     messagebox.showerror("Invalid", "Please enter a valid number.")
#                     return
#                 visit_selection = test_listbox.curselection()
#                 if not visit_selection:
#                     messagebox.showwarning("Select", "Please select a test from the list.")
#                     return
#                 line_text = test_listbox.get(visit_selection[0])
#                 try:
#                     visit_id = int(line_text.split("|")[0].split(":")[1].strip())
#                 except:
#                     messagebox.showerror("Error", "Could not parse visit ID.")
#                     return
#                 notes = notes_entry.get().strip()
#                 vl_status = "Suppressed" if vl_value < 50 else "Not Suppressed"
#                 test_date = date_entry.get()
#                 try:
#                     conn = get_connection()
#                     cursor = conn.cursor()
#                     cursor.execute("""
#                         UPDATE visits SET vl_value = ?, vl_status = ?, notes = ?, visit_date = ?
#                         WHERE visit_id = ?
#                     """, (vl_value, vl_status, notes, test_date, visit_id))
#                     conn.commit()
#                     conn.close()
#                     messagebox.showinfo("Success", f"✅ VL Result saved: {vl_value} ({vl_status})")
#                     tests_window.destroy()
#                     vl_window.destroy()
#                     show_charts()
#                 except Exception as e:
#                     messagebox.showerror("Error", f"Save failed: {e}")
#             tk.Button(tests_window, text="💾 Save VL Result", bg="#28a745", fg="white",
#                       font=("Arial", 10, "bold"), command=save_vl).pack(pady=20)
#             tk.Button(tests_window, text="Close", command=tests_window.destroy).pack()
#         except Exception as e:
#             messagebox.showerror("Error", f"Load failed: {e}")
#     tk.Button(vl_window, text="➡️ Enter VL Result for Selected", command=show_pending_tests,
#               bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
#     tk.Button(vl_window, text="Close", command=vl_window.destroy).pack(pady=10)

# def open_schedule_appointment():
#     schedule_window = tk.Toplevel(root)
#     schedule_window.title("📅 Schedule Appointment")
#     schedule_window.geometry("600x400")
#     schedule_window.configure(bg='white')
#     schedule_window.grab_set()
#     tk.Label(schedule_window, text="Schedule Next Appointment",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     tk.Label(schedule_window, text="Enter Clinic Number or Search by Name:",
#              bg='white').pack(pady=5)
#     search_entry = tk.Entry(schedule_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(schedule_window, width=80, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(schedule_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     tk.Label(schedule_window, text="Appointment Date (DD-MM-YYYY):", bg='white').pack(pady=5)
#     date_entry = DateEntry(schedule_window, date_pattern='dd-mm-yyyy', font=("Arial", 10))
#     date_entry.set_date(datetime.now())
#     date_entry.pack()
#     tk.Label(schedule_window, text="Reason (e.g., Follow-up, VL Test):", bg='white').pack(pady=5)
#     reason_entry = tk.Entry(schedule_window, width=40, font=("Arial", 10))
#     reason_entry.pack()
#     def save_appointment():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please select a patient first.")
#             return
#         appt_date = date_entry.get()
#         reason = reason_entry.get().strip()
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 INSERT INTO appointments (patient_id, appt_date, reason)
#                 VALUES (?, ?, ?)
#             """, (selected_patient_id, appt_date, reason))
#             conn.commit()
#             conn.close()
#             messagebox.showinfo("Success", f"✅ Appointment scheduled for {selected_name} on {appt_date}")
#             schedule_window.destroy()
#             show_charts()
#         except Exception as e:
#             messagebox.showerror("Error", f"Save failed: {e}")
#     tk.Button(schedule_window, text="💾 Save Appointment", bg="#28a745", fg="white",
#               font=("Arial", 10, "bold"), command=save_appointment).pack(pady=20)
#     tk.Button(schedule_window, text="Close", command=schedule_window.destroy).pack(pady=5)

# def check_appointment_reminders():
#     reminder_window = tk.Toplevel(root)
#     reminder_window.title("🔔 Appointment Reminders")
#     reminder_window.geometry("800x500")
#     reminder_window.configure(bg='white')
#     reminder_window.grab_set()
#     tk.Label(reminder_window, text="APPOINTMENT REMINDER SYSTEM",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     today = datetime.now()
#     today_str = today.strftime("%d-%m-%Y")
#     tk.Label(reminder_window, text=f"TODAY: {today_str}", 
#              font=("Arial", 10, "bold"), bg='white', fg='blue').pack(pady=5)
#     reminder_listbox = tk.Listbox(reminder_window, width=100, height=20, font=("Arial", 10))
#     reminder_listbox.pack(pady=10, padx=20)
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT p.clinic_number, p.name, a.appt_date, a.reason
#             FROM appointments a
#             JOIN patients p ON a.patient_id = p.patient_id
#             WHERE a.status = 'Scheduled'
#             ORDER BY a.appt_date
#         """)
#         rows = cursor.fetchall()
#         conn.close()
#         has_alerts = False
#         for hno, name, appt_str, reason in rows:
#             try:
#                 appt_date = datetime.strptime(appt_str, "%d-%m-%Y")
#                 days_diff = (appt_date - today).days
#                 if days_diff == 21:
#                     msg = f"📅 3 WEEKS: {hno} | {name} | {appt_str} | {reason}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'orange'})
#                     has_alerts = True
#                 elif days_diff == 14:
#                     msg = f"📅 2 WEEKS: {hno} | {name} | {appt_str} | {reason}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'red'})
#                     has_alerts = True
#                 elif days_diff == 7:
#                     msg = f"📅 1 WEEK: {hno} | {name} | {appt_str} | {reason}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'purple'})
#                     has_alerts = True
#                 elif days_diff == 3:
#                     msg = f"📅 3 DAYS: {hno} | {name} | {appt_str} | {reason}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'blue'})
#                     has_alerts = True
#                 elif days_diff < 0:
#                     msg = f"❌ MISSED: {hno} | {name} | Was due on {appt_str}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'red'})
#                     has_alerts = True
#             except:
#                 continue
#         if not has_alerts:
#             reminder_listbox.insert(tk.END, "🟢 No upcoming or missed appointments.")
#             reminder_listbox.itemconfig(tk.END, {'fg': 'green'})
#     except Exception as e:
#         reminder_listbox.insert(tk.END, f"❌ Error loading appointments: {e}")
#         reminder_listbox.itemconfig(tk.END, {'fg': 'red'})
#     tk.Button(reminder_window, text="Close", command=reminder_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# def export_all_patients():
#     filename = f"all_patients_{datetime.now().strftime('%d-%m-%Y_%H%M')}.csv"
#     filepath = os.path.join("clinic_tracking_system/data_exports", filename)
#     os.makedirs(os.path.dirname(filepath), exist_ok=True)
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("SELECT clinic_number, name, age, gender, phone, registration_date FROM patients ORDER BY registration_date DESC")
#         rows = cursor.fetchall()
#         conn.close()
#         with open(filepath, "w", newline="", encoding="utf-8") as f:
#             writer = csv.writer(f)
#             writer.writerow(["Clinic Number", "Name", "Age", "Gender", "Phone", "Registration Date"])
#             writer.writerows(rows)
#         messagebox.showinfo("Success", f"✅ All patients exported to:\n{filepath}")
#     except Exception as e:
#         messagebox.showerror("Error", f"Export failed: {e}")

# def export_patient_history():
#     search_window = tk.Toplevel(root)
#     search_window.title("🔍 Select Patient for Export")
#     search_window.geometry("600x400")
#     search_window.configure(bg='white')
#     search_window.grab_set()
#     tk.Label(search_window, text="Search Patient for History Export",
#              font=("Arial", 12, "bold"), bg='white').pack(pady=10)
#     tk.Label(search_window, text="Enter Clinic Number or Name:", bg='white').pack(pady=5)
#     search_entry = tk.Entry(search_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(search_window, width=70, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(search_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     def do_export():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please select a patient first.")
#             return
#         filename = f"history_{selected_name.replace(' ', '_')}_{datetime.now().strftime('%d-%m-%Y_%H%M')}.csv"
#         filepath = os.path.join("clinic_tracking_system/data_exports", filename)
#         os.makedirs(os.path.dirname(filepath), exist_ok=True)
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT visit_date, purpose_drug_only, purpose_drugs_test, purpose_complaint,
#                        vl_value, vl_status, notes
#                 FROM visits
#                 WHERE patient_id = ?
#                 ORDER BY visit_date DESC
#             """, (selected_patient_id,))
#             visits = cursor.fetchall()
#             conn.close()
#             with open(filepath, "w", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 writer.writerow([f"Patient History: {selected_name}"])
#                 writer.writerow(["Visit Date", "Purpose", "VL Value", "Status", "Notes"])
#                 for row in visits:
#                     vdate, drug_only, drugs_test, complaint, vl_val, vl_stat, note = row
#                     if drug_only:
#                         purpose = "Drug Pickup Only"
#                     elif drugs_test:
#                         purpose = "Drugs + Test"
#                     elif complaint:
#                         purpose = "Complaint"
#                     else:
#                         purpose = "Follow-up"
#                     writer.writerow([
#                         vdate,
#                         purpose,
#                         vl_val if vl_val is not None else "",
#                         vl_stat if vl_stat else "",
#                         note or ""
#                     ])
#             messagebox.showinfo("Success", f"✅ Patient history exported to:\n{filepath}")
#             search_window.destroy()
#         except Exception as e:
#             messagebox.showerror("Error", f"Export failed: {e}")
#     tk.Button(search_window, text="📤 Export Selected Patient's History",
#               bg="#28a745", fg="white", font=("Arial", 10, "bold"),
#               command=do_export).pack(pady=10)
#     tk.Button(search_window, text="Close", command=search_window.destroy).pack(pady=10)

# def export_monthly_summary():
#     # Create selection window
#     select_window = tk.Toplevel(root)
#     select_window.title("📅 Select Month & Year")
#     select_window.geometry("400x300")
#     select_window.configure(bg='white')
#     select_window.grab_set()

#     tk.Label(select_window, text="EXPORT MONTHLY REPORT",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)

#     tk.Label(select_window, text="Select Month:", bg='white', font=("Arial", 10)).pack(pady=5)
#     month_var = tk.StringVar(value=datetime.now().strftime("%B"))
#     month_dropdown = ttk.Combobox(select_window, textvariable=month_var, state="readonly", font=("Arial", 10))
#     month_dropdown['values'] = (
#         'January', 'February', 'March', 'April', 'May', 'June',
#         'July', 'August', 'September', 'October', 'November', 'December'
#     )
#     month_dropdown.pack(pady=5)

#     tk.Label(select_window, text="Select Year:", bg='white', font=("Arial", 10)).pack(pady=5)
#     current_year = datetime.now().year
#     years = [str(y) for y in range(current_year - 5, current_year + 2)]
#     year_var = tk.StringVar(value=str(current_year))
#     year_dropdown = ttk.Combobox(select_window, textvariable=year_var, values=years, state="readonly", font=("Arial", 10))
#     year_dropdown.pack(pady=5)

#     def generate_report():
#         selected_month_name = month_var.get()
#         selected_year = year_var.get()

#         try:
#             # Convert month name to number (e.g., October → 10)
#             selected_month_num = datetime.strptime(selected_month_name, "%B").month
#             # Format as MM-YYYY for matching DD-MM-YYYY dates
#             current_month_str = f"{selected_month_num:02d}-{selected_year}"
#             report_month_str = f"{selected_month_name}_{selected_year}"

#             filename = f"monthly_report_{report_month_str}.csv"
#             filepath = os.path.join("clinic_tracking_system/data_exports", filename)
#             os.makedirs(os.path.dirname(filepath), exist_ok=True)

#             conn = get_connection()
#             cursor = conn.cursor()

#             # Total unique patients who visited
#             cursor.execute("""
#                 SELECT COUNT(DISTINCT patient_id) 
#                 FROM visits 
#                 WHERE visit_date LIKE ?
#             """, (f"%-{current_month_str}",))
#             total_visited = cursor.fetchone()[0]

#             # Drug-only pickups
#             cursor.execute("""
#                 SELECT COUNT(*) 
#                 FROM visits 
#                 WHERE visit_date LIKE ? AND purpose_drug_only = 1
#             """, (f"%-{current_month_str}",))
#             drug_only = cursor.fetchone()[0]

#             # Drugs + VL Test
#             cursor.execute("""
#                 SELECT COUNT(*) 
#                 FROM visits 
#                 WHERE visit_date LIKE ? AND purpose_drugs_test = 1
#             """, (f"%-{current_month_str}",))
#             drugs_test = cursor.fetchone()[0]

#             # Expected appointments
#             cursor.execute("""
#                 SELECT COUNT(*) 
#                 FROM appointments 
#                 WHERE appt_date LIKE ? AND status = 'Scheduled'
#             """, (f"%-{current_month_str}",))
#             expected = cursor.fetchone()[0]

#             # Viral Load Suppression Rate
#             cursor.execute("""
#                 SELECT 
#                     COUNT(CASE WHEN vl_status = 'Suppressed' THEN 1 END),
#                     COUNT(*) 
#                 FROM visits 
#                 WHERE vl_value IS NOT NULL
#             """)
#             suppressed, total_with_results = cursor.fetchone()
#             suppression_rate = (suppressed / total_with_results * 100) if total_with_results > 0 else 0

#             # 🔥 NEW: Count VL Tests by Age Group
#             age_groups = [
#                 ("1 - 4", 1, 4),
#                 ("5 - 9", 5, 9),
#                 ("10 - 14", 10, 14),
#                 ("15 - 19", 15, 19),
#                 ("20 - 25", 20, 25)
#             ]
#             vl_test_counts = []
#             for label, low, high in age_groups:
#                 cursor.execute("""
#                     SELECT COUNT(*)
#                     FROM visits v
#                     JOIN patients p ON v.patient_id = p.patient_id
#                     WHERE v.visit_date LIKE ?
#                     AND p.age BETWEEN ? AND ?
#                     AND (v.vl_test_ordered = 1 OR v.vl_value IS NOT NULL)
#                 """, (f"%-{current_month_str}", low, high))
#                 count = cursor.fetchone()[0]
#                 vl_test_counts.append((label, count))

#             conn.close()

#             # Write CSV
#             with open(filepath, "w", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 writer.writerow(["Monthly Clinic Report", report_month_str.replace('_', ' ')])
#                 writer.writerow([])
#                 writer.writerow(["Metric", "Value"])
#                 writer.writerow(["Total Clients Visited", total_visited])
#                 writer.writerow(["Drug-Only Pickups", drug_only])
#                 writer.writerow(["Drugs + VL Test", drugs_test])
#                 writer.writerow(["Expected Visitors", expected])
#                 writer.writerow(["Actual Visitors", total_visited])
#                 writer.writerow(["Missed Appointments", max(0, expected - total_visited)])
#                 writer.writerow([])
#                 writer.writerow(["Viral Load Results"])
#                 writer.writerow(["Patients with Results", total_with_results])
#                 writer.writerow(["Suppressed (<50)", suppressed])
#                 writer.writerow(["Not Suppressed (≥50)", total_with_results - suppressed])
#                 writer.writerow(["Suppression Rate (%)", f"{suppression_rate:.1f}%"])
                
#                 # ✅ Add VL Test Count by Age Group
#                 writer.writerow([])
#                 writer.writerow(["Viral Load Tests by Age Group", ""])
#                 writer.writerow(["Age Group", "Number Tested"])
#                 for label, count in vl_test_counts:
#                     writer.writerow([f"{label} years", count])

#             messagebox.showinfo("Success", f"✅ Monthly report exported to:\n{filepath}")
#             select_window.destroy()

#         except Exception as e:
#             messagebox.showerror("Error", f"Export failed: {e}")

#     tk.Button(select_window, text="Generate Report", bg="#28a745", fg="white",
#               font=("Arial", 10, "bold"), command=generate_report).pack(pady=20)
#     tk.Button(select_window, text="Cancel", command=select_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=5)
    
# def upload_client_excel():
#     file_path = filedialog.askopenfilename(
#         title="Select Client Excel File",
#         filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
#     )
#     if not file_path:
#         return
#     try:
#         df = pd.read_excel(file_path)
#         if 'Client_No.' not in df.columns:
#             messagebox.showerror("Error", "Missing required column: Client_No.")
#             return
#         if 'Last name' not in df.columns or 'First Name' not in df.columns:
#             messagebox.showerror("Error", "Missing name columns: Last name or First Name")
#             return
#         if 'Age' not in df.columns:
#             messagebox.showerror("Error", "Missing required column: Age")
#             return
#         conn = get_connection()
#         cursor = conn.cursor()
#         added_count = 0
#         skipped_count = 0
#         for _, row in df.iterrows():
#             clinic_num = str(row['Client_No.']).strip()
#             first_name = str(row['First Name']).strip()
#             last_name = str(row['Last name']).strip()
#             name = f"{first_name} {last_name}"
#             try:
#                 age = int(row['Age'])
#             except:
#                 continue
#             phone = str(row.get('Phone number', '')).strip()
#             gender = "Other"
#             reg_date = datetime.now().strftime("%d-%m-%Y")
#             if not clinic_num or not name:
#                 continue
#             cursor.execute("SELECT patient_id FROM patients WHERE clinic_number = ?", (clinic_num,))
#             if cursor.fetchone():
#                 skipped_count += 1
#                 continue
#             cursor.execute("""
#                 INSERT INTO patients (clinic_number, name, age, gender, phone, registration_date)
#                 VALUES (?, ?, ?, ?, ?, ?)
#             """, (clinic_num, name, age, gender, phone, reg_date))
#             added_count += 1
#         conn.commit()
#         conn.close()
#         messagebox.showinfo("Success", f"✅ Added {added_count} patients.\n⏭️ Skipped {skipped_count} (already in system)")
#         show_charts()
#     except Exception as e:
#         messagebox.showerror("Upload Failed", f"Could not read Excel file:\n{e}")

# def open_view_patient_history():
#     history_window = tk.Toplevel(root)
#     history_window.title("📋 Patient Visit History")
#     history_window.geometry("900x600")
#     history_window.configure(bg='white')
#     history_window.grab_set()
#     tk.Label(history_window, text="VIEW PATIENT HISTORY", 
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     tk.Label(history_window, text="Enter Clinic Number or Search by Name:", 
#              bg='white').pack(pady=5)
#     search_entry = tk.Entry(history_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(history_window, width=80, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(history_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     def show_history():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please search and select a patient first.")
#             return
#         detail_window = tk.Toplevel(history_window)
#         detail_window.title(f"History: {selected_name}")
#         detail_window.geometry("900x500")
#         detail_window.configure(bg='white')
#         detail_window.grab_set()
#         tk.Label(detail_window, text=f"PATIENT HISTORY: {selected_name}",
#                  font=("Arial", 12, "bold"), bg='white', fg="#003366").pack(pady=10)
#         # Fetch next appointment
#         try:
#             conn_appt = get_connection()
#             cursor_appt = conn_appt.cursor()
#             cursor_appt.execute("""
#                 SELECT appt_date, reason FROM appointments 
#                 WHERE patient_id = ? AND status = 'Scheduled'
#                 ORDER BY appt_date ASC LIMIT 1
#             """, (selected_patient_id,))
#             appt_row = cursor_appt.fetchone()
#             conn_appt.close()       
#             if appt_row:
#                 next_date, reason = appt_row
#                 tk.Label(detail_window, text=f"📅 Next Appointment: {next_date} | Reason: {reason}",
#                          font=("Arial", 10), bg='white', fg='blue').pack(pady=5)
#             else:
#                 tk.Label(detail_window, text="📅 Next Appointment: None Scheduled",
#                          font=("Arial", 10), bg='white', fg='gray').pack(pady=5)
#         except Exception as e:
#             tk.Label(detail_window, text="📅 Next Appointment: Error loading",
#                      font=("Arial", 10), bg='white', fg='red').pack(pady=5)
#         columns = ("Visit Date", "Purpose", "VL Value", "Status", "Notes")
#         tree = ttk.Treeview(detail_window, columns=columns, show="headings", height=15)
#         for col in columns:
#             tree.heading(col, text=col)
#             tree.column(col, width=120, anchor="center")
#         scrollbar = ttk.Scrollbar(detail_window, orient="vertical", command=tree.yview)
#         tree.configure(yscrollcommand=scrollbar.set)
#         scrollbar.pack(side="right", fill="y")
#         tree.pack(fill="both", expand=True, padx=20, pady=10)
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT visit_date, purpose_drug_only, purpose_drugs_test, purpose_complaint,
#                        vl_value, vl_status, notes
#                 FROM visits
#                 WHERE patient_id = ?
#                 ORDER BY visit_date DESC
#             """, (selected_patient_id,))
#             rows = cursor.fetchall()
#             conn.close()
#             for row in rows:
#                 vdate, drug_only, drugs_test, complaint, vl_val, vl_stat, note = row
#                 if drug_only:
#                     purpose = "💊 Drug Pickup"
#                 elif drugs_test:
#                     purpose = "💊+🧬 Drugs + Test"
#                 elif complaint:
#                     purpose = "⚠️ Complaint"
#                 else:
#                     purpose = "🔁 Follow-up"
#                 if vl_val is not None:
#                     color = "✅" if vl_val < 50 else "❌"
#                     vl_text = f"{color} {vl_val}"
#                 else:
#                     vl_text = "🟡 Pending"
#                 tree.insert("", "end", values=(vdate, purpose, vl_val or "", vl_text, note or ""))
#         except Exception as e:
#             messagebox.showerror("Error", f"Failed to load history: {e}")
#         tk.Button(detail_window, text="Close", command=detail_window.destroy,
#                   bg="red", fg="white", font=("Arial", 10)).pack(pady=10)
#     tk.Button(history_window, text="➡️ View Selected Patient's History",
#               bg="#28a745", fg="white", font=("Arial", 10, "bold"),
#               command=show_history).pack(pady=10)
#     tk.Button(history_window, text="Close", command=history_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# # === EDIT PATIENT FUNCTION ===
# def open_edit_patient():
#     edit_window = tk.Toplevel(root)
#     edit_window.title("✏️ Edit Patient Details")
#     edit_window.geometry("600x400")
#     edit_window.configure(bg='white')
#     edit_window.grab_set()
#     tk.Label(edit_window, text="Edit Patient Details",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     tk.Label(edit_window, text="Enter Clinic Number or Search by Name:",
#              bg='white').pack(pady=5)
#     search_entry = tk.Entry(edit_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(edit_window, width=80, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(edit_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     def open_edit_form():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please search and select a patient first.")
#             return
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT name, phone, date_of_birth, gender FROM patients WHERE patient_id = ?
#         """, (selected_patient_id,))
#         row = cursor.fetchone()
#         conn.close()
#         if not row:
#             messagebox.showerror("Error", "Patient not found.")
#             return
#         name, phone, dob, gender = row
#         form_window = tk.Toplevel(edit_window)
#         form_window.title(f"✏️ Edit: {selected_name}")
#         form_window.geometry("500x400")
#         form_window.configure(bg='white')
#         form_window.grab_set()
#         tk.Label(form_window, text=f"Edit Details for {selected_name}",
#                  font=("Arial", 12, "bold"), bg='white').pack(pady=10)
#         tk.Label(form_window, text="Full Name", bg='white').pack(pady=5)
#         name_entry = tk.Entry(form_window, width=30, font=("Arial", 10))
#         name_entry.insert(0, name)
#         name_entry.pack()
#         tk.Label(form_window, text="Phone", bg='white').pack(pady=5)
#         phone_entry = tk.Entry(form_window, width=30, font=("Arial", 10))
#         phone_entry.insert(0, phone or "")
#         phone_entry.pack()
#         tk.Label(form_window, text="Date of Birth", bg='white').pack(pady=5)
#         dob_entry = DateEntry(form_window, width=27, background='darkblue',
#                               foreground='white', borderwidth=2, font=("Arial", 10),
#                               date_pattern='dd-mm-yyyy')
#         if dob:
#             dob_entry.set_date(datetime.strptime(dob, "%d-%m-%Y"))
#         dob_entry.pack(pady=5)
#         # --- GENDER EDIT ---
#         tk.Label(form_window, text="Gender (Fix M/F to Male/Female)", bg='white').pack(pady=5)
#         gender_var = tk.StringVar(value=gender)
#         gender_dropdown = ttk.Combobox(form_window, textvariable=gender_var, state="readonly", font=("Arial", 10))
#         gender_dropdown['values'] = ("Male", "Female", "Other")
#         gender_dropdown.current(0 if gender == "Male" else 1 if gender == "Female" else 2)
#         gender_dropdown.pack()
#         def save_edits():
#             new_name = name_entry.get().strip()
#             new_phone = phone_entry.get().strip()
#             new_dob = dob_entry.get()
#             if not new_name:
#                 messagebox.showerror("Error", "Name is required.")
#                 return
#             new_age = calculate_age(new_dob)
#             if new_age is None:
#                 messagebox.showerror("Error", "Invalid Date of Birth.")
#                 return
#             new_gender = gender_var.get()
#             try:
#                 conn = get_connection()
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     UPDATE patients
#                     SET name = ?, phone = ?, date_of_birth = ?, age = ?, gender = ?
#                     WHERE patient_id = ?
#                 """, (new_name, new_phone, new_dob, new_age, new_gender, selected_patient_id))
#                 conn.commit()
#                 conn.close()
#                 messagebox.showinfo("Success", "✅ Patient details updated!")
#                 form_window.destroy()
#                 edit_window.destroy()
#                 show_charts()
#             except Exception as e:
#                 messagebox.showerror("Error", f"Update failed: {e}")
#         tk.Button(form_window, text="💾 Save Changes", bg="#28a745", fg="white",
#                   font=("Arial", 10, "bold"), command=save_edits).pack(pady=20)
#         tk.Button(form_window, text="Cancel", command=form_window.destroy).pack()
#     tk.Button(edit_window, text="➡️ Edit Selected Patient", command=open_edit_form,
#               bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
#     tk.Button(edit_window, text="Close", command=edit_window.destroy).pack(pady=10)

# # === PENDING VL LIST FUNCTION ===
# def open_pending_vl_list():
#     pending_window = tk.Toplevel(root)
#     pending_window.title("🧬 Pending Viral Load Results")
#     pending_window.geometry("800x600")
#     pending_window.configure(bg='white')
#     pending_window.grab_set()
#     tk.Label(pending_window, text="PENDING VIRAL LOAD RESULTS",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     result_listbox = tk.Listbox(pending_window, width=100, height=20, font=("Arial", 10))
#     result_listbox.pack(pady=10, padx=20)
#     selected_patient_id = None
#     selected_patient_name = ""
#     def load_pending_vl():
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT p.clinic_number, p.name, v.visit_date, v.visit_id
#                 FROM visits v
#                 JOIN patients p ON v.patient_id = p.patient_id
#                 WHERE v.vl_test_ordered = 1 AND v.vl_value IS NULL
#                 ORDER BY v.visit_date DESC
#             """)
#             rows = cursor.fetchall()
#             conn.close()
#             result_listbox.delete(0, tk.END)
#             if not rows:
#                 result_listbox.insert(tk.END, "No pending VL tests found.")
#             else:
#                 for row in rows:
#                     clinic_num, name, visit_date, visit_id = row
#                     result_listbox.insert(tk.END, f"{clinic_num} | {name} | {visit_date} (ID: {visit_id})")
#         except Exception as e:
#             messagebox.showerror("Error", f"Failed to load pending VL: {e}")
#     load_pending_vl()
#     def open_edit_form(event):
#         selection = result_listbox.curselection()
#         if not selection:
#             return
#         line_text = result_listbox.get(selection[0])
#         parts = line_text.split(" | ")
#         if len(parts) < 3:
#             return
#         clinic_num = parts[0]
#         name = parts[1]
#         visit_info = parts[2].split(" (ID: ")
#         visit_date = visit_info[0]
#         visit_id_str = visit_info[1].replace(")", "")
#         try:
#             visit_id = int(visit_id_str)
#         except:
#             messagebox.showerror("Error", "Could not parse visit ID.")
#             return
#         form_window = tk.Toplevel(pending_window)
#         form_window.title(f"🧬 Enter VL Result for {name}")
#         form_window.geometry("600x400")
#         form_window.configure(bg='white')
#         form_window.grab_set()
#         tk.Label(form_window, text=f"Enter VL Result for {name}",
#                  font=("Arial", 12, "bold"), bg='white').pack(pady=10)
#         tk.Label(form_window, text=f"Visit Date: {visit_date}", bg='white', font=("Arial", 10)).pack(pady=5)
#         tk.Label(form_window, text="Viral Load (copies/mL):", bg='white').pack(pady=5)
#         vl_entry = tk.Entry(form_window, width=20, font=("Arial", 10))
#         vl_entry.pack()
#         tk.Label(form_window, text="Notes (optional):", bg='white').pack(pady=5)
#         notes_entry = tk.Entry(form_window, width=40)
#         notes_entry.pack()
#         def save_vl():
#             try:
#                 vl_value = int(vl_entry.get().strip())
#             except:
#                 messagebox.showerror("Invalid", "Please enter a valid number.")
#                 return
#             notes = notes_entry.get().strip()
#             vl_status = "Suppressed" if vl_value < 50 else "Not Suppressed"
#             try:
#                 conn = get_connection()
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     UPDATE visits SET vl_value = ?, vl_status = ?, notes = ?
#                     WHERE visit_id = ?
#                 """, (vl_value, vl_status, notes, visit_id))
#                 conn.commit()
#                 conn.close()
#                 messagebox.showinfo("Success", f"✅ VL Result saved: {vl_value} ({vl_status})")
#                 form_window.destroy()
#                 pending_window.destroy()
#                 show_charts()
#             except Exception as e:
#                 messagebox.showerror("Error", f"Save failed: {e}")
#         tk.Button(form_window, text="💾 Save VL Result", bg="#28a745", fg="white",
#                   font=("Arial", 10, "bold"), command=save_vl).pack(pady=20)
#         tk.Button(form_window, text="Cancel", command=form_window.destroy).pack()
#     result_listbox.bind("<Double-Button-1>", open_edit_form)
#     tk.Button(pending_window, text="Close", command=pending_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# # === GRADUATION ALERTS FUNCTION ===
# def open_graduation_alerts():
#     alerts_window = tk.Toplevel(root)
#     alerts_window.title("🎓 Upcoming Graduations")
#     alerts_window.geometry("800x600")
#     alerts_window.configure(bg='white')
#     alerts_window.grab_set()
#     tk.Label(alerts_window, text="PATIENTS TURNING 25 NEXT MONTH",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     result_listbox = tk.Listbox(alerts_window, width=100, height=20, font=("Arial", 10))
#     result_listbox.pack(pady=10, padx=20)
#     today = datetime.now()
#     next_month = today.month + 1 if today.month < 12 else 1
#     next_year = today.year if today.month < 12 else today.year + 1
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT clinic_number, name, date_of_birth, age
#             FROM patients
#             WHERE date_of_birth IS NOT NULL AND status = 'Active'
#             ORDER BY name
#         """)
#         rows = cursor.fetchall()
#         conn.close()
#         result_listbox.delete(0, tk.END)
#         found = False
#         for row in rows:
#             clinic_num, name, dob, age = row
#             if not dob:
#                 continue
#             try:
#                 birth_day, birth_month, birth_year = map(int, dob.split('-'))
#                 turn_25_date = datetime(birth_year + 25, birth_month, birth_day)
#                 turn_25_month = turn_25_date.month
#                 turn_25_year = turn_25_date.year
#                 if turn_25_month == next_month and turn_25_year == next_year:
#                     result_listbox.insert(tk.END, f"{clinic_num} | {name} | DOB: {dob} | Age: {age}")
#                     found = True
#             except:
#                 continue
#         if not found:
#             result_listbox.insert(tk.END, "🟢 No patients turning 25 next month.")
#             result_listbox.itemconfig(tk.END, {'fg': 'green'})
#     except Exception as e:
#         result_listbox.insert(tk.END, f"❌ Error loading: {e}")
#         result_listbox.itemconfig(tk.END, {'fg': 'red'})
#     tk.Button(alerts_window, text="Close", command=alerts_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# # === TODAY'S VISITS LIST FUNCTION ===
# def open_todays_visits_list():
#     today_window = tk.Toplevel(root)
#     today_window.title("📅 Today's Visits")
#     today_window.geometry("800x600")
#     today_window.configure(bg='white')
#     today_window.grab_set()
#     tk.Label(today_window, text="PATIENTS WHO VISITED TODAY",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     result_listbox = tk.Listbox(today_window, width=100, height=20, font=("Arial", 10))
#     result_listbox.pack(pady=10, padx=20)
#     selected_patient_id = None
#     selected_patient_name = ""
#     def load_todays_visits():
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT DISTINCT p.clinic_number, p.name, v.visit_date
#                 FROM visits v
#                 JOIN patients p ON v.patient_id = p.patient_id
#                 WHERE v.visit_date = ?
#                 ORDER BY v.visit_date DESC
#             """, (today_str,))
#             rows = cursor.fetchall()
#             conn.close()
#             result_listbox.delete(0, tk.END)
#             if not rows:
#                 result_listbox.insert(tk.END, "No visits recorded today.")
#                 result_listbox.itemconfig(tk.END, {'fg': 'gray'})
#             else:
#                 for row in rows:
#                     clinic_num, name, visit_date = row
#                     result_listbox.insert(tk.END, f"{clinic_num} | {name} | {visit_date}")
#         except Exception as e:
#             result_listbox.insert(tk.END, f"❌ Error loading today's visits: {e}")
#             result_listbox.itemconfig(tk.END, {'fg': 'red'})
#     load_todays_visits()
#     def open_patient_history(event):
#         selection = result_listbox.curselection()
#         if not selection:
#             return
#         line_text = result_listbox.get(selection[0])
#         parts = line_text.split(" | ")
#         if len(parts) < 2:
#             return
#         clinic_num = parts[0]
#         name = parts[1]
#         history_window = tk.Toplevel(today_window)
#         history_window.title(f"📋 History: {name}")
#         history_window.geometry("900x500")
#         history_window.configure(bg='white')
#         history_window.grab_set()
#         tk.Label(history_window, text=f"PATIENT HISTORY: {name}",
#                  font=("Arial", 12, "bold"), bg='white', fg="#003366").pack(pady=10)
#         # Fetch next appointment
#         try:
#             conn_appt = get_connection()
#             cursor_appt = conn_appt.cursor()
#             cursor_appt.execute("""
#                 SELECT appt_date, reason FROM appointments 
#                 WHERE patient_id = (
#                     SELECT patient_id FROM patients WHERE clinic_number = ?
#                 ) AND status = 'Scheduled'
#                 ORDER BY appt_date ASC LIMIT 1
#             """, (clinic_num,))
#             appt_row = cursor_appt.fetchone()
#             conn_appt.close()
#             if appt_row:
#                 next_date, reason = appt_row
#                 tk.Label(history_window, text=f"📅 Next Appointment: {next_date} | Reason: {reason}",
#                          font=("Arial", 10), bg='white', fg='blue').pack(pady=5)
#             else:
#                 tk.Label(history_window, text="📅 Next Appointment: None Scheduled",
#                          font=("Arial", 10), bg='white', fg='gray').pack(pady=5)
#         except Exception as e:
#             tk.Label(history_window, text="📅 Next Appointment: Error loading",
#                      font=("Arial", 10), bg='white', fg='red').pack(pady=5)
#         columns = ("Visit Date", "Purpose", "VL Value", "Status", "Notes")
#         tree = ttk.Treeview(history_window, columns=columns, show="headings", height=15)
#         for col in columns:
#             tree.heading(col, text=col)
#             tree.column(col, width=120, anchor="center")
#         scrollbar = ttk.Scrollbar(history_window, orient="vertical", command=tree.yview)
#         tree.configure(yscrollcommand=scrollbar.set)
#         scrollbar.pack(side="right", fill="y")
#         tree.pack(fill="both", expand=True, padx=20, pady=10)
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT visit_date, purpose_drug_only, purpose_drugs_test, purpose_complaint,
#                        vl_value, vl_status, notes
#                 FROM visits
#                 WHERE patient_id = (
#                     SELECT patient_id FROM patients WHERE clinic_number = ?
#                 )
#                 ORDER BY visit_date DESC
#             """, (clinic_num,))
#             visits = cursor.fetchall()
#             conn.close()
#             for row in visits:
#                 vdate, drug_only, drugs_test, complaint, vl_val, vl_stat, note = row
#                 if drug_only:
#                     purpose = "💊 Drug Pickup"
#                 elif drugs_test:
#                     purpose = "💊+🧬 Drugs + Test"
#                 elif complaint:
#                     purpose = "⚠️ Complaint"
#                 else:
#                     purpose = "🔁 Follow-up"
#                 if vl_val is not None:
#                     color = "✅" if vl_val < 50 else "❌"
#                     vl_text = f"{color} {vl_val}"
#                 else:
#                     vl_text = "🟡 Pending"
#                 tree.insert("", "end", values=(vdate, purpose, vl_val or "", vl_text, note or ""))
#         except Exception as e:
#             messagebox.showerror("Error", f"Failed to load history: {e}")
#         tk.Button(history_window, text="Close", command=history_window.destroy,
#                   bg="red", fg="white", font=("Arial", 10)).pack(pady=10)
#     result_listbox.bind("<Double-Button-1>", open_patient_history)
#     tk.Button(today_window, text="Close", command=today_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# # === FIX ALL GENDERS BUTTON ===
# def open_fix_genders():
#     fix_all_genders()
# def export_monthly_visitors():
#     # Create selection window
#     select_window = tk.Toplevel(root)
#     select_window.title("📅 Select Month & Year")
#     select_window.geometry("400x300")
#     select_window.configure(bg='white')
#     select_window.grab_set()

#     tk.Label(select_window, text="EXPORT MONTHLY VISITORS",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)

#     tk.Label(select_window, text="Select Month:", bg='white', font=("Arial", 10)).pack(pady=5)
#     month_var = tk.StringVar(value=datetime.now().strftime("%B"))
#     month_dropdown = ttk.Combobox(select_window, textvariable=month_var, state="readonly", font=("Arial", 10))
#     month_dropdown['values'] = (
#         'January', 'February', 'March', 'April', 'May', 'June',
#         'July', 'August', 'September', 'October', 'November', 'December'
#     )
#     month_dropdown.pack(pady=5)

#     tk.Label(select_window, text="Select Year:", bg='white', font=("Arial", 10)).pack(pady=5)
#     current_year = datetime.now().year
#     years = [str(y) for y in range(current_year - 5, current_year + 2)]
#     year_var = tk.StringVar(value=str(current_year))
#     year_dropdown = ttk.Combobox(select_window, textvariable=year_var, values=years, state="readonly", font=("Arial", 10))
#     year_dropdown.pack(pady=5)

#     def generate_visitor_list():
#         selected_month_name = month_var.get()
#         selected_year = year_var.get()

#         try:
#             # Convert month name to number (e.g., October → 10)
#             selected_month_num = datetime.strptime(selected_month_name, "%B").month
#             # Format as MM-YYYY for matching DD-MM-YYYY dates
#             month_filter = f"{selected_month_num:02d}-{selected_year}"

#             conn = get_connection()
#             cursor = conn.cursor()

#             # Get all visits in the selected month with patient & visit details
#             cursor.execute("""
#                 SELECT 
#                     p.clinic_number,
#                     p.name,
#                     p.age,
#                     p.gender,
#                     v.visit_date,
#                     CASE 
#                         WHEN v.purpose_drug_only = 1 THEN 'Drug Pickup Only'
#                         WHEN v.purpose_drugs_test = 1 THEN 'Drugs + VL Test'
#                         WHEN v.purpose_complaint = 1 THEN 'Complaint'
#                         ELSE 'Other'
#                     END AS purpose,
#                     CASE 
#                         WHEN v.vl_test_ordered = 1 THEN 'Yes'
#                         ELSE 'No'
#                     END AS vl_test_ordered,
#                     v.vl_value,
#                     v.vl_status
#                 FROM visits v
#                 JOIN patients p ON v.patient_id = p.patient_id
#                 WHERE v.visit_date LIKE ?
#                 ORDER BY v.visit_date DESC
#             """, (f"%-{month_filter}",))

#             rows = cursor.fetchall()
#             conn.close()

#             if not rows:
#                 messagebox.showwarning("No Data", f"No visits found for {selected_month_name} {selected_year}")
#                 return

#             # Generate filename
#             filename = f"monthly_visitors_{selected_month_name}_{selected_year}.csv"
#             filepath = os.path.join("clinic_tracking_system/data_exports", filename)
#             os.makedirs(os.path.dirname(filepath), exist_ok=True)

#             # Write to CSV with clean headers
#             with open(filepath, "w", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 # Header row (clear column names)
#                 writer.writerow([
#                     "Clinic Number",
#                     "Name",
#                     "Age",
#                     "Gender",
#                     "Visit Date",
#                     "Purpose",
#                     "VL Test Ordered",
#                     "VL Value",
#                     "VL Status"
#                 ])
#                 # Data rows
#                 for row in rows:
#                     writer.writerow(row)

#             messagebox.showinfo("Success", f"✅ Visitor list exported to:\n{filepath}")
#             select_window.destroy()

#         except Exception as e:
#             messagebox.showerror("Error", f"Failed to generate report: {e}")

#     tk.Button(select_window, text="Generate List", bg="#28a745", fg="white",
#               font=("Arial", 10, "bold"), command=generate_visitor_list).pack(pady=20)
#     tk.Button(select_window, text="Cancel", command=select_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=5)

# # Add to menus
# patient_menu.add_command(label="Register New Patient", command=open_register_patient)
# patient_menu.add_command(label="View All Clients", command=open_view_all_clients)
# patient_menu.add_command(label="Search & Record Visit", command=open_search_and_visit)
# patient_menu.add_command(label="📤 Upload Client Excel", command=upload_client_excel)
# patient_menu.add_command(label="📋 View Patient History", command=open_view_patient_history)
# patient_menu.add_command(label="✏️ Edit Patient", command=open_edit_patient)
# patient_menu.add_command(label="🔧 Fix All Genders", command=open_fix_genders)

# vl_menu.add_command(label="Enter VL Result", command=open_enter_vl_result)

# appt_menu.add_command(label="Schedule Appointment", command=open_schedule_appointment)
# appt_menu.add_command(label="View Reminders", command=check_appointment_reminders)

# export_menu.add_command(label="Export All Patients", command=export_all_patients)
# export_menu.add_command(label="Export Patient History", command=export_patient_history)
# export_menu.add_command(label="Export Monthly Report", command=export_monthly_summary)
# export_menu.add_command(label="📥 Export Monthly Visitors", command=export_monthly_visitors)  # ✅ Added without removing anything

# # === FINAL STATS SETUP (after all functions are defined) ===
# conn = get_connection()
# cursor = conn.cursor()
# cursor.execute("SELECT COUNT(*) FROM patients")
# total_patients = cursor.fetchone()[0]

# cursor.execute("SELECT COUNT(*) FROM visits WHERE visit_date = ?", (today_str,))
# today_visits = cursor.fetchone()[0] if cursor.arraysize > 0 else 0

# cursor.execute("SELECT COUNT(*) FROM visits WHERE vl_test_ordered = 1 AND vl_value IS NULL")
# pending_vl = cursor.fetchone()[0]

# cursor.execute("SELECT COUNT(*) FROM appointments WHERE appt_date < ? AND status = 'Scheduled'", (today_str,))
# missed_appts = cursor.fetchone()[0]

# graduated = get_graduated_count()

# conn.close()

# # Make labels clickable
# def make_clickable(label, command, x, y):
#     label_widget = tk.Label(stats_frame, text=label, font=("Arial", 10, "bold"), bg='white', cursor="hand2", fg='blue')
#     label_widget.place(x=x, y=y)
#     label_widget.bind("<Button-1>", lambda e: command())
#     return label_widget

# make_clickable(f"🟢 Total Patients\n{total_patients}", open_view_all_clients, 20, 20)
# todays_label = make_clickable(f"🔵 Today's Visits\n{today_visits}", open_todays_visits_list, 220, 20)
# pending_label = make_clickable(f"🟡 Pending VL\n{pending_vl}", open_pending_vl_list, 420, 20)
# make_clickable(f"🔴 Missed Appts\n{missed_appts}", check_appointment_reminders, 620, 20)
# grad_label = make_clickable(f"🎓 Graduated (≥25)\n{graduated}", open_graduation_alerts, 820, 20)

# # Run app
# if __name__ == "__main__":
#     update_all_ages()  # ← Run at startup
#     fix_all_genders()   # ← Fix all M/F to Male/Female
#     root.mainloop()


#gui.py - OTZ Clinic Management System (Final Corrected - Safe Version)
# import sqlite3
# import os
# import tkinter as tk
# from tkinter import ttk, messagebox, filedialog
# import matplotlib.pyplot as plt
# from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
# from matplotlib.patches import Rectangle
# from datetime import datetime
# import csv
# try:
#     from tkcalendar import DateEntry
# except ImportError:
#     pass
# try:
#     import pandas as pd
# except ImportError:
#     pass

# # --- Paths ---
# DB_PATH = "clinic_tracking_system/database/clinic_data.db"
# os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# # --- Helper: Connect to DB ---
# def get_connection():
#     return sqlite3.connect(DB_PATH)

# # --- Initialize Database ---
# def init_db():
#     conn = get_connection()
#     cursor = conn.cursor()

#     try:
#         cursor.execute("ALTER TABLE patients ADD COLUMN date_of_birth TEXT")
#         print("✅ Added 'date_of_birth' column.")
#     except sqlite3.OperationalError:
#         print("🟢 Column 'date_of_birth' already exists.")

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS patients (
#             patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
#             clinic_number TEXT UNIQUE NOT NULL,
#             name TEXT NOT NULL,
#             age INTEGER,
#             gender TEXT,
#             phone TEXT,
#             registration_date TEXT NOT NULL,
#             date_of_birth TEXT,
#             status TEXT DEFAULT 'Active'
#         )
#     """)
#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS visits (
#             visit_id INTEGER PRIMARY KEY AUTOINCREMENT,
#             patient_id INTEGER NOT NULL,
#             visit_date TEXT NOT NULL,
#             purpose_drug_only BOOLEAN,
#             purpose_drugs_test BOOLEAN,
#             purpose_complaint BOOLEAN,
#             vl_test_ordered BOOLEAN,
#             vl_value INTEGER,
#             vl_status TEXT,
#             notes TEXT,
#             FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
#         )
#     """)
#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS appointments (
#             appt_id INTEGER PRIMARY KEY AUTOINCREMENT,
#             patient_id INTEGER NOT NULL,
#             appt_date TEXT NOT NULL,
#             reason TEXT,
#             status TEXT DEFAULT 'Scheduled',
#             FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
#         )
#     """)
#     conn.commit()
#     conn.close()

# init_db()

# # --- Function: Calculate Age from DOB ---
# def calculate_age(dob_str):
#     """Calculate age from DD-MM-YYYY string"""
#     try:
#         day, month, year = map(int, dob_str.split('-'))
#         birth = datetime(year, month, day)
#         today = datetime.now()
#         return today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
#     except:
#         return None

# # --- Update All Ages on Startup ---
# def update_all_ages():
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("SELECT patient_id, date_of_birth FROM patients WHERE date_of_birth IS NOT NULL")
#     rows = cursor.fetchall()
#     updated = 0
#     for pid, dob in rows:
#         new_age = calculate_age(dob)
#         if new_age is not None:
#             cursor.execute("UPDATE patients SET age = ? WHERE patient_id = ?", (new_age, pid))
#             updated += 1
#     conn.commit()
#     conn.close()
#     print(f"✅ Updated ages for {updated} patients")

# # --- Fix All Genders: Convert "F" → "Female", "M" → "Male" ---
# def fix_all_genders():
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("UPDATE patients SET gender = 'Male' WHERE gender = 'M'")
#     cursor.execute("UPDATE patients SET gender = 'Female' WHERE gender = 'F'")
#     conn.commit()
#     conn.close()
#     messagebox.showinfo("Success", "✅ All 'M' and 'F' converted to 'Male' and 'Female'")
#     show_charts()

# # --- Get Graduated Count ---
# def get_graduated_count():
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("SELECT COUNT(*) FROM patients WHERE age >= 25 AND clinic_number LIKE 'MHP-%'")
#     result = cursor.fetchone()
#     conn.close()
#     return result[0] if result else 0

# # === MAIN WINDOW ===
# root = tk.Tk()
# root.title("🏥 OTZ Clinic Management System")
# root.geometry("1300x750")
# root.configure(bg='#f0f4f8')

# # Header
# header = tk.Label(root, text="OTZ CLINIC MANAGEMENT SYSTEM", 
#                   font=("Arial", 18, "bold"), bg="#003366", fg="white")
# header.pack(fill=tk.X, ipady=10)

# subheader = tk.Label(root, text="Patient Tracking • Viral Load • Graduation Alerts",
#                      font=("Arial", 10), bg="#003366", fg="lightgray")
# subheader.pack(fill=tk.X)

# # Today's Date
# today_str = datetime.now().strftime("%d-%m-%Y")
# date_label = tk.Label(root, text=f"📅 Today: {today_str}", 
#                       font=("Arial", 10), bg='#f0f4f8', fg='gray')
# date_label.pack(pady=5)

# # === STATS FRAME ===
# stats_frame = tk.Frame(root, bg='#ffffff', relief="solid", bd=1)
# stats_frame.place(x=20, y=80, width=1260, height=100)

# # We'll move stats setup to the end so all functions are defined first

# # === CHARTS FRAME ===
# charts_frame = tk.Frame(root, bg='#ffffff', relief="solid", bd=1)
# charts_frame.place(x=20, y=190, width=1260, height=450)


# def show_charts():
#     # Clear everything inside charts_frame
#     for widget in charts_frame.winfo_children():
#         widget.destroy()

#     fig = plt.Figure(figsize=(12, 8), dpi=80)
#     grid = fig.add_gridspec(3, 2, hspace=0.5)
#     conn = get_connection()
#     cursor = conn.cursor()

#     # 1. Gender Distribution (Pie)
#     ax1 = fig.add_subplot(grid[0, 0])
#     cursor.execute("SELECT gender, COUNT(*) FROM patients GROUP BY gender")
#     data = cursor.fetchall()
#     if data:
#         labels = [row[0] for row in data]
#         sizes = [row[1] for row in data]
#         ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=['#ff9999','#66b3ff','#99ff99'])
#         ax1.set_title("Gender Distribution")

#     # 2. Suppression by Gender
#     ax2 = fig.add_subplot(grid[0, 1])
#     cursor.execute("""
#         SELECT p.gender, 
#                SUM(CASE WHEN v.vl_status = 'Suppressed' THEN 1 ELSE 0 END),
#                COUNT(v.vl_value)
#         FROM patients p JOIN visits v ON p.patient_id = v.patient_id
#         WHERE v.vl_value IS NOT NULL
#         GROUP BY p.gender
#     """)
#     suppression_data = cursor.fetchall()
#     if suppression_data:
#         genders = []
#         rates = []
#         for gender, suppressed, total in suppression_data:
#             rate = (suppressed / total * 100) if total > 0 else 0
#             genders.append(gender)
#             rates.append(rate)
#         bars = ax2.bar(genders, rates, color=['#ff9999','#66b3ff','#99ff99'], alpha=0.8)
#         ax2.set_title("VL Suppression Rate by Gender")
#         ax2.set_ylabel("Rate (%)")
#         ax2.set_ylim(0, 100)
#         for bar, rate in zip(bars, rates):
#             ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
#                      f'{rate:.1f}%', ha='center', va='bottom')

#     # 3. Suppression by Age Group
#     ax3 = fig.add_subplot(grid[1:, :])
#     age_bins = [(5,9), (10,14), (15,19), (20,25)]
#     age_labels = ["5-9", "10-14", "15-19", "20-25"]
#     suppression_rates = []
#     for low, high in age_bins:
#         cursor.execute("""
#             SELECT 
#                 SUM(CASE WHEN v.vl_status = 'Suppressed' THEN 1 ELSE 0 END),
#                 COUNT(v.vl_value)
#             FROM patients p JOIN visits v ON p.patient_id = v.patient_id
#             WHERE v.vl_value IS NOT NULL AND p.age BETWEEN ? AND ?
#         """, (low, high))
#         suppressed, total = cursor.fetchone()
#         rate = (suppressed / total * 100) if total > 0 else 0
#         suppression_rates.append(rate)
#     bars3 = ax3.bar(age_labels, suppression_rates, color='skyblue', edgecolor='black')
#     ax3.set_title("Viral Load Suppression by Age Group")
#     ax3.set_ylabel("Suppression Rate (%)")
#     ax3.set_ylim(0, 100)
#     for bar, rate in zip(bars3, suppression_rates):
#         ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
#                  f'{rate:.1f}%', ha='center', va='bottom')

#     conn.close()

#     # Attach plot to Tkinter
#     canvas = FigureCanvasTkAgg(fig, master=charts_frame)
#     canvas.draw()
#     canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# # === RECENT VISITS PANEL ===
# recent_frame = tk.Frame(root, bg='#ffffff', relief="solid", bd=1)
# recent_frame.place(x=20, y=650, width=1260, height=80)

# def show_recent_visits():
#     # Clear recent frame
#     for widget in recent_frame.winfo_children():
#         widget.destroy()
    
#     tk.Label(recent_frame, text="🔍 RECENT VISITS (Last 5)", font=("Arial", 10, "bold"), bg='#ffffff').pack(pady=5)
    
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("""
#         SELECT p.name, p.age, p.phone, v.vl_value, v.vl_status, a.appt_date
#         FROM visits v
#         JOIN patients p ON v.patient_id = p.patient_id
#         LEFT JOIN appointments a ON p.patient_id = a.patient_id AND a.status = 'Scheduled'
#         ORDER BY v.visit_date DESC
#         LIMIT 5
#     """)
#     rows = cursor.fetchall()
#     conn.close()
    
#     if not rows:
#         tk.Label(recent_frame, text="No recent visits", font=("Arial", 9), bg='#ffffff', fg='gray').pack()
#         return
    
#     for row in rows:
#         name, age, phone, vl_val, vl_stat, next_appt = row
#         vl_text = f"{vl_val} ({vl_stat})" if vl_val is not None else "Pending"
#         next_text = next_appt if next_appt else "None"
        
#         line = f"{name} | Age: {age} | Phone: {phone} | VL: {vl_text} | Next Appt: {next_text}"
#         tk.Label(recent_frame, text=line, font=("Arial", 9), bg='#ffffff', fg='black').pack(anchor='w', padx=10)

# # === MENU BAR ===
# menubar = tk.Menu(root)
# root.config(menu=menubar)

# dashboard_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="🏠 Dashboard", menu=dashboard_menu)
# dashboard_menu.add_command(label="Refresh Charts", command=show_charts)
# dashboard_menu.add_separator()
# dashboard_menu.add_command(label="Exit", command=root.destroy)

# patient_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="👥 Patients", menu=patient_menu)

# vl_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="🧬 Viral Load", menu=vl_menu)

# appt_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="📅 Appointments", menu=appt_menu)

# export_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="📤 Export Data", menu=export_menu)

# help_menu = tk.Menu(menubar, tearoff=0)
# menubar.add_cascade(label="ℹ️ Help", menu=help_menu)
# help_menu.add_command(label="About", 
#     command=lambda: messagebox.showinfo("About", "OTZ Clinic Management System\nBuilt for safe, offline patient tracking"))

# status_bar = tk.Label(root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W, bg='white', fg='gray')
# status_bar.pack(side=tk.BOTTOM, fill=tk.X)

# # === ALL FUNCTIONS BELOW ===

# def open_register_patient():
#     reg_window = tk.Toplevel(root)
#     reg_window.title("➕ Register New Patient")
#     reg_window.geometry("550x450")
#     reg_window.configure(bg='#f8f9fa')
#     reg_window.grab_set()
#     tk.Label(reg_window, text="Register New Patient", font=("Arial", 14, "bold"),
#              bg='#f8f9fa', fg="#003366").pack(pady=10)
#     tk.Label(reg_window, text="Clinic Number (e.g., MH-24-0009 or MHP-24-0008)",
#              bg='#f8f9fa').pack(pady=5)
#     hno_entry = tk.Entry(reg_window, width=30, font=("Arial", 10))
#     hno_entry.pack()
#     tk.Label(reg_window, text="Full Name", bg='#f8f9fa').pack(pady=5)
#     name_entry = tk.Entry(reg_window, width=30, font=("Arial", 10))
#     name_entry.pack()
#     tk.Label(reg_window, text="Date of Birth", bg='#f8f9fa').pack(pady=5)
#     dob_entry = DateEntry(reg_window, width=27, background='darkblue',
#                           foreground='white', borderwidth=2, font=("Arial", 10),
#                           date_pattern='dd-mm-yyyy')
#     dob_entry.pack(pady=5)
#     tk.Label(reg_window, text="Gender", bg='#f8f9fa').pack(pady=5)
#     gender_var = tk.StringVar(value="Male")
#     tk.Radiobutton(reg_window, text="Male", variable=gender_var, value="Male",
#                    bg='#f8f9fa').pack()
#     tk.Radiobutton(reg_window, text="Female", variable=gender_var, value="Female",
#                    bg='#f8f9fa').pack()
#     tk.Radiobutton(reg_window, text="Other", variable=gender_var, value="Other",
#                    bg='#f8f9fa').pack()
#     tk.Label(reg_window, text="Phone", bg='#f8f9fa').pack(pady=5)
#     phone_entry = tk.Entry(reg_window, width=30, font=("Arial", 10))
#     phone_entry.pack()
#     def save_patient():
#         hno = hno_entry.get().strip()
#         name = name_entry.get().strip()
#         dob = dob_entry.get()  # e.g., "15-03-2008"
#         gender = gender_var.get()
#         phone = phone_entry.get().strip()
#         reg_date = datetime.now().strftime("%d-%m-%Y")
#         if not hno or not name:
#             messagebox.showerror("Error", "Clinic Number and Name are required.")
#             return
#         age = calculate_age(dob)
#         if age is None:
#             messagebox.showerror("Error", "Invalid Date of Birth.")
#             return
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 INSERT INTO patients (clinic_number, name, age, gender, phone, registration_date, date_of_birth)
#                 VALUES (?, ?, ?, ?, ?, ?, ?)
#             """, (hno, name, age, gender, phone, reg_date, dob))
#             conn.commit()
#             conn.close()
#             messagebox.showinfo("Success", f"✅ Patient '{name}' registered! Age: {age}")
#             reg_window.destroy()
#             show_charts()
#         except sqlite3.IntegrityError:
#             messagebox.showerror("Error", f"Clinic number '{hno}' already exists.")
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(reg_window, text="💾 Save Patient", font=("Arial", 10, "bold"),
#               bg="#28a745", fg="white", command=save_patient).pack(pady=20)
#     tk.Button(reg_window, text="Cancel", font=("Arial", 10),
#               command=reg_window.destroy).pack()

# def open_search_and_visit():
#     search_window = tk.Toplevel(root)
#     search_window.title("🔍 Search Patient & Record Visit")
#     search_window.geometry("700x600")
#     search_window.configure(bg='#f8f9fa')
#     search_window.grab_set()
#     tk.Label(search_window, text="Search Patient", font=("Arial", 14, "bold"),
#              bg='#f8f9fa', fg="#003366").pack(pady=10)
#     tk.Label(search_window, text="Enter Name or Clinic Number:", bg='#f8f9fa').pack(pady=5)
#     search_entry = tk.Entry(search_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(search_window, width=80, height=10, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     search_results = []
#     def perform_search():
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         nonlocal search_results
#         search_results.clear()
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, clinic_number, name, age, gender, phone, registration_date
#                     FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, clinic_number, name, age, gender, phone, registration_date
#                     FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             updated_results = []
#             for row in results:
#                 patient_id = row[0]
#                 cursor.execute("""
#                     SELECT appt_date FROM appointments 
#                     WHERE patient_id = ? AND status = 'Scheduled' 
#                     ORDER BY appt_date ASC LIMIT 1
#                 """, (patient_id,))
#                 appt_row = cursor.fetchone()
#                 next_appt = appt_row[0] if appt_row else "None"
#                 updated_results.append(row + (next_appt,))
#             conn.close()
#             if not updated_results:
#                 result_listbox.insert(tk.END, "No patients found.")
#             else:
#                 for row in updated_results:
#                     next_appt = row[7]
#                     display_text = f"{row[1]} | {row[2]} | {row[3]} | {row[4]}"
#                     if next_appt != "None":
#                         display_text += f" | 📅 Next: {next_appt}"
#                     result_listbox.insert(tk.END, display_text)
#                 search_results.extend(updated_results)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(search_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     def start_visit():
#         selection = result_listbox.curselection()
#         if not selection:
#             messagebox.showwarning("Selection", "Please select a patient from the list.")
#             return
#         selected_row = search_results[selection[0]]
#         patient_id = selected_row[0]
#         name = selected_row[2]
#         visit_window = tk.Toplevel(search_window)
#         visit_window.title(f"Record Visit: {name}")
#         visit_window.geometry("500x400")
#         visit_window.configure(bg='white')
#         visit_window.grab_set()
#         tk.Label(visit_window, text=f"Record Visit for {name}",
#                  font=("Arial", 12, "bold"), bg='white').pack(pady=10)
#         tk.Label(visit_window, text="Visit Date:", bg='white', font=("Arial", 10)).pack(pady=5)
#         date_entry = DateEntry(visit_window, date_pattern='dd-mm-yyyy', font=("Arial", 10))
#         date_entry.set_date(datetime.now())
#         date_entry.pack(pady=5)
#         tk.Label(visit_window, text="Purpose of Visit", bg='white', font=("Arial", 10, "bold")).pack(pady=5)
#         purpose_var = tk.StringVar(value="drug_only")
#         tk.Radiobutton(visit_window, text="💊 Drug Pickup Only", variable=purpose_var, value="drug_only",
#                        bg='white').pack(anchor='w', padx=20)
#         tk.Radiobutton(visit_window, text="💊+🧬 Drugs + Viral Load Test", variable=purpose_var, value="drugs_test",
#                        bg='white').pack(anchor='w', padx=20)
#         tk.Radiobutton(visit_window, text="⚠️ Complaint / Clinical Issue", variable=purpose_var, value="complaint",
#                        bg='white').pack(anchor='w', padx=20)
#         tk.Label(visit_window, text="Notes (optional)", bg='white').pack(pady=5)
#         notes_entry = tk.Entry(visit_window, width=40)
#         notes_entry.pack()
#         def save_visit():
#             purpose = purpose_var.get()
#             drug_only = 1 if purpose == "drug_only" else 0
#             drugs_test = 1 if purpose == "drugs_test" else 0
#             complaint = 1 if purpose == "complaint" else 0
#             vl_test_ordered = 1 if purpose == "drugs_test" else 0
#             visit_date = date_entry.get()
#             notes = notes_entry.get().strip()
#             try:
#                 conn = get_connection()
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     INSERT INTO visits 
#                     (patient_id, visit_date, purpose_drug_only, purpose_drugs_test, 
#                      purpose_complaint, vl_test_ordered, notes)
#                     VALUES (?, ?, ?, ?, ?, ?, ?)
#                 """, (patient_id, visit_date, drug_only, drugs_test, complaint, vl_test_ordered, notes))
#                 conn.commit()
#                 conn.close()
#                 messagebox.showinfo("Success", f"✅ Visit recorded for {name}!")
#                 visit_window.destroy()
#                 search_window.destroy()
#                 show_charts()
#             except Exception as e:
#                 messagebox.showerror("Error", f"Failed to save visit: {e}")
#         tk.Button(visit_window, text="💾 Save Visit", bg="#28a745", fg="white",
#                   font=("Arial", 10, "bold"), command=save_visit).pack(pady=20)
#         tk.Button(visit_window, text="Cancel", command=visit_window.destroy).pack()
#     tk.Button(search_window, text="➡️ Record Visit for Selected", command=start_visit,
#               bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
#     tk.Button(search_window, text="Close", command=search_window.destroy).pack(pady=10)

# def open_view_all_clients():
#     clients_window = tk.Toplevel(root)
#     clients_window.title("📋 All Registered Patients")
#     clients_window.geometry("1000x600")
#     clients_window.configure(bg='white')
#     clients_window.grab_set()
#     tk.Label(clients_window, text="ALL REGISTERED PATIENTS", 
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     columns = ("Clinic No.", "Name", "Age", "Gender", "Phone", "Reg Date", "Next Appt")
#     tree = ttk.Treeview(clients_window, columns=columns, show="headings", height=25)
#     for col in columns:
#         tree.heading(col, text=col)
#         tree.column(col, width=100, anchor="center")
#     scrollbar = ttk.Scrollbar(clients_window, orient="vertical", command=tree.yview)
#     tree.configure(yscrollcommand=scrollbar.set)
#     scrollbar.pack(side="right", fill="y")
#     tree.pack(fill="both", expand=True, padx=20, pady=10)
#     visited_today = set()
#     today_str = datetime.now().strftime("%d-%m-%Y")
#     conn_temp = get_connection()
#     cursor_temp = conn_temp.cursor()
#     cursor_temp.execute("""
#         SELECT p.clinic_number FROM patients p
#         JOIN visits v ON p.patient_id = v.patient_id
#         WHERE v.visit_date = ?
#     """, (today_str,))
#     for row in cursor_temp.fetchall():
#         visited_today.add(row[0])
#     conn_temp.close()
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT p.clinic_number, p.name, p.age, p.gender, p.phone, p.registration_date,
#                    MIN(a.appt_date) as next_appt
#             FROM patients p
#             LEFT JOIN appointments a ON p.patient_id = a.patient_id AND a.status = 'Scheduled'
#             GROUP BY p.patient_id
#             ORDER BY p.registration_date DESC
#         """)
#         rows = cursor.fetchall()
#         conn.close()
#         for row in rows:
#             next_appt = row[6] if len(row) > 6 and row[6] else "None"
#             values = (row[0], row[1], row[2], row[3], row[4], row[5], next_appt)
#             item = tree.insert("", "end", values=values)
#             if row[0] in visited_today:
#                 tree.item(item, tags=('visited',))
#                 tree.tag_configure('visited', foreground='green')
#         def on_tree_click(event):
#             item = tree.identify('item', event.x, event.y)
#             column = tree.identify_column(event.x)
#             if column == "#7":  # Action column
#                 values = tree.item(item, "values")
#                 clinic_num = values[0]
#                 name = values[1]
#                 if clinic_num in visited_today:
#                     messagebox.showinfo("Already Visited", f"✅ {name} has already visited today.")
#                     return
#                 conn = get_connection()
#                 cursor = conn.cursor()
#                 cursor.execute("SELECT patient_id FROM patients WHERE clinic_number = ?", (clinic_num,))
#                 result = cursor.fetchone()
#                 if result:
#                     patient_id = result[0]
#                     today = datetime.now().strftime("%d-%m-%Y")
#                     cursor.execute("""
#                         INSERT INTO visits (patient_id, visit_date, purpose_drug_only, notes)
#                         VALUES (?, ?, 1, 'Quick visit mark')
#                     """, (patient_id, today))
#                     conn.commit()
#                     conn.close()
#                     visited_today.add(clinic_num)
#                     new_values = (*values[:-1], "✅ Done")
#                     tree.item(item, values=new_values)
#                     tree.item(item, tags=('visited',))
#                     tree.tag_configure('visited', foreground='green')
#                     messagebox.showinfo("Visit", f"✅ {name} marked as visited today.")
#                     show_charts()
#         tree.bind("<ButtonRelease-1>", on_tree_click)
#     except Exception as e:
#         messagebox.showerror("Error", f"Failed to load patients: {e}")
#     tk.Button(clients_window, text="Close", command=clients_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# def open_enter_vl_result():
#     try:
#         from tkcalendar import DateEntry
#     except ImportError:
#         messagebox.showerror("Error", "Please install tkcalendar: pip install tkcalendar")
#         return
#     vl_window = tk.Toplevel(root)
#     vl_window.title("🧬 Enter Viral Load Result")
#     vl_window.geometry("800x600")
#     vl_window.configure(bg='white')
#     vl_window.grab_set()
#     tk.Label(vl_window, text="Enter Viral Load Result (Lab Report)",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     tk.Label(vl_window, text="Search by Name or Enter Clinic Number:",
#              bg='white').pack(pady=5)
#     search_entry = tk.Entry(vl_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(vl_window, width=100, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_patient_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_patient_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_patient_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_patient_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_patient_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_patient_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(vl_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     def show_pending_tests():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please search and select a patient first.")
#             return
#         tests_window = tk.Toplevel(vl_window)
#         tests_window.title(f"Pending VL Results for {selected_patient_name}")
#         tests_window.geometry("700x500")
#         tests_window.configure(bg='white')
#         tk.Label(tests_window, text=f"Pending VL Tests - {selected_patient_name}",
#                  font=("Arial", 12, "bold"), bg='white').pack(pady=10)
#         test_listbox = tk.Listbox(tests_window, width=80, height=10, font=("Arial", 10))
#         test_listbox.pack(pady=10)
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT visit_id, visit_date
#                 FROM visits
#                 WHERE patient_id = ? AND vl_test_ordered = 1 AND vl_value IS NULL
#                 ORDER BY visit_date DESC
#             """, (selected_patient_id,))
#             pending_tests = cursor.fetchall()
#             conn.close()
#             if not pending_tests:
#                 test_listbox.insert(tk.END, "No pending VL tests found.")
#             else:
#                 for vid, vdate in pending_tests:
#                     test_listbox.insert(tk.END, f"ID: {vid} | Date: {vdate}")
#             tk.Label(tests_window, text="Test Date Received:", bg='white').pack(pady=5)
#             date_entry = DateEntry(tests_window, date_pattern='dd-mm-yyyy', font=("Arial", 10))
#             date_entry.set_date(datetime.now())
#             date_entry.pack()
#             tk.Label(tests_window, text="Viral Load (copies/mL):", bg='white').pack(pady=5)
#             vl_entry = tk.Entry(tests_window, width=20, font=("Arial", 10))
#             vl_entry.pack()
#             tk.Label(tests_window, text="Notes (optional):", bg='white').pack(pady=5)
#             notes_entry = tk.Entry(tests_window, width=40)
#             notes_entry.pack()
#             def save_vl():
#                 try:
#                     vl_value = int(vl_entry.get().strip())
#                 except:
#                     messagebox.showerror("Invalid", "Please enter a valid number.")
#                     return
#                 visit_selection = test_listbox.curselection()
#                 if not visit_selection:
#                     messagebox.showwarning("Select", "Please select a test from the list.")
#                     return
#                 line_text = test_listbox.get(visit_selection[0])
#                 try:
#                     visit_id = int(line_text.split("|")[0].split(":")[1].strip())
#                 except:
#                     messagebox.showerror("Error", "Could not parse visit ID.")
#                     return
#                 notes = notes_entry.get().strip()
#                 vl_status = "Suppressed" if vl_value < 50 else "Not Suppressed"
#                 test_date = date_entry.get()
#                 try:
#                     conn = get_connection()
#                     cursor = conn.cursor()
#                     cursor.execute("""
#                         UPDATE visits SET vl_value = ?, vl_status = ?, notes = ?, visit_date = ?
#                         WHERE visit_id = ?
#                     """, (vl_value, vl_status, notes, test_date, visit_id))
#                     conn.commit()
#                     conn.close()
#                     messagebox.showinfo("Success", f"✅ VL Result saved: {vl_value} ({vl_status})")
#                     tests_window.destroy()
#                     vl_window.destroy()
#                     show_charts()
#                 except Exception as e:
#                     messagebox.showerror("Error", f"Save failed: {e}")
#             tk.Button(tests_window, text="💾 Save VL Result", bg="#28a745", fg="white",
#                       font=("Arial", 10, "bold"), command=save_vl).pack(pady=20)
#             tk.Button(tests_window, text="Close", command=tests_window.destroy).pack()
#         except Exception as e:
#             messagebox.showerror("Error", f"Load failed: {e}")
#     tk.Button(vl_window, text="➡️ Enter VL Result for Selected", command=show_pending_tests,
#               bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
#     tk.Button(vl_window, text="Close", command=vl_window.destroy).pack(pady=10)

# def open_schedule_appointment():
#     schedule_window = tk.Toplevel(root)
#     schedule_window.title("📅 Schedule Appointment")
#     schedule_window.geometry("600x400")
#     schedule_window.configure(bg='white')
#     schedule_window.grab_set()
#     tk.Label(schedule_window, text="Schedule Next Appointment",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     tk.Label(schedule_window, text="Enter Clinic Number or Search by Name:",
#              bg='white').pack(pady=5)
#     search_entry = tk.Entry(schedule_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(schedule_window, width=80, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(schedule_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     tk.Label(schedule_window, text="Appointment Date (DD-MM-YYYY):", bg='white').pack(pady=5)
#     date_entry = DateEntry(schedule_window, date_pattern='dd-mm-yyyy', font=("Arial", 10))
#     date_entry.set_date(datetime.now())
#     date_entry.pack()
#     tk.Label(schedule_window, text="Reason (e.g., Follow-up, VL Test):", bg='white').pack(pady=5)
#     reason_entry = tk.Entry(schedule_window, width=40, font=("Arial", 10))
#     reason_entry.pack()
#     def save_appointment():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please select a patient first.")
#             return
#         appt_date = date_entry.get()
#         reason = reason_entry.get().strip()
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 INSERT INTO appointments (patient_id, appt_date, reason)
#                 VALUES (?, ?, ?)
#             """, (selected_patient_id, appt_date, reason))
#             conn.commit()
#             conn.close()
#             messagebox.showinfo("Success", f"✅ Appointment scheduled for {selected_name} on {appt_date}")
#             schedule_window.destroy()
#             show_charts()
#         except Exception as e:
#             messagebox.showerror("Error", f"Save failed: {e}")
#     tk.Button(schedule_window, text="💾 Save Appointment", bg="#28a745", fg="white",
#               font=("Arial", 10, "bold"), command=save_appointment).pack(pady=20)
#     tk.Button(schedule_window, text="Close", command=schedule_window.destroy).pack(pady=5)

# def check_appointment_reminders():
#     reminder_window = tk.Toplevel(root)
#     reminder_window.title("🔔 Appointment Reminders")
#     reminder_window.geometry("800x500")
#     reminder_window.configure(bg='white')
#     reminder_window.grab_set()
#     tk.Label(reminder_window, text="APPOINTMENT REMINDER SYSTEM",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     today = datetime.now()
#     today_str = today.strftime("%d-%m-%Y")
#     tk.Label(reminder_window, text=f"TODAY: {today_str}", 
#              font=("Arial", 10, "bold"), bg='white', fg='blue').pack(pady=5)
#     reminder_listbox = tk.Listbox(reminder_window, width=100, height=20, font=("Arial", 10))
#     reminder_listbox.pack(pady=10, padx=20)
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT p.clinic_number, p.name, a.appt_date, a.reason
#             FROM appointments a
#             JOIN patients p ON a.patient_id = p.patient_id
#             WHERE a.status = 'Scheduled'
#             ORDER BY a.appt_date
#         """)
#         rows = cursor.fetchall()
#         conn.close()
#         has_alerts = False
#         for hno, name, appt_str, reason in rows:
#             try:
#                 appt_date = datetime.strptime(appt_str, "%d-%m-%Y")
#                 days_diff = (appt_date - today).days
#                 if days_diff == 21:
#                     msg = f"📅 3 WEEKS: {hno} | {name} | {appt_str} | {reason}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'orange'})
#                     has_alerts = True
#                 elif days_diff == 14:
#                     msg = f"📅 2 WEEKS: {hno} | {name} | {appt_str} | {reason}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'red'})
#                     has_alerts = True
#                 elif days_diff == 7:
#                     msg = f"📅 1 WEEK: {hno} | {name} | {appt_str} | {reason}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'purple'})
#                     has_alerts = True
#                 elif days_diff == 3:
#                     msg = f"📅 3 DAYS: {hno} | {name} | {appt_str} | {reason}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'blue'})
#                     has_alerts = True
#                 elif days_diff < 0:
#                     msg = f"❌ MISSED: {hno} | {name} | Was due on {appt_str}"
#                     reminder_listbox.insert(tk.END, msg)
#                     reminder_listbox.itemconfig(tk.END, {'fg': 'red'})
#                     has_alerts = True
#             except:
#                 continue
#         if not has_alerts:
#             reminder_listbox.insert(tk.END, "🟢 No upcoming or missed appointments.")
#             reminder_listbox.itemconfig(tk.END, {'fg': 'green'})
#     except Exception as e:
#         reminder_listbox.insert(tk.END, f"❌ Error loading appointments: {e}")
#         reminder_listbox.itemconfig(tk.END, {'fg': 'red'})
#     tk.Button(reminder_window, text="Close", command=reminder_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# def export_all_patients():
#     filename = f"all_patients_{datetime.now().strftime('%d-%m-%Y_%H%M')}.csv"
#     filepath = os.path.join("clinic_tracking_system/data_exports", filename)
#     os.makedirs(os.path.dirname(filepath), exist_ok=True)
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("SELECT clinic_number, name, age, gender, phone, registration_date FROM patients ORDER BY registration_date DESC")
#         rows = cursor.fetchall()
#         conn.close()
#         with open(filepath, "w", newline="", encoding="utf-8") as f:
#             writer = csv.writer(f)
#             writer.writerow(["Clinic Number", "Name", "Age", "Gender", "Phone", "Registration Date"])
#             writer.writerows(rows)
#         messagebox.showinfo("Success", f"✅ All patients exported to:\n{filepath}")
#     except Exception as e:
#         messagebox.showerror("Error", f"Export failed: {e}")

# def export_patient_history():
#     search_window = tk.Toplevel(root)
#     search_window.title("🔍 Select Patient for Export")
#     search_window.geometry("600x400")
#     search_window.configure(bg='white')
#     search_window.grab_set()
#     tk.Label(search_window, text="Search Patient for History Export",
#              font=("Arial", 12, "bold"), bg='white').pack(pady=10)
#     tk.Label(search_window, text="Enter Clinic Number or Name:", bg='white').pack(pady=5)
#     search_entry = tk.Entry(search_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(search_window, width=70, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(search_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     def do_export():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please select a patient first.")
#             return
#         filename = f"history_{selected_name.replace(' ', '_')}_{datetime.now().strftime('%d-%m-%Y_%H%M')}.csv"
#         filepath = os.path.join("clinic_tracking_system/data_exports", filename)
#         os.makedirs(os.path.dirname(filepath), exist_ok=True)
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT visit_date, purpose_drug_only, purpose_drugs_test, purpose_complaint,
#                        vl_value, vl_status, notes
#                 FROM visits
#                 WHERE patient_id = ?
#                 ORDER BY visit_date DESC
#             """, (selected_patient_id,))
#             visits = cursor.fetchall()
#             conn.close()
#             with open(filepath, "w", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 writer.writerow([f"Patient History: {selected_name}"])
#                 writer.writerow(["Visit Date", "Purpose", "VL Value", "Status", "Notes"])
#                 for row in visits:
#                     vdate, drug_only, drugs_test, complaint, vl_val, vl_stat, note = row
#                     if drug_only:
#                         purpose = "Drug Pickup Only"
#                     elif drugs_test:
#                         purpose = "Drugs + Test"
#                     elif complaint:
#                         purpose = "Complaint"
#                     else:
#                         purpose = "Follow-up"
#                     writer.writerow([
#                         vdate,
#                         purpose,
#                         vl_val if vl_val is not None else "",
#                         vl_stat if vl_stat else "",
#                         note or ""
#                     ])
#             messagebox.showinfo("Success", f"✅ Patient history exported to:\n{filepath}")
#             search_window.destroy()
#         except Exception as e:
#             messagebox.showerror("Error", f"Export failed: {e}")
#     tk.Button(search_window, text="📤 Export Selected Patient's History",
#               bg="#28a745", fg="white", font=("Arial", 10, "bold"),
#               command=do_export).pack(pady=10)
#     tk.Button(search_window, text="Close", command=search_window.destroy).pack(pady=10)

# def export_monthly_summary():
#     select_window = tk.Toplevel(root)
#     select_window.title("📅 Select Month & Year")
#     select_window.geometry("400x300")
#     select_window.configure(bg='white')
#     select_window.grab_set()

#     tk.Label(select_window, text="EXPORT MONTHLY REPORT",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)

#     tk.Label(select_window, text="Select Month:", bg='white', font=("Arial", 10)).pack(pady=5)
#     month_var = tk.StringVar(value=datetime.now().strftime("%B"))
#     month_dropdown = ttk.Combobox(select_window, textvariable=month_var, state="readonly", font=("Arial", 10))
#     month_dropdown['values'] = (
#         'January', 'February', 'March', 'April', 'May', 'June',
#         'July', 'August', 'September', 'October', 'November', 'December'
#     )
#     month_dropdown.pack(pady=5)

#     tk.Label(select_window, text="Select Year:", bg='white', font=("Arial", 10)).pack(pady=5)
#     current_year = datetime.now().year
#     years = [str(y) for y in range(current_year - 5, current_year + 2)]
#     year_var = tk.StringVar(value=str(current_year))
#     year_dropdown = ttk.Combobox(select_window, textvariable=year_var, values=years, state="readonly", font=("Arial", 10))
#     year_dropdown.pack(pady=5)

#     def generate_report():
#         selected_month_name = month_var.get()
#         selected_year = year_var.get()

#         try:
#             selected_month_num = datetime.strptime(selected_month_name, "%B").month
#             current_month_str = f"{selected_month_num:02d}-{selected_year}"
#             report_month_str = f"{selected_month_name}_{selected_year}"

#             filename = f"monthly_report_{report_month_str}.csv"
#             filepath = os.path.join("clinic_tracking_system/data_exports", filename)
#             os.makedirs(os.path.dirname(filepath), exist_ok=True)

#             conn = get_connection()
#             cursor = conn.cursor()

#             cursor.execute("""
#                 SELECT COUNT(DISTINCT patient_id) 
#                 FROM visits 
#                 WHERE visit_date LIKE ?
#             """, (f"%-{current_month_str}",))
#             total_visited = cursor.fetchone()[0]

#             cursor.execute("""
#                 SELECT COUNT(*) 
#                 FROM visits 
#                 WHERE visit_date LIKE ? AND purpose_drug_only = 1
#             """, (f"%-{current_month_str}",))
#             drug_only = cursor.fetchone()[0]

#             cursor.execute("""
#                 SELECT COUNT(*) 
#                 FROM visits 
#                 WHERE visit_date LIKE ? AND purpose_drugs_test = 1
#             """, (f"%-{current_month_str}",))
#             drugs_test = cursor.fetchone()[0]

#             cursor.execute("""
#                 SELECT COUNT(*) 
#                 FROM appointments 
#                 WHERE appt_date LIKE ? AND status = 'Scheduled'
#             """, (f"%-{current_month_str}",))
#             expected = cursor.fetchone()[0]

#             cursor.execute("""
#                 SELECT 
#                     COUNT(CASE WHEN vl_status = 'Suppressed' THEN 1 END),
#                     COUNT(*) 
#                 FROM visits WHERE vl_value IS NOT NULL
#             """)
#             suppressed, total_with_results = cursor.fetchone()
#             suppression_rate = (suppressed / total_with_results * 100) if total_with_results > 0 else 0

#             # NEW: Count VL Tests by Age Group
#             age_groups = [
#                 ("1 - 4", 1, 4),
#                 ("5 - 9", 5, 9),
#                 ("10 - 14", 10, 14),
#                 ("15 - 19", 15, 19),
#                 ("20 - 25", 20, 25)
#             ]
#             vl_test_counts = []
#             for label, low, high in age_groups:
#                 cursor.execute("""
#                     SELECT COUNT(*)
#                     FROM visits v
#                     JOIN patients p ON v.patient_id = p.patient_id
#                     WHERE v.visit_date LIKE ?
#                     AND p.age BETWEEN ? AND ?
#                     AND (v.vl_test_ordered = 1 OR v.vl_value IS NOT NULL)
#                 """, (f"%-{current_month_str}", low, high))
#                 count = cursor.fetchone()[0]
#                 vl_test_counts.append((label, count))

#             conn.close()

#             with open(filepath, "w", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 writer.writerow(["Monthly Clinic Report", report_month_str.replace('_', ' ')])
#                 writer.writerow([])
#                 writer.writerow(["Metric", "Value"])
#                 writer.writerow(["Total Clients Visited", total_visited])
#                 writer.writerow(["Drug-Only Pickups", drug_only])
#                 writer.writerow(["Drugs + VL Test", drugs_test])
#                 writer.writerow(["Expected Visitors", expected])
#                 writer.writerow(["Actual Visitors", total_visited])
#                 writer.writerow(["Missed Appointments", max(0, expected - total_visited)])
#                 writer.writerow([])
#                 writer.writerow(["Viral Load Results"])
#                 writer.writerow(["Patients with Results", total_with_results])
#                 writer.writerow(["Suppressed (<50)", suppressed])
#                 writer.writerow(["Not Suppressed (≥50)", total_with_results - suppressed])
#                 writer.writerow(["Suppression Rate (%)", f"{suppression_rate:.1f}%"])
                
#                 writer.writerow([])
#                 writer.writerow(["Viral Load Tests by Age Group", ""])
#                 writer.writerow(["Age Group", "Number Tested"])
#                 for label, count in vl_test_counts:
#                     writer.writerow([f"{label} years", count])

#             messagebox.showinfo("Success", f"✅ Monthly report exported to:\n{filepath}")
#             select_window.destroy()

#         except Exception as e:
#             messagebox.showerror("Error", f"Export failed: {e}")

#     tk.Button(select_window, text="Generate Report", bg="#28a745", fg="white",
#               font=("Arial", 10, "bold"), command=generate_report).pack(pady=20)
#     tk.Button(select_window, text="Cancel", command=select_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=5)

# def upload_client_excel():
#     file_path = filedialog.askopenfilename(
#         title="Select Client Excel File",
#         filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
#     )
#     if not file_path:
#         return
#     try:
#         df = pd.read_excel(file_path)
#         if 'Client_No.' not in df.columns:
#             messagebox.showerror("Error", "Missing required column: Client_No.")
#             return
#         if 'Last name' not in df.columns or 'First Name' not in df.columns:
#             messagebox.showerror("Error", "Missing name columns: Last name or First Name")
#             return
#         if 'Age' not in df.columns:
#             messagebox.showerror("Error", "Missing required column: Age")
#             return
#         conn = get_connection()
#         cursor = conn.cursor()
#         added_count = 0
#         skipped_count = 0
#         for _, row in df.iterrows():
#             clinic_num = str(row['Client_No.']).strip()
#             first_name = str(row['First Name']).strip()
#             last_name = str(row['Last name']).strip()
#             name = f"{first_name} {last_name}"
#             try:
#                 age = int(row['Age'])
#             except:
#                 continue
#             phone = str(row.get('Phone number', '')).strip()
#             gender = "Other"
#             reg_date = datetime.now().strftime("%d-%m-%Y")
#             if not clinic_num or not name:
#                 continue
#             cursor.execute("SELECT patient_id FROM patients WHERE clinic_number = ?", (clinic_num,))
#             if cursor.fetchone():
#                 skipped_count += 1
#                 continue
#             cursor.execute("""
#                 INSERT INTO patients (clinic_number, name, age, gender, phone, registration_date)
#                 VALUES (?, ?, ?, ?, ?, ?)
#             """, (clinic_num, name, age, gender, phone, reg_date))
#             added_count += 1
#         conn.commit()
#         conn.close()
#         messagebox.showinfo("Success", f"✅ Added {added_count} patients.\n⏭️ Skipped {skipped_count} (already in system)")
#         show_charts()
#     except Exception as e:
#         messagebox.showerror("Upload Failed", f"Could not read Excel file:\n{e}")

# def open_view_patient_history():
#     history_window = tk.Toplevel(root)
#     history_window.title("📋 Patient Visit History")
#     history_window.geometry("900x600")
#     history_window.configure(bg='white')
#     history_window.grab_set()
#     tk.Label(history_window, text="VIEW PATIENT HISTORY", 
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     tk.Label(history_window, text="Enter Clinic Number or Search by Name:", 
#              bg='white').pack(pady=5)
#     search_entry = tk.Entry(history_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(history_window, width=80, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(history_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     def show_history():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please search and select a patient first.")
#             return
#         detail_window = tk.Toplevel(history_window)
#         detail_window.title(f"History: {selected_name}")
#         detail_window.geometry("900x500")
#         detail_window.configure(bg='white')
#         detail_window.grab_set()
#         tk.Label(detail_window, text=f"PATIENT HISTORY: {selected_name}",
#                  font=("Arial", 12, "bold"), bg='white', fg="#003366").pack(pady=10)
#         # Fetch next appointment
#         try:
#             conn_appt = get_connection()
#             cursor_appt = conn_appt.cursor()
#             cursor_appt.execute("""
#                 SELECT appt_date, reason FROM appointments 
#                 WHERE patient_id = ? AND status = 'Scheduled'
#                 ORDER BY appt_date ASC LIMIT 1
#             """, (selected_patient_id,))
#             appt_row = cursor_appt.fetchone()
#             conn_appt.close()
#             if appt_row:
#                 next_date, reason = appt_row
#                 tk.Label(detail_window, text=f"📅 Next Appointment: {next_date} | Reason: {reason}",
#                          font=("Arial", 10), bg='white', fg='blue').pack(pady=5)
#             else:
#                 tk.Label(detail_window, text="📅 Next Appointment: None Scheduled",
#                          font=("Arial", 10), bg='white', fg='gray').pack(pady=5)
#         except Exception as e:
#             tk.Label(detail_window, text="📅 Next Appointment: Error loading",
#                      font=("Arial", 10), bg='white', fg='red').pack(pady=5)
#         columns = ("Visit Date", "Purpose", "VL Value", "Status", "Notes")
#         tree = ttk.Treeview(detail_window, columns=columns, show="headings", height=15)
#         for col in columns:
#             tree.heading(col, text=col)
#             tree.column(col, width=120, anchor="center")
#         scrollbar = ttk.Scrollbar(detail_window, orient="vertical", command=tree.yview)
#         tree.configure(yscrollcommand=scrollbar.set)
#         scrollbar.pack(side="right", fill="y")
#         tree.pack(fill="both", expand=True, padx=20, pady=10)
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT visit_date, purpose_drug_only, purpose_drugs_test, purpose_complaint,
#                        vl_value, vl_status, notes
#                 FROM visits
#                 WHERE patient_id = ?
#                 ORDER BY visit_date DESC
#             """, (selected_patient_id,))
#             rows = cursor.fetchall()
#             conn.close()
#             for row in rows:
#                 vdate, drug_only, drugs_test, complaint, vl_val, vl_stat, note = row
#                 if drug_only:
#                     purpose = "💊 Drug Pickup"
#                 elif drugs_test:
#                     purpose = "💊+🧬 Drugs + Test"
#                 elif complaint:
#                     purpose = "⚠️ Complaint"
#                 else:
#                     purpose = "🔁 Follow-up"
#                 if vl_val is not None:
#                     color = "✅" if vl_val < 50 else "❌"
#                     vl_text = f"{color} {vl_val}"
#                 else:
#                     vl_text = "🟡 Pending"
#                 tree.insert("", "end", values=(vdate, purpose, vl_val or "", vl_text, note or ""))
#         except Exception as e:
#             messagebox.showerror("Error", f"Failed to load history: {e}")
#         tk.Button(detail_window, text="Close", command=detail_window.destroy,
#                   bg="red", fg="white", font=("Arial", 10)).pack(pady=10)
#     tk.Button(history_window, text="➡️ View Selected Patient's History",
#               bg="#28a745", fg="white", font=("Arial", 10, "bold"),
#               command=show_history).pack(pady=10)
#     tk.Button(history_window, text="Close", command=history_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# # === EDIT PATIENT FUNCTION ===
# def open_edit_patient():
#     edit_window = tk.Toplevel(root)
#     edit_window.title("✏️ Edit Patient Details")
#     edit_window.geometry("600x400")
#     edit_window.configure(bg='white')
#     edit_window.grab_set()
#     tk.Label(edit_window, text="Edit Patient Details",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     tk.Label(edit_window, text="Enter Clinic Number or Search by Name:",
#              bg='white').pack(pady=5)
#     search_entry = tk.Entry(edit_window, width=40, font=("Arial", 10))
#     search_entry.pack()
#     result_listbox = tk.Listbox(edit_window, width=80, height=8, font=("Arial", 10))
#     result_listbox.pack(pady=10)
#     selected_patient_id = None
#     selected_name = ""
#     def perform_search():
#         nonlocal selected_patient_id, selected_name
#         query = search_entry.get().strip()
#         if not query:
#             messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
#             return
#         result_listbox.delete(0, tk.END)
#         selected_patient_id = None
#         selected_name = ""
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             if '-' in query:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE clinic_number = ?
#                 """, (query,))
#             else:
#                 cursor.execute("""
#                     SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
#                 """, (f"%{query.lower()}%",))
#             results = cursor.fetchall()
#             conn.close()
#             if not results:
#                 result_listbox.insert(tk.END, "No patient found.")
#             else:
#                 for pid, name in results:
#                     result_listbox.insert(tk.END, f"{name} ({pid})")
#                 selected_patient_id = results[0][0]
#                 selected_name = results[0][1]
#                 def on_select(event):
#                     nonlocal selected_patient_id, selected_name
#                     selection = result_listbox.curselection()
#                     if selection:
#                         idx = selection[0]
#                         selected_patient_id = results[idx][0]
#                         selected_name = results[idx][1]
#                 result_listbox.bind("<<ListboxSelect>>", on_select)
#         except Exception as e:
#             messagebox.showerror("Error", f"Database error: {e}")
#     tk.Button(edit_window, text="🔍 Search", command=perform_search,
#               bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
#     def open_edit_form():
#         if not selected_patient_id:
#             messagebox.showwarning("Selection", "Please search and select a patient first.")
#             return
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT name, phone, date_of_birth, gender FROM patients WHERE patient_id = ?
#         """, (selected_patient_id,))
#         row = cursor.fetchone()
#         conn.close()
#         if not row:
#             messagebox.showerror("Error", "Patient not found.")
#             return
#         name, phone, dob, gender = row
#         form_window = tk.Toplevel(edit_window)
#         form_window.title(f"✏️ Edit: {selected_name}")
#         form_window.geometry("500x400")
#         form_window.configure(bg='white')
#         form_window.grab_set()
#         tk.Label(form_window, text=f"Edit Details for {selected_name}",
#                  font=("Arial", 12, "bold"), bg='white').pack(pady=10)
#         tk.Label(form_window, text="Full Name", bg='white').pack(pady=5)
#         name_entry = tk.Entry(form_window, width=30, font=("Arial", 10))
#         name_entry.insert(0, name)
#         name_entry.pack()
#         tk.Label(form_window, text="Phone", bg='white').pack(pady=5)
#         phone_entry = tk.Entry(form_window, width=30, font=("Arial", 10))
#         phone_entry.insert(0, phone or "")
#         phone_entry.pack()
#         tk.Label(form_window, text="Date of Birth", bg='white').pack(pady=5)
#         dob_entry = DateEntry(form_window, width=27, background='darkblue',
#                               foreground='white', borderwidth=2, font=("Arial", 10),
#                               date_pattern='dd-mm-yyyy')
#         if dob:
#             dob_entry.set_date(datetime.strptime(dob, "%d-%m-%Y"))
#         dob_entry.pack(pady=5)
#         # --- GENDER EDIT ---
#         tk.Label(form_window, text="Gender (Fix M/F to Male/Female)", bg='white').pack(pady=5)
#         gender_var = tk.StringVar(value=gender)
#         gender_dropdown = ttk.Combobox(form_window, textvariable=gender_var, state="readonly", font=("Arial", 10))
#         gender_dropdown['values'] = ("Male", "Female", "Other")
#         gender_dropdown.current(0 if gender == "Male" else 1 if gender == "Female" else 2)
#         gender_dropdown.pack()
#         def save_edits():
#             new_name = name_entry.get().strip()
#             new_phone = phone_entry.get().strip()
#             new_dob = dob_entry.get()
#             if not new_name:
#                 messagebox.showerror("Error", "Name is required.")
#                 return
#             new_age = calculate_age(new_dob)
#             if new_age is None:
#                 messagebox.showerror("Error", "Invalid Date of Birth.")
#                 return
#             new_gender = gender_var.get()
#             try:
#                 conn = get_connection()
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     UPDATE patients
#                     SET name = ?, phone = ?, date_of_birth = ?, age = ?, gender = ?
#                     WHERE patient_id = ?
#                 """, (new_name, new_phone, new_dob, new_age, new_gender, selected_patient_id))
#                 conn.commit()
#                 conn.close()
#                 messagebox.showinfo("Success", "✅ Patient details updated!")
#                 form_window.destroy()
#                 edit_window.destroy()
#                 show_charts()
#             except Exception as e:
#                 messagebox.showerror("Error", f"Update failed: {e}")
#         tk.Button(form_window, text="💾 Save Changes", bg="#28a745", fg="white",
#                   font=("Arial", 10, "bold"), command=save_edits).pack(pady=20)
#         tk.Button(form_window, text="Cancel", command=form_window.destroy).pack()
#     tk.Button(edit_window, text="➡️ Edit Selected Patient", command=open_edit_form,
#               bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
#     tk.Button(edit_window, text="Close", command=edit_window.destroy).pack(pady=10)

# # === PENDING VL LIST FUNCTION ===
# def open_pending_vl_list():
#     pending_window = tk.Toplevel(root)
#     pending_window.title("🧬 Pending Viral Load Results")
#     pending_window.geometry("800x600")
#     pending_window.configure(bg='white')
#     pending_window.grab_set()
#     tk.Label(pending_window, text="PENDING VIRAL LOAD RESULTS",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     result_listbox = tk.Listbox(pending_window, width=100, height=20, font=("Arial", 10))
#     result_listbox.pack(pady=10, padx=20)
#     selected_patient_id = None
#     selected_patient_name = ""
#     def load_pending_vl():
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT p.clinic_number, p.name, v.visit_date, v.visit_id
#                 FROM visits v
#                 JOIN patients p ON v.patient_id = p.patient_id
#                 WHERE v.vl_test_ordered = 1 AND v.vl_value IS NULL
#                 ORDER BY v.visit_date DESC
#             """)
#             rows = cursor.fetchall()
#             conn.close()
#             result_listbox.delete(0, tk.END)
#             if not rows:
#                 result_listbox.insert(tk.END, "No pending VL tests found.")
#             else:
#                 for row in rows:
#                     clinic_num, name, visit_date, visit_id = row
#                     result_listbox.insert(tk.END, f"{clinic_num} | {name} | {visit_date} (ID: {visit_id})")
#         except Exception as e:
#             messagebox.showerror("Error", f"Failed to load pending VL: {e}")
#     load_pending_vl()
#     def open_edit_form(event):
#         selection = result_listbox.curselection()
#         if not selection:
#             return
#         line_text = result_listbox.get(selection[0])
#         parts = line_text.split(" | ")
#         if len(parts) < 3:
#             return
#         clinic_num = parts[0]
#         name = parts[1]
#         visit_info = parts[2].split(" (ID: ")
#         visit_date = visit_info[0]
#         visit_id_str = visit_info[1].replace(")", "")
#         try:
#             visit_id = int(visit_id_str)
#         except:
#             messagebox.showerror("Error", "Could not parse visit ID.")
#             return
#         form_window = tk.Toplevel(pending_window)
#         form_window.title(f"🧬 Enter VL Result for {name}")
#         form_window.geometry("600x400")
#         form_window.configure(bg='white')
#         form_window.grab_set()
#         tk.Label(form_window, text=f"Enter VL Result for {name}",
#                  font=("Arial", 12, "bold"), bg='white').pack(pady=10)
#         tk.Label(form_window, text=f"Visit Date: {visit_date}", bg='white', font=("Arial", 10)).pack(pady=5)
#         tk.Label(form_window, text="Viral Load (copies/mL):", bg='white').pack(pady=5)
#         vl_entry = tk.Entry(form_window, width=20, font=("Arial", 10))
#         vl_entry.pack()
#         tk.Label(form_window, text="Notes (optional):", bg='white').pack(pady=5)
#         notes_entry = tk.Entry(form_window, width=40)
#         notes_entry.pack()
#         def save_vl():
#             try:
#                 vl_value = int(vl_entry.get().strip())
#             except:
#                 messagebox.showerror("Invalid", "Please enter a valid number.")
#                 return
#             notes = notes_entry.get().strip()
#             vl_status = "Suppressed" if vl_value < 50 else "Not Suppressed"
#             try:
#                 conn = get_connection()
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     UPDATE visits SET vl_value = ?, vl_status = ?, notes = ?
#                     WHERE visit_id = ?
#                 """, (vl_value, vl_status, notes, visit_id))
#                 conn.commit()
#                 conn.close()
#                 messagebox.showinfo("Success", f"✅ VL Result saved: {vl_value} ({vl_status})")
#                 form_window.destroy()
#                 pending_window.destroy()
#                 show_charts()
#             except Exception as e:
#                 messagebox.showerror("Error", f"Save failed: {e}")
#         tk.Button(form_window, text="💾 Save VL Result", bg="#28a745", fg="white",
#                   font=("Arial", 10, "bold"), command=save_vl).pack(pady=20)
#         tk.Button(form_window, text="Cancel", command=form_window.destroy).pack()
#     result_listbox.bind("<Double-Button-1>", open_edit_form)
#     tk.Button(pending_window, text="Close", command=pending_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# # === GRADUATION ALERTS FUNCTION ===
# def open_graduation_alerts():
#     alerts_window = tk.Toplevel(root)
#     alerts_window.title("🎓 Upcoming Graduations")
#     alerts_window.geometry("800x600")
#     alerts_window.configure(bg='white')
#     alerts_window.grab_set()
#     tk.Label(alerts_window, text="PATIENTS TURNING 25 NEXT MONTH",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     result_listbox = tk.Listbox(alerts_window, width=100, height=20, font=("Arial", 10))
#     result_listbox.pack(pady=10, padx=20)
#     today = datetime.now()
#     next_month = today.month + 1 if today.month < 12 else 1
#     next_year = today.year if today.month < 12 else today.year + 1
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT clinic_number, name, date_of_birth, age
#             FROM patients
#             WHERE date_of_birth IS NOT NULL AND status = 'Active'
#             ORDER BY name
#         """)
#         rows = cursor.fetchall()
#         conn.close()
#         result_listbox.delete(0, tk.END)
#         found = False
#         for row in rows:
#             clinic_num, name, dob, age = row
#             if not dob:
#                 continue
#             try:
#                 birth_day, birth_month, birth_year = map(int, dob.split('-'))
#                 turn_25_date = datetime(birth_year + 25, birth_month, birth_day)
#                 turn_25_month = turn_25_date.month
#                 turn_25_year = turn_25_date.year
#                 if turn_25_month == next_month and turn_25_year == next_year:
#                     result_listbox.insert(tk.END, f"{clinic_num} | {name} | DOB: {dob} | Age: {age}")
#                     found = True
#             except:
#                 continue
#         if not found:
#             result_listbox.insert(tk.END, "🟢 No patients turning 25 next month.")
#             result_listbox.itemconfig(tk.END, {'fg': 'green'})
#     except Exception as e:
#         result_listbox.insert(tk.END, f"❌ Error loading: {e}")
#         result_listbox.itemconfig(tk.END, {'fg': 'red'})
#     tk.Button(alerts_window, text="Close", command=alerts_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# # === TODAY'S VISITS LIST FUNCTION ===
# def open_todays_visits_list():
#     today_window = tk.Toplevel(root)
#     today_window.title("📅 Today's Visits")
#     today_window.geometry("800x600")
#     today_window.configure(bg='white')
#     today_window.grab_set()
#     tk.Label(today_window, text="PATIENTS WHO VISITED TODAY",
#              font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
#     result_listbox = tk.Listbox(today_window, width=100, height=20, font=("Arial", 10))
#     result_listbox.pack(pady=10, padx=20)
#     selected_patient_id = None
#     selected_patient_name = ""
#     def load_todays_visits():
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT DISTINCT p.clinic_number, p.name, v.visit_date
#                 FROM visits v
#                 JOIN patients p ON v.patient_id = p.patient_id
#                 WHERE v.visit_date = ?
#                 ORDER BY v.visit_date DESC
#             """, (today_str,))
#             rows = cursor.fetchall()
#             conn.close()
#             result_listbox.delete(0, tk.END)
#             if not rows:
#                 result_listbox.insert(tk.END, "No visits recorded today.")
#                 result_listbox.itemconfig(tk.END, {'fg': 'gray'})
#             else:
#                 for row in rows:
#                     clinic_num, name, visit_date = row
#                     result_listbox.insert(tk.END, f"{clinic_num} | {name} | {visit_date}")
#         except Exception as e:
#             result_listbox.insert(tk.END, f"❌ Error loading today's visits: {e}")
#             result_listbox.itemconfig(tk.END, {'fg': 'red'})
#     load_todays_visits()
#     def open_patient_history(event):
#         selection = result_listbox.curselection()
#         if not selection:
#             return
#         line_text = result_listbox.get(selection[0])
#         parts = line_text.split(" | ")
#         if len(parts) < 2:
#             return
#         clinic_num = parts[0]
#         name = parts[1]
#         history_window = tk.Toplevel(today_window)
#         history_window.title(f"📋 History: {name}")
#         history_window.geometry("900x500")
#         history_window.configure(bg='white')
#         history_window.grab_set()
#         tk.Label(history_window, text=f"PATIENT HISTORY: {name}",
#                  font=("Arial", 12, "bold"), bg='white', fg="#003366").pack(pady=10)
#         # Fetch next appointment
#         try:
#             conn_appt = get_connection()
#             cursor_appt = conn_appt.cursor()
#             cursor_appt.execute("""
#                 SELECT appt_date, reason FROM appointments 
#                 WHERE patient_id = (
#                     SELECT patient_id FROM patients WHERE clinic_number = ?
#                 ) AND status = 'Scheduled'
#                 ORDER BY appt_date ASC LIMIT 1
#             """, (clinic_num,))
#             appt_row = cursor_appt.fetchone()
#             conn_appt.close()
#             if appt_row:
#                 next_date, reason = appt_row
#                 tk.Label(history_window, text=f"📅 Next Appointment: {next_date} | Reason: {reason}",
#                          font=("Arial", 10), bg='white', fg='blue').pack(pady=5)
#             else:
#                 tk.Label(history_window, text="📅 Next Appointment: None Scheduled",
#                          font=("Arial", 10), bg='white', fg='gray').pack(pady=5)
#         except Exception as e:
#             tk.Label(history_window, text="📅 Next Appointment: Error loading",
#                      font=("Arial", 10), bg='white', fg='red').pack(pady=5)
#         columns = ("Visit Date", "Purpose", "VL Value", "Status", "Notes")
#         tree = ttk.Treeview(history_window, columns=columns, show="headings", height=15)
#         for col in columns:
#             tree.heading(col, text=col)
#             tree.column(col, width=120, anchor="center")
#         scrollbar = ttk.Scrollbar(history_window, orient="vertical", command=tree.yview)
#         tree.configure(yscrollcommand=scrollbar.set)
#         scrollbar.pack(side="right", fill="y")
#         tree.pack(fill="both", expand=True, padx=20, pady=10)
#         try:
#             conn = get_connection()
#             cursor = conn.cursor()
#             cursor.execute("""
#                 SELECT visit_date, purpose_drug_only, purpose_drugs_test, purpose_complaint,
#                        vl_value, vl_status, notes
#                 FROM visits
#                 WHERE patient_id = (
#                     SELECT patient_id FROM patients WHERE clinic_number = ?
#                 )
#                 ORDER BY visit_date DESC
#             """, (clinic_num,))
#             visits = cursor.fetchall()
#             conn.close()
#             for row in visits:
#                 vdate, drug_only, drugs_test, complaint, vl_val, vl_stat, note = row
#                 if drug_only:
#                     purpose = "💊 Drug Pickup"
#                 elif drugs_test:
#                     purpose = "💊+🧬 Drugs + Test"
#                 elif complaint:
#                     purpose = "⚠️ Complaint"
#                 else:
#                     purpose = "🔁 Follow-up"
#                 if vl_val is not None:
#                     color = "✅" if vl_val < 50 else "❌"
#                     vl_text = f"{color} {vl_val}"
#                 else:
#                     vl_text = "🟡 Pending"
#                 tree.insert("", "end", values=(vdate, purpose, vl_val or "", vl_text, note or ""))
#         except Exception as e:
#             messagebox.showerror("Error", f"Failed to load history: {e}")
#         tk.Button(history_window, text="Close", command=history_window.destroy,
#                   bg="red", fg="white", font=("Arial", 10)).pack(pady=10)
#     result_listbox.bind("<Double-Button-1>", open_patient_history)
#     tk.Button(today_window, text="Close", command=today_window.destroy,
#               bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# # === FIX ALL GENDERS BUTTON ===
# def open_fix_genders():
#     fix_all_genders()

# # === FANCY CHARTS WITH HOVER EFFECT ===


# def show_charts():
#     # Clear everything inside charts_frame
#     for widget in charts_frame.winfo_children():
#         widget.destroy()

#     fig = plt.Figure(figsize=(12, 8), dpi=80)
#     grid = fig.add_gridspec(3, 2, hspace=0.5)
#     conn = get_connection()
#     cursor = conn.cursor()

#     # 1. Gender Distribution (Pie)
#     ax1 = fig.add_subplot(grid[0, 0])
#     cursor.execute("SELECT gender, COUNT(*) FROM patients GROUP BY gender")
#     data = cursor.fetchall()
#     if data:
#         labels = [row[0] for row in data]
#         sizes = [row[1] for row in data]
#         wedges, texts, autotexts = ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=['#ff9999','#66b3ff','#99ff99'])
#         ax1.set_title("Gender Distribution")
#         # Hover effect
#         for i, wedge in enumerate(wedges):
#             wedge.set_gid(f"wedge{i}")
#         for i, text in enumerate(texts):
#             text.set_gid(f"text{i}")
#         for i, autotext in enumerate(autotexts):
#             autotext.set_gid(f"autotext{i}")

#     # 2. Suppression by Gender
#     ax2 = fig.add_subplot(grid[0, 1])
#     cursor.execute("""
#         SELECT p.gender, 
#                SUM(CASE WHEN v.vl_status = 'Suppressed' THEN 1 ELSE 0 END),
#                COUNT(v.vl_value)
#         FROM patients p JOIN visits v ON p.patient_id = v.patient_id
#         WHERE v.vl_value IS NOT NULL
#         GROUP BY p.gender
#     """)
#     suppression_data = cursor.fetchall()
#     if suppression_data:
#         genders = []
#         rates = []
#         for gender, suppressed, total in suppression_data:
#             rate = (suppressed / total * 100) if total > 0 else 0
#             genders.append(gender)
#             rates.append(rate)
#         bars = ax2.bar(genders, rates, color=['#ff9999','#66b3ff','#99ff99'], alpha=0.8)
#         ax2.set_title("VL Suppression Rate by Gender")
#         ax2.set_ylabel("Rate (%)")
#         ax2.set_ylim(0, 100)
#         for bar, rate in zip(bars, rates):
#             ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
#                      f'{rate:.1f}%', ha='center', va='bottom')
#         # Hover effect
#         for i, bar in enumerate(bars):
#             bar.set_gid(f"bar{i}")

#     # 3. Suppression by Age Group
#     ax3 = fig.add_subplot(grid[1:, :])
#     age_bins = [(5,9), (10,14), (15,19), (20,25)]
#     age_labels = ["5-9", "10-14", "15-19", "20-25"]
#     suppression_rates = []
#     for low, high in age_bins:
#         cursor.execute("""
#             SELECT 
#                 SUM(CASE WHEN v.vl_status = 'Suppressed' THEN 1 ELSE 0 END),
#                 COUNT(v.vl_value)
#             FROM patients p JOIN visits v ON p.patient_id = v.patient_id
#             WHERE v.vl_value IS NOT NULL AND p.age BETWEEN ? AND ?
#         """, (low, high))
#         suppressed, total = cursor.fetchone()
#         rate = (suppressed / total * 100) if total > 0 else 0
#         suppression_rates.append(rate)
#     bars3 = ax3.bar(age_labels, suppression_rates, color='skyblue', edgecolor='black')
#     ax3.set_title("Viral Load Suppression by Age Group")
#     ax3.set_ylabel("Suppression Rate (%)")
#     ax3.set_ylim(0, 100)
#     for bar, rate in zip(bars3, suppression_rates):
#         ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
#                  f'{rate:.1f}%', ha='center', va='bottom')
#         # Hover effect
#         for i, bar in enumerate(bars3):
#             bar.set_gid(f"agebar{i}")

#     conn.close()

#     # Attach plot to Tkinter
#     canvas = FigureCanvasTkAgg(fig, master=charts_frame)
#     canvas.draw()
#     canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

#     # Add hover events
#     def on_hover(event):
#         if hasattr(event, 'inaxes') and event.inaxes:
#             ax = event.inaxes
#             if ax == ax1:
#                 for i, wedge in enumerate(ax1.patches):
#                     if wedge.contains_point((event.xdata, event.ydata)):
#                         wedge.set_transform(ax.transData)
#                         wedge.set_linewidth(3)
#                         wedge.set_edgecolor('black')
#                     else:
#                         wedge.set_linewidth(1)
#                         wedge.set_edgecolor('white')
#             elif ax == ax2:
#                 for i, bar in enumerate(ax2.patches):
#                     if bar.contains_point((event.xdata, event.ydata)):
#                         bar.set_height(bar.get_height() * 1.05)
#                         bar.set_alpha(0.9)
#                     else:
#                         bar.set_height(bar.get_height() / 1.05)
#                         bar.set_alpha(0.8)
#             elif ax == ax3:
#                 for i, bar in enumerate(ax3.patches):
#                     if bar.contains_point((event.xdata, event.ydata)):
#                         bar.set_height(bar.get_height() * 1.05)
#                         bar.set_alpha(0.9)
#                     else:
#                         bar.set_height(bar.get_height() / 1.05)
#                         bar.set_alpha(0.8)
#             canvas.draw()

#     def on_leave(event):
#         if hasattr(event, 'inaxes') and event.inaxes:
#             ax = event.inaxes
#             if ax == ax1:
#                 for wedge in ax1.patches:
#                     wedge.set_linewidth(1)
#                     wedge.set_edgecolor('white')
#             elif ax == ax2:
#                 for bar in ax2.patches:
#                     bar.set_height(bar.get_height() / 1.05)
#                     bar.set_alpha(0.8)
#             elif ax == ax3:
#                 for bar in ax3.patches:
#                     bar.set_height(bar.get_height() / 1.05)
#                     bar.set_alpha(0.8)
#             canvas.draw()

#     canvas.mpl_connect('motion_notify_event', on_hover)
#     canvas.mpl_connect('figure_leave_event', on_leave)

# show_charts()

# # === FINAL STATS SETUP (after all functions are defined) ===
# conn = get_connection()
# cursor = conn.cursor()
# cursor.execute("SELECT COUNT(*) FROM patients")
# total_patients = cursor.fetchone()[0]

# cursor.execute("SELECT COUNT(*) FROM visits WHERE visit_date = ?", (today_str,))
# today_visits = cursor.fetchone()[0] if cursor.arraysize > 0 else 0

# cursor.execute("SELECT COUNT(*) FROM visits WHERE vl_test_ordered = 1 AND vl_value IS NULL")
# pending_vl = cursor.fetchone()[0]

# cursor.execute("SELECT COUNT(*) FROM appointments WHERE appt_date < ? AND status = 'Scheduled'", (today_str,))
# missed_appts = cursor.fetchone()[0]

# graduated = get_graduated_count()

# conn.close()

# # Make labels clickable
# def make_clickable(label, command, x, y):
#     label_widget = tk.Label(stats_frame, text=label, font=("Arial", 10, "bold"), bg='white', cursor="hand2", fg='blue')
#     label_widget.place(x=x, y=y)
#     label_widget.bind("<Button-1>", lambda e: command())
#     return label_widget

# make_clickable(f"🟢 Total Patients\n{total_patients}", open_view_all_clients, 20, 20)
# todays_label = make_clickable(f"🔵 Today's Visits\n{today_visits}", open_todays_visits_list, 220, 20)
# pending_label = make_clickable(f"🟡 Pending VL\n{pending_vl}", open_pending_vl_list, 420, 20)
# make_clickable(f"🔴 Missed Appts\n{missed_appts}", check_appointment_reminders, 620, 20)
# grad_label = make_clickable(f"🎓 Graduated (≥25)\n{graduated}", open_graduation_alerts, 820, 20)

# # Add to menus
# patient_menu.add_command(label="Register New Patient", command=open_register_patient)
# patient_menu.add_command(label="View All Clients", command=open_view_all_clients)
# patient_menu.add_command(label="Search & Record Visit", command=open_search_and_visit)
# patient_menu.add_command(label="📤 Upload Client Excel", command=upload_client_excel)
# patient_menu.add_command(label="📋 View Patient History", command=open_view_patient_history)
# patient_menu.add_command(label="✏️ Edit Patient", command=open_edit_patient)
# patient_menu.add_command(label="🔧 Fix All Genders", command=open_fix_genders)

# vl_menu.add_command(label="Enter VL Result", command=open_enter_vl_result)

# appt_menu.add_command(label="Schedule Appointment", command=open_schedule_appointment)
# appt_menu.add_command(label="View Reminders", command=check_appointment_reminders)

# export_menu.add_command(label="Export All Patients", command=export_all_patients)
# export_menu.add_command(label="Export Patient History", command=export_patient_history)
# export_menu.add_command(label="Export Monthly Report", command=export_monthly_summary)

# # === COPYRIGHT FOOTER ===
# copyright_frame = tk.Frame(root, bg='#f0f4f8', relief="flat", bd=0)
# copyright_frame.pack(side=tk.BOTTOM, fill=tk.X)
# tk.Label(copyright_frame, text="© 2026 OTZ Clinic Management System. All rights reserved.", 
#          font=("Arial", 9), bg='#f0f4f8', fg='gray').pack(pady=5)

# # Run app
# if __name__ == "__main__":
#     update_all_ages()
#     fix_all_genders()
#     show_recent_visits()  # Show recent visits on startup
#     root.mainloop()




# gui.py - OTZ Clinic Management System (Final Corrected - Safe Version)
import sqlite3
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime
import csv
try:
    from tkcalendar import DateEntry
except ImportError:
    pass
try:
    import pandas as pd
except ImportError:
    pass

# --- Paths ---
DB_PATH = "clinic_tracking_system/database/clinic_data.db"
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# --- Helper: Connect to DB ---
def get_connection():
    return sqlite3.connect(DB_PATH)

# --- Initialize Database ---
def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("ALTER TABLE patients ADD COLUMN date_of_birth TEXT")
        print("✅ Added 'date_of_birth' column.")
    except sqlite3.OperationalError:
        print("🟢 Column 'date_of_birth' already exists.")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            clinic_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            registration_date TEXT NOT NULL,
            date_of_birth TEXT,
            status TEXT DEFAULT 'Active'
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS visits (
            visit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            visit_date TEXT NOT NULL,
            purpose_drug_only BOOLEAN,
            purpose_drugs_test BOOLEAN,
            purpose_complaint BOOLEAN,
            vl_test_ordered BOOLEAN,
            vl_value INTEGER,
            vl_status TEXT,
            notes TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            appt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            appt_date TEXT NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'Scheduled',
            FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
        )
    """)
    conn.commit()
    conn.close()

init_db()

# --- Function: Calculate Age from DOB ---
def calculate_age(dob_str):
    """Calculate age from DD-MM-YYYY string"""
    try:
        day, month, year = map(int, dob_str.split('-'))
        birth = datetime(year, month, day)
        today = datetime.now()
        return today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
    except:
        return None

# --- Update All Ages on Startup ---
def update_all_ages():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT patient_id, date_of_birth FROM patients WHERE date_of_birth IS NOT NULL")
    rows = cursor.fetchall()
    updated = 0
    for pid, dob in rows:
        new_age = calculate_age(dob)
        if new_age is not None:
            cursor.execute("UPDATE patients SET age = ? WHERE patient_id = ?", (new_age, pid))
            updated += 1
    conn.commit()
    conn.close()
    print(f"✅ Updated ages for {updated} patients")

# --- Fix All Genders: Convert "F" → "Female", "M" → "Male" ---
def fix_all_genders():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE patients SET gender = 'Male' WHERE gender = 'M'")
    cursor.execute("UPDATE patients SET gender = 'Female' WHERE gender = 'F'")
    conn.commit()
    conn.close()
    messagebox.showinfo("Success", "✅ All 'M' and 'F' converted to 'Male' and 'Female'")
    show_charts()  # Refresh dashboard immediately

# --- Get Graduated Count ---
def get_graduated_count():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM patients WHERE age >= 25 AND clinic_number LIKE 'MHP-%'")
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

# === MAIN WINDOW ===
root = tk.Tk()
root.title("🏥 OTZ Clinic Management System")
root.geometry("1300x750")
root.configure(bg='#f0f4f8')

# Header
header = tk.Label(root, text="OTZ CLINIC MANAGEMENT SYSTEM", 
                  font=("Arial", 18, "bold"), bg="#003366", fg="white")
header.pack(fill=tk.X, ipady=10)

subheader = tk.Label(root, text="Patient Tracking • Viral Load • Graduation Alerts",
                     font=("Arial", 10), bg="#003366", fg="lightgray")
subheader.pack(fill=tk.X)

# Today's Date
today_str = datetime.now().strftime("%d-%m-%Y")
date_label = tk.Label(root, text=f"📅 Today: {today_str}", 
                      font=("Arial", 10), bg='#f0f4f8', fg='gray')
date_label.pack(pady=5)

# === STATS FRAME ===
stats_frame = tk.Frame(root, bg='white', relief="solid", bd=1)
stats_frame.place(x=20, y=80, width=1260, height=100)

# We'll move stats setup to the end so all functions are defined first

# === CHARTS FRAME ===
charts_frame = tk.Frame(root, bg='white', relief="solid", bd=1)
charts_frame.place(x=20, y=190, width=1260, height=450)

# === RECENT VISITS PANEL ===
recent_frame = tk.Frame(root, bg='#ffffff', relief="solid", bd=1)
recent_frame.place(x=20, y=650, width=1260, height=80)

def show_recent_visits():
    # Clear recent frame
    for widget in recent_frame.winfo_children():
        widget.destroy()
    
    tk.Label(recent_frame, text="🔍 RECENT VISITS (Last 5)", font=("Arial", 10, "bold"), bg='#ffffff').pack(pady=5)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.name, p.age, p.phone, v.vl_value, v.vl_status, a.appt_date
        FROM visits v
        JOIN patients p ON v.patient_id = p.patient_id
        LEFT JOIN appointments a ON p.patient_id = a.patient_id AND a.status = 'Scheduled'
        ORDER BY v.visit_date DESC
        LIMIT 5
    """)
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        tk.Label(recent_frame, text="No recent visits", font=("Arial", 9), bg='#ffffff', fg='gray').pack()
        return
    
    for row in rows:
        name, age, phone, vl_val, vl_stat, next_appt = row
        vl_text = f"{vl_val} ({vl_stat})" if vl_val is not None else "Pending"
        next_text = next_appt if next_appt else "None"
        
        line = f"{name} | Age: {age} | Phone: {phone} | VL: {vl_text} | Next Appt: {next_text}"
        tk.Label(recent_frame, text=line, font=("Arial", 9), bg='#ffffff', fg='black').pack(anchor='w', padx=10)

# === MENU BAR ===
menubar = tk.Menu(root)
root.config(menu=menubar)

dashboard_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="🏠 Dashboard", menu=dashboard_menu)
dashboard_menu.add_command(label="Refresh Charts", command=show_charts)
dashboard_menu.add_separator()
dashboard_menu.add_command(label="Exit", command=root.destroy)

patient_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="👥 Patients", menu=patient_menu)

vl_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="🧬 Viral Load", menu=vl_menu)

appt_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="📅 Appointments", menu=appt_menu)

export_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="📤 Export Data", menu=export_menu)

help_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="ℹ️ Help", menu=help_menu)
help_menu.add_command(label="About", 
    command=lambda: messagebox.showinfo("About", "OTZ Clinic Management System\nBuilt for safe, offline patient tracking"))

status_bar = tk.Label(root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W, bg='white', fg='gray')
status_bar.pack(side=tk.BOTTOM, fill=tk.X)

# === ALL FUNCTIONS BELOW ===

def open_register_patient():
    reg_window = tk.Toplevel(root)
    reg_window.title("➕ Register New Patient")
    reg_window.geometry("550x450")
    reg_window.configure(bg='#f8f9fa')
    reg_window.grab_set()
    tk.Label(reg_window, text="Register New Patient", font=("Arial", 14, "bold"),
             bg='#f8f9fa', fg="#003366").pack(pady=10)
    tk.Label(reg_window, text="Clinic Number (e.g., MH-24-0009 or MHP-24-0008)",
             bg='#f8f9fa').pack(pady=5)
    hno_entry = tk.Entry(reg_window, width=30, font=("Arial", 10))
    hno_entry.pack()
    tk.Label(reg_window, text="Full Name", bg='#f8f9fa').pack(pady=5)
    name_entry = tk.Entry(reg_window, width=30, font=("Arial", 10))
    name_entry.pack()
    tk.Label(reg_window, text="Date of Birth", bg='#f8f9fa').pack(pady=5)
    dob_entry = DateEntry(reg_window, width=27, background='darkblue',
                          foreground='white', borderwidth=2, font=("Arial", 10),
                          date_pattern='dd-mm-yyyy')
    dob_entry.pack(pady=5)
    tk.Label(reg_window, text="Gender", bg='#f8f9fa').pack(pady=5)
    gender_var = tk.StringVar(value="Male")
    tk.Radiobutton(reg_window, text="Male", variable=gender_var, value="Male",
                   bg='#f8f9fa').pack()
    tk.Radiobutton(reg_window, text="Female", variable=gender_var, value="Female",
                   bg='#f8f9fa').pack()
    tk.Radiobutton(reg_window, text="Other", variable=gender_var, value="Other",
                   bg='#f8f9fa').pack()
    tk.Label(reg_window, text="Phone", bg='#f8f9fa').pack(pady=5)
    phone_entry = tk.Entry(reg_window, width=30, font=("Arial", 10))
    phone_entry.pack()
    def save_patient():
        hno = hno_entry.get().strip()
        name = name_entry.get().strip()
        dob = dob_entry.get()  # e.g., "15-03-2008"
        gender = gender_var.get()
        phone = phone_entry.get().strip()
        reg_date = datetime.now().strftime("%d-%m-%Y")
        if not hno or not name:
            messagebox.showerror("Error", "Clinic Number and Name are required.")
            return
        age = calculate_age(dob)
        if age is None:
            messagebox.showerror("Error", "Invalid Date of Birth.")
            return
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO patients (clinic_number, name, age, gender, phone, registration_date, date_of_birth)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (hno, name, age, gender, phone, reg_date, dob))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", f"✅ Patient '{name}' registered! Age: {age}")
            reg_window.destroy()
            show_charts()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", f"Clinic number '{hno}' already exists.")
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {e}")
    tk.Button(reg_window, text="💾 Save Patient", font=("Arial", 10, "bold"),
              bg="#28a745", fg="white", command=save_patient).pack(pady=20)
    tk.Button(reg_window, text="Cancel", font=("Arial", 10),
              command=reg_window.destroy).pack()

def open_search_and_visit():
    search_window = tk.Toplevel(root)
    search_window.title("🔍 Search Patient & Record Visit")
    search_window.geometry("700x600")
    search_window.configure(bg='#f8f9fa')
    search_window.grab_set()
    tk.Label(search_window, text="Search Patient", font=("Arial", 14, "bold"),
             bg='#f8f9fa', fg="#003366").pack(pady=10)
    tk.Label(search_window, text="Enter Name or Clinic Number:", bg='#f8f9fa').pack(pady=5)
    search_entry = tk.Entry(search_window, width=40, font=("Arial", 10))
    search_entry.pack()
    result_listbox = tk.Listbox(search_window, width=80, height=10, font=("Arial", 10))
    result_listbox.pack(pady=10)
    search_results = []
    def perform_search():
        query = search_entry.get().strip()
        if not query:
            messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
            return
        result_listbox.delete(0, tk.END)
        nonlocal search_results
        search_results.clear()
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if '-' in query:
                cursor.execute("""
                    SELECT patient_id, clinic_number, name, age, gender, phone, registration_date
                    FROM patients WHERE clinic_number = ?
                """, (query,))
            else:
                cursor.execute("""
                    SELECT patient_id, clinic_number, name, age, gender, phone, registration_date
                    FROM patients WHERE LOWER(name) LIKE ?
                """, (f"%{query.lower()}%",))
            results = cursor.fetchall()
            updated_results = []
            for row in results:
                patient_id = row[0]
                cursor.execute("""
                    SELECT appt_date FROM appointments 
                    WHERE patient_id = ? AND status = 'Scheduled' 
                    ORDER BY appt_date ASC LIMIT 1
                """, (patient_id,))
                appt_row = cursor.fetchone()
                next_appt = appt_row[0] if appt_row else "None"
                updated_results.append(row + (next_appt,))
            conn.close()
            if not updated_results:
                result_listbox.insert(tk.END, "No patients found.")
            else:
                for row in updated_results:
                    next_appt = row[7]
                    display_text = f"{row[1]} | {row[2]} | {row[3]} | {row[4]}"
                    if next_appt != "None":
                        display_text += f" | 📅 Next: {next_appt}"
                    result_listbox.insert(tk.END, display_text)
                search_results.extend(updated_results)
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {e}")
    tk.Button(search_window, text="🔍 Search", command=perform_search,
              bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
    def start_visit():
        selection = result_listbox.curselection()
        if not selection:
            messagebox.showwarning("Selection", "Please select a patient from the list.")
            return
        selected_row = search_results[selection[0]]
        patient_id = selected_row[0]
        name = selected_row[2]
        visit_window = tk.Toplevel(search_window)
        visit_window.title(f"Record Visit: {name}")
        visit_window.geometry("500x400")
        visit_window.configure(bg='white')
        visit_window.grab_set()
        tk.Label(visit_window, text=f"Record Visit for {name}",
                 font=("Arial", 12, "bold"), bg='white').pack(pady=10)
        tk.Label(visit_window, text="Visit Date:", bg='white', font=("Arial", 10)).pack(pady=5)
        date_entry = DateEntry(visit_window, date_pattern='dd-mm-yyyy', font=("Arial", 10))
        date_entry.set_date(datetime.now())
        date_entry.pack(pady=5)
        tk.Label(visit_window, text="Purpose of Visit", bg='white', font=("Arial", 10, "bold")).pack(pady=5)
        purpose_var = tk.StringVar(value="drug_only")
        tk.Radiobutton(visit_window, text="💊 Drug Pickup Only", variable=purpose_var, value="drug_only",
                       bg='white').pack(anchor='w', padx=20)
        tk.Radiobutton(visit_window, text="💊+🧬 Drugs + Viral Load Test", variable=purpose_var, value="drugs_test",
                       bg='white').pack(anchor='w', padx=20)
        tk.Radiobutton(visit_window, text="⚠️ Complaint / Clinical Issue", variable=purpose_var, value="complaint",
                       bg='white').pack(anchor='w', padx=20)
        tk.Label(visit_window, text="Notes (optional)", bg='white').pack(pady=5)
        notes_entry = tk.Entry(visit_window, width=40)
        notes_entry.pack()
        def save_visit():
            purpose = purpose_var.get()
            drug_only = 1 if purpose == "drug_only" else 0
            drugs_test = 1 if purpose == "drugs_test" else 0
            complaint = 1 if purpose == "complaint" else 0
            vl_test_ordered = 1 if purpose == "drugs_test" else 0
            visit_date = date_entry.get()
            notes = notes_entry.get().strip()
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO visits 
                    (patient_id, visit_date, purpose_drug_only, purpose_drugs_test, 
                     purpose_complaint, vl_test_ordered, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (patient_id, visit_date, drug_only, drugs_test, complaint, vl_test_ordered, notes))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", f"✅ Visit recorded for {name}!")
                visit_window.destroy()
                search_window.destroy()
                show_charts()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save visit: {e}")
        tk.Button(visit_window, text="💾 Save Visit", bg="#28a745", fg="white",
                  font=("Arial", 10, "bold"), command=save_visit).pack(pady=20)
        tk.Button(visit_window, text="Cancel", command=visit_window.destroy).pack()
    tk.Button(search_window, text="➡️ Record Visit for Selected", command=start_visit,
              bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
    tk.Button(search_window, text="Close", command=search_window.destroy).pack(pady=10)

def open_view_all_clients():
    clients_window = tk.Toplevel(root)
    clients_window.title("📋 All Registered Patients")
    clients_window.geometry("1000x600")
    clients_window.configure(bg='white')
    clients_window.grab_set()
    tk.Label(clients_window, text="ALL REGISTERED PATIENTS", 
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
    columns = ("Clinic No.", "Name", "Age", "Gender", "Phone", "Reg Date", "Next Appt")
    tree = ttk.Treeview(clients_window, columns=columns, show="headings", height=25)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100, anchor="center")
    scrollbar = ttk.Scrollbar(clients_window, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    tree.pack(fill="both", expand=True, padx=20, pady=10)
    visited_today = set()
    today_str = datetime.now().strftime("%d-%m-%Y")
    conn_temp = get_connection()
    cursor_temp = conn_temp.cursor()
    cursor_temp.execute("""
        SELECT p.clinic_number FROM patients p
        JOIN visits v ON p.patient_id = v.patient_id
        WHERE v.visit_date = ?
    """, (today_str,))
    for row in cursor_temp.fetchall():
        visited_today.add(row[0])
    conn_temp.close()
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.clinic_number, p.name, p.age, p.gender, p.phone, p.registration_date,
                   MIN(a.appt_date) as next_appt
            FROM patients p
            LEFT JOIN appointments a ON p.patient_id = a.patient_id AND a.status = 'Scheduled'
            GROUP BY p.patient_id
            ORDER BY p.registration_date DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        for row in rows:
            next_appt = row[6] if len(row) > 6 and row[6] else "None"
            values = (row[0], row[1], row[2], row[3], row[4], row[5], next_appt)
            item = tree.insert("", "end", values=values)
            if row[0] in visited_today:
                tree.item(item, tags=('visited',))
                tree.tag_configure('visited', foreground='green')
        def on_tree_click(event):
            item = tree.identify('item', event.x, event.y)
            column = tree.identify_column(event.x)
            if column == "#7":  # Action column
                values = tree.item(item, "values")
                clinic_num = values[0]
                name = values[1]
                if clinic_num in visited_today:
                    messagebox.showinfo("Already Visited", f"✅ {name} has already visited today.")
                    return
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT patient_id FROM patients WHERE clinic_number = ?", (clinic_num,))
                result = cursor.fetchone()
                if result:
                    patient_id = result[0]
                    today = datetime.now().strftime("%d-%m-%Y")
                    cursor.execute("""
                        INSERT INTO visits (patient_id, visit_date, purpose_drug_only, notes)
                        VALUES (?, ?, 1, 'Quick visit mark')
                    """, (patient_id, today))
                    conn.commit()
                    conn.close()
                    visited_today.add(clinic_num)
                    new_values = (*values[:-1], "✅ Done")
                    tree.item(item, values=new_values)
                    tree.item(item, tags=('visited',))
                    tree.tag_configure('visited', foreground='green')
                    messagebox.showinfo("Visit", f"✅ {name} marked as visited today.")
                    show_charts()
        tree.bind("<ButtonRelease-1>", on_tree_click)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load patients: {e}")
    tk.Button(clients_window, text="Close", command=clients_window.destroy,
              bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

def open_enter_vl_result():
    try:
        from tkcalendar import DateEntry
    except ImportError:
        messagebox.showerror("Error", "Please install tkcalendar: pip install tkcalendar")
        return
    vl_window = tk.Toplevel(root)
    vl_window.title("🧬 Enter Viral Load Result")
    vl_window.geometry("800x600")
    vl_window.configure(bg='white')
    vl_window.grab_set()
    tk.Label(vl_window, text="Enter Viral Load Result (Lab Report)",
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
    tk.Label(vl_window, text="Search by Name or Enter Clinic Number:",
             bg='white').pack(pady=5)
    search_entry = tk.Entry(vl_window, width=40, font=("Arial", 10))
    search_entry.pack()
    result_listbox = tk.Listbox(vl_window, width=100, height=8, font=("Arial", 10))
    result_listbox.pack(pady=10)
    selected_patient_id = None
    selected_patient_name = ""
    def perform_search():
        nonlocal selected_patient_id, selected_patient_name
        query = search_entry.get().strip()
        if not query:
            messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
            return
        result_listbox.delete(0, tk.END)
        selected_patient_id = None
        selected_patient_name = ""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if '-' in query:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE clinic_number = ?
                """, (query,))
            else:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
                """, (f"%{query.lower()}%",))
            results = cursor.fetchall()
            conn.close()
            if not results:
                result_listbox.insert(tk.END, "No patient found.")
            else:
                for pid, name in results:
                    result_listbox.insert(tk.END, f"{name} ({pid})")
                selected_patient_id = results[0][0]
                selected_patient_name = results[0][1]
                def on_select(event):
                    nonlocal selected_patient_id, selected_patient_name
                    selection = result_listbox.curselection()
                    if selection:
                        idx = selection[0]
                        selected_patient_id = results[idx][0]
                        selected_patient_name = results[idx][1]
                result_listbox.bind("<<ListboxSelect>>", on_select)
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {e}")
    tk.Button(vl_window, text="🔍 Search", command=perform_search,
              bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
    def show_pending_tests():
        if not selected_patient_id:
            messagebox.showwarning("Selection", "Please search and select a patient first.")
            return
        tests_window = tk.Toplevel(vl_window)
        tests_window.title(f"Pending VL Results for {selected_patient_name}")
        tests_window.geometry("700x500")
        tests_window.configure(bg='white')
        tk.Label(tests_window, text=f"Pending VL Tests - {selected_patient_name}",
                 font=("Arial", 12, "bold"), bg='white').pack(pady=10)
        test_listbox = tk.Listbox(tests_window, width=80, height=10, font=("Arial", 10))
        test_listbox.pack(pady=10)
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT visit_id, visit_date
                FROM visits
                WHERE patient_id = ? AND vl_test_ordered = 1 AND vl_value IS NULL
                ORDER BY visit_date DESC
            """, (selected_patient_id,))
            pending_tests = cursor.fetchall()
            conn.close()
            if not pending_tests:
                test_listbox.insert(tk.END, "No pending VL tests found.")
            else:
                for vid, vdate in pending_tests:
                    test_listbox.insert(tk.END, f"ID: {vid} | Date: {vdate}")
            tk.Label(tests_window, text="Test Date Received:", bg='white').pack(pady=5)
            date_entry = DateEntry(tests_window, date_pattern='dd-mm-yyyy', font=("Arial", 10))
            date_entry.set_date(datetime.now())
            date_entry.pack()
            tk.Label(tests_window, text="Viral Load (copies/mL):", bg='white').pack(pady=5)
            vl_entry = tk.Entry(tests_window, width=20, font=("Arial", 10))
            vl_entry.pack()
            tk.Label(tests_window, text="Notes (optional):", bg='white').pack(pady=5)
            notes_entry = tk.Entry(tests_window, width=40)
            notes_entry.pack()
            def save_vl():
                try:
                    vl_value = int(vl_entry.get().strip())
                except:
                    messagebox.showerror("Invalid", "Please enter a valid number.")
                    return
                visit_selection = test_listbox.curselection()
                if not visit_selection:
                    messagebox.showwarning("Select", "Please select a test from the list.")
                    return
                line_text = test_listbox.get(visit_selection[0])
                try:
                    visit_id = int(line_text.split("|")[0].split(":")[1].strip())
                except:
                    messagebox.showerror("Error", "Could not parse visit ID.")
                    return
                notes = notes_entry.get().strip()
                vl_status = "Suppressed" if vl_value < 50 else "Not Suppressed"
                test_date = date_entry.get()
                try:
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE visits SET vl_value = ?, vl_status = ?, notes = ?, visit_date = ?
                        WHERE visit_id = ?
                    """, (vl_value, vl_status, notes, test_date, visit_id))
                    conn.commit()
                    conn.close()
                    messagebox.showinfo("Success", f"✅ VL Result saved: {vl_value} ({vl_status})")
                    tests_window.destroy()
                    vl_window.destroy()
                    show_charts()
                except Exception as e:
                    messagebox.showerror("Error", f"Save failed: {e}")
            tk.Button(tests_window, text="💾 Save VL Result", bg="#28a745", fg="white",
                      font=("Arial", 10, "bold"), command=save_vl).pack(pady=20)
            tk.Button(tests_window, text="Close", command=tests_window.destroy).pack()
        except Exception as e:
            messagebox.showerror("Error", f"Load failed: {e}")
    tk.Button(vl_window, text="➡️ Enter VL Result for Selected", command=show_pending_tests,
              bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
    tk.Button(vl_window, text="Close", command=vl_window.destroy).pack(pady=10)

def open_schedule_appointment():
    schedule_window = tk.Toplevel(root)
    schedule_window.title("📅 Schedule Appointment")
    schedule_window.geometry("600x400")
    schedule_window.configure(bg='white')
    schedule_window.grab_set()
    tk.Label(schedule_window, text="Schedule Next Appointment",
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
    tk.Label(schedule_window, text="Enter Clinic Number or Search by Name:",
             bg='white').pack(pady=5)
    search_entry = tk.Entry(schedule_window, width=40, font=("Arial", 10))
    search_entry.pack()
    result_listbox = tk.Listbox(schedule_window, width=80, height=8, font=("Arial", 10))
    result_listbox.pack(pady=10)
    selected_patient_id = None
    selected_name = ""
    def perform_search():
        nonlocal selected_patient_id, selected_name
        query = search_entry.get().strip()
        if not query:
            messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
            return
        result_listbox.delete(0, tk.END)
        selected_patient_id = None
        selected_name = ""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if '-' in query:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE clinic_number = ?
                """, (query,))
            else:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
                """, (f"%{query.lower()}%",))
            results = cursor.fetchall()
            conn.close()
            if not results:
                result_listbox.insert(tk.END, "No patient found.")
            else:
                for pid, name in results:
                    result_listbox.insert(tk.END, f"{name} ({pid})")
                selected_patient_id = results[0][0]
                selected_name = results[0][1]
                def on_select(event):
                    nonlocal selected_patient_id, selected_name
                    selection = result_listbox.curselection()
                    if selection:
                        idx = selection[0]
                        selected_patient_id = results[idx][0]
                        selected_name = results[idx][1]
                result_listbox.bind("<<ListboxSelect>>", on_select)
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {e}")
    tk.Button(schedule_window, text="🔍 Search", command=perform_search,
              bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
    tk.Label(schedule_window, text="Appointment Date (DD-MM-YYYY):", bg='white').pack(pady=5)
    date_entry = DateEntry(schedule_window, date_pattern='dd-mm-yyyy', font=("Arial", 10))
    date_entry.set_date(datetime.now())
    date_entry.pack()
    tk.Label(schedule_window, text="Reason (e.g., Follow-up, VL Test):", bg='white').pack(pady=5)
    reason_entry = tk.Entry(schedule_window, width=40, font=("Arial", 10))
    reason_entry.pack()
    def save_appointment():
        if not selected_patient_id:
            messagebox.showwarning("Selection", "Please select a patient first.")
            return
        appt_date = date_entry.get()
        reason = reason_entry.get().strip()
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO appointments (patient_id, appt_date, reason)
                VALUES (?, ?, ?)
            """, (selected_patient_id, appt_date, reason))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", f"✅ Appointment scheduled for {selected_name} on {appt_date}")
            schedule_window.destroy()
            show_charts()
        except Exception as e:
            messagebox.showerror("Error", f"Save failed: {e}")
    tk.Button(schedule_window, text="💾 Save Appointment", bg="#28a745", fg="white",
              font=("Arial", 10, "bold"), command=save_appointment).pack(pady=20)
    tk.Button(schedule_window, text="Close", command=schedule_window.destroy).pack(pady=5)

def check_appointment_reminders():
    reminder_window = tk.Toplevel(root)
    reminder_window.title("🔔 Appointment Reminders")
    reminder_window.geometry("800x500")
    reminder_window.configure(bg='white')
    reminder_window.grab_set()
    tk.Label(reminder_window, text="APPOINTMENT REMINDER SYSTEM",
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
    today = datetime.now()
    today_str = today.strftime("%d-%m-%Y")
    tk.Label(reminder_window, text=f"TODAY: {today_str}", 
             font=("Arial", 10, "bold"), bg='white', fg='blue').pack(pady=5)
    reminder_listbox = tk.Listbox(reminder_window, width=100, height=20, font=("Arial", 10))
    reminder_listbox.pack(pady=10, padx=20)
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.clinic_number, p.name, a.appt_date, a.reason
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            WHERE a.status = 'Scheduled'
            ORDER BY a.appt_date
        """)
        rows = cursor.fetchall()
        conn.close()
        has_alerts = False
        for hno, name, appt_str, reason in rows:
            try:
                appt_date = datetime.strptime(appt_str, "%d-%m-%Y")
                days_diff = (appt_date - today).days
                if days_diff == 21:
                    msg = f"📅 3 WEEKS: {hno} | {name} | {appt_str} | {reason}"
                    reminder_listbox.insert(tk.END, msg)
                    reminder_listbox.itemconfig(tk.END, {'fg': 'orange'})
                    has_alerts = True
                elif days_diff == 14:
                    msg = f"📅 2 WEEKS: {hno} | {name} | {appt_str} | {reason}"
                    reminder_listbox.insert(tk.END, msg)
                    reminder_listbox.itemconfig(tk.END, {'fg': 'red'})
                    has_alerts = True
                elif days_diff == 7:
                    msg = f"📅 1 WEEK: {hno} | {name} | {appt_str} | {reason}"
                    reminder_listbox.insert(tk.END, msg)
                    reminder_listbox.itemconfig(tk.END, {'fg': 'purple'})
                    has_alerts = True
                elif days_diff == 3:
                    msg = f"📅 3 DAYS: {hno} | {name} | {appt_str} | {reason}"
                    reminder_listbox.insert(tk.END, msg)
                    reminder_listbox.itemconfig(tk.END, {'fg': 'blue'})
                    has_alerts = True
                elif days_diff < 0:
                    msg = f"❌ MISSED: {hno} | {name} | Was due on {appt_str}"
                    reminder_listbox.insert(tk.END, msg)
                    reminder_listbox.itemconfig(tk.END, {'fg': 'red'})
                    has_alerts = True
            except:
                continue
        if not has_alerts:
            reminder_listbox.insert(tk.END, "🟢 No upcoming or missed appointments.")
            reminder_listbox.itemconfig(tk.END, {'fg': 'green'})
    except Exception as e:
        reminder_listbox.insert(tk.END, f"❌ Error loading appointments: {e}")
        reminder_listbox.itemconfig(tk.END, {'fg': 'red'})
    tk.Button(reminder_window, text="Close", command=reminder_window.destroy,
              bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

def export_all_patients():
    filename = f"all_patients_{datetime.now().strftime('%d-%m-%Y_%H%M')}.csv"
    filepath = os.path.join("clinic_tracking_system/data_exports", filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT clinic_number, name, age, gender, phone, registration_date FROM patients ORDER BY registration_date DESC")
        rows = cursor.fetchall()
        conn.close()
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Clinic Number", "Name", "Age", "Gender", "Phone", "Registration Date"])
            writer.writerows(rows)
        messagebox.showinfo("Success", f"✅ All patients exported to:\n{filepath}")
    except Exception as e:
        messagebox.showerror("Error", f"Export failed: {e}")

def export_patient_history():
    search_window = tk.Toplevel(root)
    search_window.title("🔍 Select Patient for Export")
    search_window.geometry("600x400")
    search_window.configure(bg='white')
    search_window.grab_set()
    tk.Label(search_window, text="Search Patient for History Export",
             font=("Arial", 12, "bold"), bg='white').pack(pady=10)
    tk.Label(search_window, text="Enter Clinic Number or Name:", bg='white').pack(pady=5)
    search_entry = tk.Entry(search_window, width=40, font=("Arial", 10))
    search_entry.pack()
    result_listbox = tk.Listbox(search_window, width=70, height=8, font=("Arial", 10))
    result_listbox.pack(pady=10)
    selected_patient_id = None
    selected_name = ""
    def perform_search():
        nonlocal selected_patient_id, selected_name
        query = search_entry.get().strip()
        if not query:
            messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
            return
        result_listbox.delete(0, tk.END)
        selected_patient_id = None
        selected_name = ""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if '-' in query:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE clinic_number = ?
                """, (query,))
            else:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
                """, (f"%{query.lower()}%",))
            results = cursor.fetchall()
            conn.close()
            if not results:
                result_listbox.insert(tk.END, "No patient found.")
            else:
                for pid, name in results:
                    result_listbox.insert(tk.END, f"{name} ({pid})")
                selected_patient_id = results[0][0]
                selected_name = results[0][1]
                def on_select(event):
                    nonlocal selected_patient_id, selected_name
                    selection = result_listbox.curselection()
                    if selection:
                        idx = selection[0]
                        selected_patient_id = results[idx][0]
                        selected_name = results[idx][1]
                result_listbox.bind("<<ListboxSelect>>", on_select)
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {e}")
    tk.Button(search_window, text="🔍 Search", command=perform_search,
              bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
    def do_export():
        if not selected_patient_id:
            messagebox.showwarning("Selection", "Please select a patient first.")
            return
        filename = f"history_{selected_name.replace(' ', '_')}_{datetime.now().strftime('%d-%m-%Y_%H%M')}.csv"
        filepath = os.path.join("clinic_tracking_system/data_exports", filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT visit_date, purpose_drug_only, purpose_drugs_test, purpose_complaint,
                       vl_value, vl_status, notes
                FROM visits
                WHERE patient_id = ?
                ORDER BY visit_date DESC
            """, (selected_patient_id,))
            visits = cursor.fetchall()
            conn.close()
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([f"Patient History: {selected_name}"])
                writer.writerow(["Visit Date", "Purpose", "VL Value", "Status", "Notes"])
                for row in visits:
                    vdate, drug_only, drugs_test, complaint, vl_val, vl_stat, note = row
                    if drug_only:
                        purpose = "Drug Pickup Only"
                    elif drugs_test:
                        purpose = "Drugs + Test"
                    elif complaint:
                        purpose = "Complaint"
                    else:
                        purpose = "Follow-up"
                    writer.writerow([
                        vdate,
                        purpose,
                        vl_val if vl_val is not None else "",
                        vl_stat if vl_stat else "",
                        note or ""
                    ])
            messagebox.showinfo("Success", f"✅ Patient history exported to:\n{filepath}")
            search_window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")
    tk.Button(search_window, text="📤 Export Selected Patient's History",
              bg="#28a745", fg="white", font=("Arial", 10, "bold"),
              command=do_export).pack(pady=10)
    tk.Button(search_window, text="Close", command=search_window.destroy).pack(pady=10)

def export_monthly_summary():
    select_window = tk.Toplevel(root)
    select_window.title("📅 Select Month & Year")
    select_window.geometry("400x300")
    select_window.configure(bg='white')
    select_window.grab_set()

    tk.Label(select_window, text="EXPORT MONTHLY REPORT",
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)

    tk.Label(select_window, text="Select Month:", bg='white', font=("Arial", 10)).pack(pady=5)
    month_var = tk.StringVar(value=datetime.now().strftime("%B"))
    month_dropdown = ttk.Combobox(select_window, textvariable=month_var, state="readonly", font=("Arial", 10))
    month_dropdown['values'] = (
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    )
    month_dropdown.pack(pady=5)

    tk.Label(select_window, text="Select Year:", bg='white', font=("Arial", 10)).pack(pady=5)
    current_year = datetime.now().year
    years = [str(y) for y in range(current_year - 5, current_year + 2)]
    year_var = tk.StringVar(value=str(current_year))
    year_dropdown = ttk.Combobox(select_window, textvariable=year_var, values=years, state="readonly", font=("Arial", 10))
    year_dropdown.pack(pady=5)

    def generate_report():
        selected_month_name = month_var.get()
        selected_year = year_var.get()

        try:
            selected_month_num = datetime.strptime(selected_month_name, "%B").month
            current_month_str = f"{selected_month_num:02d}-{selected_year}"
            report_month_str = f"{selected_month_name}_{selected_year}"

            filename = f"monthly_report_{report_month_str}.csv"
            filepath = os.path.join("clinic_tracking_system/data_exports", filename)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT COUNT(DISTINCT patient_id) 
                FROM visits 
                WHERE visit_date LIKE ?
            """, (f"%-{current_month_str}",))
            total_visited = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*) 
                FROM visits 
                WHERE visit_date LIKE ? AND purpose_drug_only = 1
            """, (f"%-{current_month_str}",))
            drug_only = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*) 
                FROM visits 
                WHERE visit_date LIKE ? AND purpose_drugs_test = 1
            """, (f"%-{current_month_str}",))
            drugs_test = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*) 
                FROM appointments 
                WHERE appt_date LIKE ? AND status = 'Scheduled'
            """, (f"%-{current_month_str}",))
            expected = cursor.fetchone()[0]

            cursor.execute("""
                SELECT 
                    COUNT(CASE WHEN vl_status = 'Suppressed' THEN 1 END),
                    COUNT(*) 
                FROM visits WHERE vl_value IS NOT NULL
            """)
            suppressed, total_with_results = cursor.fetchone()
            suppression_rate = (suppressed / total_with_results * 100) if total_with_results > 0 else 0

            age_groups = [
                ("1 - 4", 1, 4),
                ("5 - 9", 5, 9),
                ("10 - 14", 10, 14),
                ("15 - 19", 15, 19),
                ("20 - 25", 20, 25)
            ]
            vl_test_counts = []
            for label, low, high in age_groups:
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM visits v
                    JOIN patients p ON v.patient_id = p.patient_id
                    WHERE v.visit_date LIKE ?
                    AND p.age BETWEEN ? AND ?
                    AND (v.vl_test_ordered = 1 OR v.vl_value IS NOT NULL)
                """, (f"%-{current_month_str}", low, high))
                count = cursor.fetchone()[0]
                vl_test_counts.append((label, count))

            conn.close()

            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Monthly Clinic Report", report_month_str.replace('_', ' ')])
                writer.writerow([])
                writer.writerow(["Metric", "Value"])
                writer.writerow(["Total Clients Visited", total_visited])
                writer.writerow(["Drug-Only Pickups", drug_only])
                writer.writerow(["Drugs + VL Test", drugs_test])
                writer.writerow(["Expected Visitors", expected])
                writer.writerow(["Actual Visitors", total_visited])
                writer.writerow(["Missed Appointments", max(0, expected - total_visited)])
                writer.writerow([])
                writer.writerow(["Viral Load Results"])
                writer.writerow(["Patients with Results", total_with_results])
                writer.writerow(["Suppressed (<50)", suppressed])
                writer.writerow(["Not Suppressed (≥50)", total_with_results - suppressed])
                writer.writerow(["Suppression Rate (%)", f"{suppression_rate:.1f}%"])
                
                writer.writerow([])
                writer.writerow(["Viral Load Tests by Age Group", ""])
                writer.writerow(["Age Group", "Number Tested"])
                for label, count in vl_test_counts:
                    writer.writerow([f"{label} years", count])

            messagebox.showinfo("Success", f"✅ Monthly report exported to:\n{filepath}")
            select_window.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")

    tk.Button(select_window, text="Generate Report", bg="#28a745", fg="white",
              font=("Arial", 10, "bold"), command=generate_report).pack(pady=20)
    tk.Button(select_window, text="Cancel", command=select_window.destroy,
              bg="red", fg="white", font=("Arial", 10)).pack(pady=5)

def upload_client_excel():
    file_path = filedialog.askopenfilename(
        title="Select Client Excel File",
        filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
    )
    if not file_path:
        return
    try:
        df = pd.read_excel(file_path)
        if 'Client_No.' not in df.columns:
            messagebox.showerror("Error", "Missing required column: Client_No.")
            return
        if 'Last name' not in df.columns or 'First Name' not in df.columns:
            messagebox.showerror("Error", "Missing name columns: Last name or First Name")
            return
        if 'Age' not in df.columns:
            messagebox.showerror("Error", "Missing required column: Age")
            return
        conn = get_connection()
        cursor = conn.cursor()
        added_count = 0
        skipped_count = 0
        for _, row in df.iterrows():
            clinic_num = str(row['Client_No.']).strip()
            first_name = str(row['First Name']).strip()
            last_name = str(row['Last name']).strip()
            name = f"{first_name} {last_name}"
            try:
                age = int(row['Age'])
            except:
                continue
            phone = str(row.get('Phone number', '')).strip()
            gender = "Other"
            reg_date = datetime.now().strftime("%d-%m-%Y")
            if not clinic_num or not name:
                continue
            cursor.execute("SELECT patient_id FROM patients WHERE clinic_number = ?", (clinic_num,))
            if cursor.fetchone():
                skipped_count += 1
                continue
            cursor.execute("""
                INSERT INTO patients (clinic_number, name, age, gender, phone, registration_date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (clinic_num, name, age, gender, phone, reg_date))
            added_count += 1
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", f"✅ Added {added_count} patients.\n⏭️ Skipped {skipped_count} (already in system)")
        show_charts()
    except Exception as e:
        messagebox.showerror("Upload Failed", f"Could not read Excel file:\n{e}")

def open_view_patient_history():
    history_window = tk.Toplevel(root)
    history_window.title("📋 Patient Visit History")
    history_window.geometry("900x600")
    history_window.configure(bg='white')
    history_window.grab_set()
    tk.Label(history_window, text="VIEW PATIENT HISTORY", 
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
    tk.Label(history_window, text="Enter Clinic Number or Search by Name:", 
             bg='white').pack(pady=5)
    search_entry = tk.Entry(history_window, width=40, font=("Arial", 10))
    search_entry.pack()
    result_listbox = tk.Listbox(history_window, width=80, height=8, font=("Arial", 10))
    result_listbox.pack(pady=10)
    selected_patient_id = None
    selected_name = ""
    def perform_search():
        nonlocal selected_patient_id, selected_name
        query = search_entry.get().strip()
        if not query:
            messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
            return
        result_listbox.delete(0, tk.END)
        selected_patient_id = None
        selected_name = ""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if '-' in query:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE clinic_number = ?
                """, (query,))
            else:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
                """, (f"%{query.lower()}%",))
            results = cursor.fetchall()
            conn.close()
            if not results:
                result_listbox.insert(tk.END, "No patient found.")
            else:
                for pid, name in results:
                    result_listbox.insert(tk.END, f"{name} ({pid})")
                selected_patient_id = results[0][0]
                selected_name = results[0][1]
                def on_select(event):
                    nonlocal selected_patient_id, selected_name
                    selection = result_listbox.curselection()
                    if selection:
                        idx = selection[0]
                        selected_patient_id = results[idx][0]
                        selected_name = results[idx][1]
                result_listbox.bind("<<ListboxSelect>>", on_select)
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {e}")
    tk.Button(history_window, text="🔍 Search", command=perform_search,
              bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
    def show_history():
        if not selected_patient_id:
            messagebox.showwarning("Selection", "Please search and select a patient first.")
            return
        detail_window = tk.Toplevel(history_window)
        detail_window.title(f"History: {selected_name}")
        detail_window.geometry("900x500")
        detail_window.configure(bg='white')
        detail_window.grab_set()
        tk.Label(detail_window, text=f"PATIENT HISTORY: {selected_name}",
                 font=("Arial", 12, "bold"), bg='white', fg="#003366").pack(pady=10)
        # Fetch next appointment
        try:
            conn_appt = get_connection()
            cursor_appt = conn_appt.cursor()
            cursor_appt.execute("""
                SELECT appt_date, reason FROM appointments 
                WHERE patient_id = ? AND status = 'Scheduled'
                ORDER BY appt_date ASC LIMIT 1
            """, (selected_patient_id,))
            appt_row = cursor_appt.fetchone()
            conn_appt.close()
            if appt_row:
                next_date, reason = appt_row
                tk.Label(detail_window, text=f"📅 Next Appointment: {next_date} | Reason: {reason}",
                         font=("Arial", 10), bg='white', fg='blue').pack(pady=5)
            else:
                tk.Label(detail_window, text="📅 Next Appointment: None Scheduled",
                         font=("Arial", 10), bg='white', fg='gray').pack(pady=5)
        except Exception as e:
            tk.Label(detail_window, text="📅 Next Appointment: Error loading",
                     font=("Arial", 10), bg='white', fg='red').pack(pady=5)
        columns = ("Visit Date", "Purpose", "VL Value", "Status", "Notes")
        tree = ttk.Treeview(detail_window, columns=columns, show="headings", height=15)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")
        scrollbar = ttk.Scrollbar(detail_window, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True, padx=20, pady=10)
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT visit_date, purpose_drug_only, purpose_drugs_test, purpose_complaint,
                       vl_value, vl_status, notes
                FROM visits
                WHERE patient_id = ?
                ORDER BY visit_date DESC
            """, (selected_patient_id,))
            rows = cursor.fetchall()
            conn.close()
            for row in rows:
                vdate, drug_only, drugs_test, complaint, vl_val, vl_stat, note = row
                if drug_only:
                    purpose = "💊 Drug Pickup"
                elif drugs_test:
                    purpose = "💊+🧬 Drugs + Test"
                elif complaint:
                    purpose = "⚠️ Complaint"
                else:
                    purpose = "🔁 Follow-up"
                if vl_val is not None:
                    color = "✅" if vl_val < 50 else "❌"
                    vl_text = f"{color} {vl_val}"
                else:
                    vl_text = "🟡 Pending"
                tree.insert("", "end", values=(vdate, purpose, vl_val or "", vl_text, note or ""))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load history: {e}")
        tk.Button(detail_window, text="Close", command=detail_window.destroy,
                  bg="red", fg="white", font=("Arial", 10)).pack(pady=10)
    tk.Button(history_window, text="➡️ View Selected Patient's History",
              bg="#28a745", fg="white", font=("Arial", 10, "bold"),
              command=show_history).pack(pady=10)
    tk.Button(history_window, text="Close", command=history_window.destroy,
              bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# === EDIT PATIENT FUNCTION ===
def open_edit_patient():
    edit_window = tk.Toplevel(root)
    edit_window.title("✏️ Edit Patient Details")
    edit_window.geometry("600x400")
    edit_window.configure(bg='white')
    edit_window.grab_set()
    tk.Label(edit_window, text="Edit Patient Details",
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
    tk.Label(edit_window, text="Enter Clinic Number or Search by Name:",
             bg='white').pack(pady=5)
    search_entry = tk.Entry(edit_window, width=40, font=("Arial", 10))
    search_entry.pack()
    result_listbox = tk.Listbox(edit_window, width=80, height=8, font=("Arial", 10))
    result_listbox.pack(pady=10)
    selected_patient_id = None
    selected_name = ""
    def perform_search():
        nonlocal selected_patient_id, selected_name
        query = search_entry.get().strip()
        if not query:
            messagebox.showwarning("Input Required", "Please enter a name or clinic number.")
            return
        result_listbox.delete(0, tk.END)
        selected_patient_id = None
        selected_name = ""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if '-' in query:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE clinic_number = ?
                """, (query,))
            else:
                cursor.execute("""
                    SELECT patient_id, name FROM patients WHERE LOWER(name) LIKE ?
                """, (f"%{query.lower()}%",))
            results = cursor.fetchall()
            conn.close()
            if not results:
                result_listbox.insert(tk.END, "No patient found.")
            else:
                for pid, name in results:
                    result_listbox.insert(tk.END, f"{name} ({pid})")
                selected_patient_id = results[0][0]
                selected_name = results[0][1]
                def on_select(event):
                    nonlocal selected_patient_id, selected_name
                    selection = result_listbox.curselection()
                    if selection:
                        idx = selection[0]
                        selected_patient_id = results[idx][0]
                        selected_name = results[idx][1]
                result_listbox.bind("<<ListboxSelect>>", on_select)
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {e}")
    tk.Button(edit_window, text="🔍 Search", command=perform_search,
              bg="#007ACC", fg="white", font=("Arial", 10)).pack(pady=5)
    def open_edit_form():
        if not selected_patient_id:
            messagebox.showwarning("Selection", "Please search and select a patient first.")
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name, phone, date_of_birth, gender FROM patients WHERE patient_id = ?
        """, (selected_patient_id,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            messagebox.showerror("Error", "Patient not found.")
            return
        name, phone, dob, gender = row
        form_window = tk.Toplevel(edit_window)
        form_window.title(f"✏️ Edit: {selected_name}")
        form_window.geometry("500x400")
        form_window.configure(bg='white')
        form_window.grab_set()
        tk.Label(form_window, text=f"Edit Details for {selected_name}",
                 font=("Arial", 12, "bold"), bg='white').pack(pady=10)
        tk.Label(form_window, text="Full Name", bg='white').pack(pady=5)
        name_entry = tk.Entry(form_window, width=30, font=("Arial", 10))
        name_entry.insert(0, name)
        name_entry.pack()
        tk.Label(form_window, text="Phone", bg='white').pack(pady=5)
        phone_entry = tk.Entry(form_window, width=30, font=("Arial", 10))
        phone_entry.insert(0, phone or "")
        phone_entry.pack()
        tk.Label(form_window, text="Date of Birth", bg='white').pack(pady=5)
        dob_entry = DateEntry(form_window, width=27, background='darkblue',
                              foreground='white', borderwidth=2, font=("Arial", 10),
                              date_pattern='dd-mm-yyyy')
        if dob:
            dob_entry.set_date(datetime.strptime(dob, "%d-%m-%Y"))
        dob_entry.pack(pady=5)
        # --- GENDER EDIT ---
        tk.Label(form_window, text="Gender (Fix M/F to Male/Female)", bg='white').pack(pady=5)
        gender_var = tk.StringVar(value=gender)
        gender_dropdown = ttk.Combobox(form_window, textvariable=gender_var, state="readonly", font=("Arial", 10))
        gender_dropdown['values'] = ("Male", "Female", "Other")
        gender_dropdown.current(0 if gender == "Male" else 1 if gender == "Female" else 2)
        gender_dropdown.pack()
        def save_edits():
            new_name = name_entry.get().strip()
            new_phone = phone_entry.get().strip()
            new_dob = dob_entry.get()
            if not new_name:
                messagebox.showerror("Error", "Name is required.")
                return
            new_age = calculate_age(new_dob)
            if new_age is None:
                messagebox.showerror("Error", "Invalid Date of Birth.")
                return
            new_gender = gender_var.get()
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE patients
                    SET name = ?, phone = ?, date_of_birth = ?, age = ?, gender = ?
                    WHERE patient_id = ?
                """, (new_name, new_phone, new_dob, new_age, new_gender, selected_patient_id))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "✅ Patient details updated!")
                form_window.destroy()
                edit_window.destroy()
                show_charts()
            except Exception as e:
                messagebox.showerror("Error", f"Update failed: {e}")
        tk.Button(form_window, text="💾 Save Changes", bg="#28a745", fg="white",
                  font=("Arial", 10, "bold"), command=save_edits).pack(pady=20)
        tk.Button(form_window, text="Cancel", command=form_window.destroy).pack()
    tk.Button(edit_window, text="➡️ Edit Selected Patient", command=open_edit_form,
              bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
    tk.Button(edit_window, text="Close", command=edit_window.destroy).pack(pady=10)

# === PENDING VL LIST FUNCTION ===
def open_pending_vl_list():
    pending_window = tk.Toplevel(root)
    pending_window.title("🧬 Pending Viral Load Results")
    pending_window.geometry("800x600")
    pending_window.configure(bg='white')
    pending_window.grab_set()
    tk.Label(pending_window, text="PENDING VIRAL LOAD RESULTS",
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
    result_listbox = tk.Listbox(pending_window, width=100, height=20, font=("Arial", 10))
    result_listbox.pack(pady=10, padx=20)
    selected_patient_id = None
    selected_patient_name = ""
    def load_pending_vl():
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.clinic_number, p.name, v.visit_date, v.visit_id
                FROM visits v
                JOIN patients p ON v.patient_id = p.patient_id
                WHERE v.vl_test_ordered = 1 AND v.vl_value IS NULL
                ORDER BY v.visit_date DESC
            """)
            rows = cursor.fetchall()
            conn.close()
            result_listbox.delete(0, tk.END)
            if not rows:
                result_listbox.insert(tk.END, "No pending VL tests found.")
            else:
                for row in rows:
                    clinic_num, name, visit_date, visit_id = row
                    result_listbox.insert(tk.END, f"{clinic_num} | {name} | {visit_date} (ID: {visit_id})")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load pending VL: {e}")
    load_pending_vl()
    def open_edit_form(event):
        selection = result_listbox.curselection()
        if not selection:
            return
        line_text = result_listbox.get(selection[0])
        parts = line_text.split(" | ")
        if len(parts) < 3:
            return
        clinic_num = parts[0]
        name = parts[1]
        visit_info = parts[2].split(" (ID: ")
        visit_date = visit_info[0]
        visit_id_str = visit_info[1].replace(")", "")
        try:
            visit_id = int(visit_id_str)
        except:
            messagebox.showerror("Error", "Could not parse visit ID.")
            return
        form_window = tk.Toplevel(pending_window)
        form_window.title(f"🧬 Enter VL Result for {name}")
        form_window.geometry("600x400")
        form_window.configure(bg='white')
        form_window.grab_set()
        tk.Label(form_window, text=f"Enter VL Result for {name}",
                 font=("Arial", 12, "bold"), bg='white').pack(pady=10)
        tk.Label(form_window, text=f"Visit Date: {visit_date}", bg='white', font=("Arial", 10)).pack(pady=5)
        tk.Label(form_window, text="Viral Load (copies/mL):", bg='white').pack(pady=5)
        vl_entry = tk.Entry(form_window, width=20, font=("Arial", 10))
        vl_entry.pack()
        tk.Label(form_window, text="Notes (optional):", bg='white').pack(pady=5)
        notes_entry = tk.Entry(form_window, width=40)
        notes_entry.pack()
        def save_vl():
            try:
                vl_value = int(vl_entry.get().strip())
            except:
                messagebox.showerror("Invalid", "Please enter a valid number.")
                return
            notes = notes_entry.get().strip()
            vl_status = "Suppressed" if vl_value < 50 else "Not Suppressed"
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE visits SET vl_value = ?, vl_status = ?, notes = ?
                    WHERE visit_id = ?
                """, (vl_value, vl_status, notes, visit_id))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", f"✅ VL Result saved: {vl_value} ({vl_status})")
                form_window.destroy()
                pending_window.destroy()
                show_charts()
            except Exception as e:
                messagebox.showerror("Error", f"Save failed: {e}")
        tk.Button(form_window, text="💾 Save VL Result", bg="#28a745", fg="white",
                  font=("Arial", 10, "bold"), command=save_vl).pack(pady=20)
        tk.Button(form_window, text="Cancel", command=form_window.destroy).pack()
    result_listbox.bind("<Double-Button-1>", open_edit_form)
    tk.Button(pending_window, text="Close", command=pending_window.destroy,
              bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# === GRADUATION ALERTS FUNCTION ===
def open_graduation_alerts():
    alerts_window = tk.Toplevel(root)
    alerts_window.title("🎓 Upcoming Graduations")
    alerts_window.geometry("800x600")
    alerts_window.configure(bg='white')
    alerts_window.grab_set()
    tk.Label(alerts_window, text="PATIENTS TURNING 25 NEXT MONTH",
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
    result_listbox = tk.Listbox(alerts_window, width=100, height=20, font=("Arial", 10))
    result_listbox.pack(pady=10, padx=20)
    today = datetime.now()
    next_month = today.month + 1 if today.month < 12 else 1
    next_year = today.year if today.month < 12 else today.year + 1
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT clinic_number, name, date_of_birth, age
            FROM patients
            WHERE date_of_birth IS NOT NULL AND status = 'Active'
            ORDER BY name
        """)
        rows = cursor.fetchall()
        conn.close()
        result_listbox.delete(0, tk.END)
        found = False
        for row in rows:
            clinic_num, name, dob, age = row
            if not dob:
                continue
            try:
                birth_day, birth_month, birth_year = map(int, dob.split('-'))
                turn_25_date = datetime(birth_year + 25, birth_month, birth_day)
                turn_25_month = turn_25_date.month
                turn_25_year = turn_25_date.year
                if turn_25_month == next_month and turn_25_year == next_year:
                    result_listbox.insert(tk.END, f"{clinic_num} | {name} | DOB: {dob} | Age: {age}")
                    found = True
            except:
                continue
        if not found:
            result_listbox.insert(tk.END, "🟢 No patients turning 25 next month.")
            result_listbox.itemconfig(tk.END, {'fg': 'green'})
    except Exception as e:
        result_listbox.insert(tk.END, f"❌ Error loading: {e}")
        result_listbox.itemconfig(tk.END, {'fg': 'red'})
    tk.Button(alerts_window, text="Close", command=alerts_window.destroy,
              bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# === TODAY'S VISITS LIST FUNCTION ===
def open_todays_visits_list():
    today_window = tk.Toplevel(root)
    today_window.title("📅 Today's Visits")
    today_window.geometry("800x600")
    today_window.configure(bg='white')
    today_window.grab_set()
    tk.Label(today_window, text="PATIENTS WHO VISITED TODAY",
             font=("Arial", 14, "bold"), bg='white', fg="#003366").pack(pady=10)
    result_listbox = tk.Listbox(today_window, width=100, height=20, font=("Arial", 10))
    result_listbox.pack(pady=10, padx=20)
    selected_patient_id = None
    selected_patient_name = ""
    def load_todays_visits():
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT DISTINCT p.clinic_number, p.name, v.visit_date
                FROM visits v
                JOIN patients p ON v.patient_id = p.patient_id
                WHERE v.visit_date = ?
                ORDER BY v.visit_date DESC
            """, (today_str,))
            rows = cursor.fetchall()
            conn.close()
            result_listbox.delete(0, tk.END)
            if not rows:
                result_listbox.insert(tk.END, "No visits recorded today.")
                result_listbox.itemconfig(tk.END, {'fg': 'gray'})
            else:
                for row in rows:
                    clinic_num, name, visit_date = row
                    result_listbox.insert(tk.END, f"{clinic_num} | {name} | {visit_date}")
        except Exception as e:
            result_listbox.insert(tk.END, f"❌ Error loading today's visits: {e}")
            result_listbox.itemconfig(tk.END, {'fg': 'red'})
    load_todays_visits()
    def open_patient_history(event):
        selection = result_listbox.curselection()
        if not selection:
            return
        line_text = result_listbox.get(selection[0])
        parts = line_text.split(" | ")
        if len(parts) < 2:
            return
        clinic_num = parts[0]
        name = parts[1]
        history_window = tk.Toplevel(today_window)
        history_window.title(f"📋 History: {name}")
        history_window.geometry("900x500")
        history_window.configure(bg='white')
        history_window.grab_set()
        tk.Label(history_window, text=f"PATIENT HISTORY: {name}",
                 font=("Arial", 12, "bold"), bg='white', fg="#003366").pack(pady=10)
        # Fetch next appointment
        try:
            conn_appt = get_connection()
            cursor_appt = conn_appt.cursor()
            cursor_appt.execute("""
                SELECT appt_date, reason FROM appointments 
                WHERE patient_id = (
                    SELECT patient_id FROM patients WHERE clinic_number = ?
                ) AND status = 'Scheduled'
                ORDER BY appt_date ASC LIMIT 1
            """, (clinic_num,))
            appt_row = cursor_appt.fetchone()
            conn_appt.close()
            if appt_row:
                next_date, reason = appt_row
                tk.Label(history_window, text=f"📅 Next Appointment: {next_date} | Reason: {reason}",
                         font=("Arial", 10), bg='white', fg='blue').pack(pady=5)
            else:
                tk.Label(history_window, text="📅 Next Appointment: None Scheduled",
                         font=("Arial", 10), bg='white', fg='gray').pack(pady=5)
        except Exception as e:
            tk.Label(history_window, text="📅 Next Appointment: Error loading",
                     font=("Arial", 10), bg='white', fg='red').pack(pady=5)
        columns = ("Visit Date", "Purpose", "VL Value", "Status", "Notes")
        tree = ttk.Treeview(history_window, columns=columns, show="headings", height=15)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")
        scrollbar = ttk.Scrollbar(history_window, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True, padx=20, pady=10)
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT visit_date, purpose_drug_only, purpose_drugs_test, purpose_complaint,
                       vl_value, vl_status, notes
                FROM visits
                WHERE patient_id = (
                    SELECT patient_id FROM patients WHERE clinic_number = ?
                )
                ORDER BY visit_date DESC
            """, (clinic_num,))
            visits = cursor.fetchall()
            conn.close()
            for row in visits:
                vdate, drug_only, drugs_test, complaint, vl_val, vl_stat, note = row
                if drug_only:
                    purpose = "💊 Drug Pickup"
                elif drugs_test:
                    purpose = "💊+🧬 Drugs + Test"
                elif complaint:
                    purpose = "⚠️ Complaint"
                else:
                    purpose = "🔁 Follow-up"
                if vl_val is not None:
                    color = "✅" if vl_val < 50 else "❌"
                    vl_text = f"{color} {vl_val}"
                else:
                    vl_text = "🟡 Pending"
                tree.insert("", "end", values=(vdate, purpose, vl_val or "", vl_text, note or ""))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load history: {e}")
        tk.Button(history_window, text="Close", command=history_window.destroy,
                  bg="red", fg="white", font=("Arial", 10)).pack(pady=10)
    result_listbox.bind("<Double-Button-1>", open_patient_history)
    tk.Button(today_window, text="Close", command=today_window.destroy,
              bg="red", fg="white", font=("Arial", 10)).pack(pady=10)

# === FIX ALL GENDERS BUTTON ===
def open_fix_genders():
    fix_all_genders()

# === FANCY CHARTS WITH HOVER EFFECT ===
def show_charts():
    # Clear everything inside charts_frame
    for widget in charts_frame.winfo_children():
        widget.destroy()

    fig = plt.Figure(figsize=(12, 8), dpi=80)
    grid = fig.add_gridspec(3, 2, hspace=0.5)
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Gender Distribution (Pie)
    ax1 = fig.add_subplot(grid[0, 0])
    cursor.execute("SELECT gender, COUNT(*) FROM patients GROUP BY gender")
    data = cursor.fetchall()
    if data:
        labels = [row[0] for row in data]
        sizes = [row[1] for row in data]
        ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=['#ff9999','#66b3ff','#99ff99'])
        ax1.set_title("Gender Distribution")

    # 2. Suppression by Gender
    ax2 = fig.add_subplot(grid[0, 1])
    cursor.execute("""
        SELECT p.gender, 
               SUM(CASE WHEN v.vl_status = 'Suppressed' THEN 1 ELSE 0 END),
               COUNT(v.vl_value)
        FROM patients p JOIN visits v ON p.patient_id = v.patient_id
        WHERE v.vl_value IS NOT NULL
        GROUP BY p.gender
    """)
    suppression_data = cursor.fetchall()
    if suppression_data:
        genders = []
        rates = []
        for gender, suppressed, total in suppression_data:
            rate = (suppressed / total * 100) if total > 0 else 0
            genders.append(gender)
            rates.append(rate)
        bars = ax2.bar(genders, rates, color=['#ff9999','#66b3ff','#99ff99'], alpha=0.8)
        ax2.set_title("VL Suppression Rate by Gender")
        ax2.set_ylabel("Rate (%)")
        ax2.set_ylim(0, 100)
        for bar, rate in zip(bars, rates):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                     f'{rate:.1f}%', ha='center', va='bottom')

    # 3. Suppression by Age Group
    ax3 = fig.add_subplot(grid[1:, :])
    age_bins = [(5,9), (10,14), (15,19), (20,25)]
    age_labels = ["5-9", "10-14", "15-19", "20-25"]
    suppression_rates = []
    for low, high in age_bins:
        cursor.execute("""
            SELECT 
                SUM(CASE WHEN v.vl_status = 'Suppressed' THEN 1 ELSE 0 END),
                COUNT(v.vl_value)
            FROM patients p JOIN visits v ON p.patient_id = v.patient_id
            WHERE v.vl_value IS NOT NULL AND p.age BETWEEN ? AND ?
        """, (low, high))
        suppressed, total = cursor.fetchone()
        rate = (suppressed / total * 100) if total > 0 else 0
        suppression_rates.append(rate)
    bars3 = ax3.bar(age_labels, suppression_rates, color='skyblue', edgecolor='black')
    ax3.set_title("Viral Load Suppression by Age Group")
    ax3.set_ylabel("Suppression Rate (%)")
    ax3.set_ylim(0, 100)
    for bar, rate in zip(bars3, suppression_rates):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                 f'{rate:.1f}%', ha='center', va='bottom')

    conn.close()

    # Attach plot to Tkinter
    canvas = FigureCanvasTkAgg(fig, master=charts_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# Add to menus
patient_menu.add_command(label="Register New Patient", command=open_register_patient)
patient_menu.add_command(label="View All Clients", command=open_view_all_clients)
patient_menu.add_command(label="Search & Record Visit", command=open_search_and_visit)
patient_menu.add_command(label="📤 Upload Client Excel", command=upload_client_excel)
patient_menu.add_command(label="📋 View Patient History", command=open_view_patient_history)
patient_menu.add_command(label="✏️ Edit Patient", command=open_edit_patient)
patient_menu.add_command(label="🔧 Fix All Genders", command=open_fix_genders)

vl_menu.add_command(label="Enter VL Result", command=open_enter_vl_result)

appt_menu.add_command(label="Schedule Appointment", command=open_schedule_appointment)
appt_menu.add_command(label="View Reminders", command=check_appointment_reminders)

export_menu.add_command(label="Export All Patients", command=export_all_patients)
export_menu.add_command(label="Export Patient History", command=export_patient_history)
export_menu.add_command(label="Export Monthly Report", command=export_monthly_summary)

# === FINAL STATS SETUP (after all functions are defined) ===
conn = get_connection()
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM patients")
total_patients = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM visits WHERE visit_date = ?", (today_str,))
today_visits = cursor.fetchone()[0] if cursor.arraysize > 0 else 0

cursor.execute("SELECT COUNT(*) FROM visits WHERE vl_test_ordered = 1 AND vl_value IS NULL")
pending_vl = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM appointments WHERE appt_date < ? AND status = 'Scheduled'", (today_str,))
missed_appts = cursor.fetchone()[0]

graduated = get_graduated_count()

conn.close()

# Make labels clickable
def make_clickable(label, command, x, y):
    label_widget = tk.Label(stats_frame, text=label, font=("Arial", 10, "bold"), bg='white', cursor="hand2", fg='blue')
    label_widget.place(x=x, y=y)
    label_widget.bind("<Button-1>", lambda e: command())
    return label_widget

make_clickable(f"🟢 Total Patients\n{total_patients}", open_view_all_clients, 20, 20)
todays_label = make_clickable(f"🔵 Today's Visits\n{today_visits}", open_todays_visits_list, 220, 20)
pending_label = make_clickable(f"🟡 Pending VL\n{pending_vl}", open_pending_vl_list, 420, 20)
make_clickable(f"🔴 Missed Appts\n{missed_appts}", check_appointment_reminders, 620, 20)
grad_label = make_clickable(f"🎓 Graduated (≥25)\n{graduated}", open_graduation_alerts, 820, 20)

# Run app
if __name__ == "__main__":
    update_all_ages()
    fix_all_genders()
    show_charts()  # ← Run at startup
    root.mainloop()
