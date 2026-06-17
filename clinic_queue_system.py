"""
=====================================================================
 CLINIC QUEUE SYSTEM
 Limkokwing University of Creative Technology - Sierra Leone
 PROG103 - Principles of Structured Programming - Final Project

 Project Title : Structured Digital Solution for Public Service
 System Type   : Health System (Clinic Queue Management)
 SDG Alignment : SDG 3 - Good Health and Well-being

 Description:
 This application manages a patient queue for a small clinic in
 Sierra Leone. Patients are registered and placed into a queue on
 a First-In-First-Out (FIFO) basis, with an optional Priority /
 Emergency flag that allows urgent cases to be served ahead of
 regular patients. The system follows structured programming
 principles: sequence, selection, iteration, and modular
 user-defined functions, with GUI logic clearly separated from
 backend processing logic.
=====================================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox
import csv
from datetime import datetime

# ---------------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------------
APP_TITLE = "Clinic Queue System - Sierra Leone Health Service"
BG_COLOR = "#F5F5F5"
HEADER_COLOR = "#1B5E20"
PRIORITY_COLOR = "#F44336"
NORMAL_COLOR = "#4CAF50"
FONT_HEADER = ("Tahoma", 16, "bold")
FONT_LABEL = ("Tahoma", 11)
FONT_BUTTON = ("Tahoma", 11, "bold")

# ---------------------------------------------------------------
# GLOBAL DATA STRUCTURE (in-memory, resets when app closes)
# Each patient record is a dictionary stored in a list (the queue)
# ---------------------------------------------------------------
patient_queue = []   # list of dicts: {id, name, age, reason, priority, time_added}
next_id = 1           # constant-like counter for unique patient IDs


# ---------------------------------------------------------------
# BACKEND / LOGIC FUNCTIONS (structured, modular, separated from GUI)
# ---------------------------------------------------------------

def add_patient(name, age, reason, is_priority):
    """
    Adds a new patient to the queue.
    Demonstrates: sequence, selection (if-else), modularity.
    """
    global next_id

    # --- Input validation (selection structure) ---
    if name.strip() == "":
        return False, "Patient name cannot be empty."

    if not age.isdigit():
        return False, "Age must be a whole number."

    age_value = int(age)
    if age_value <= 0 or age_value > 120:
        return False, "Please enter a realistic age (1-120)."

    if reason.strip() == "":
        return False, "Reason for visit cannot be empty."

    # --- Build the patient record ---
    record = {
        "id": next_id,
        "name": name.strip(),
        "age": age_value,
        "reason": reason.strip(),
        "priority": is_priority,
        "time_added": datetime.now().strftime("%H:%M:%S")
    }

    patient_queue.append(record)
    next_id += 1

    # Re-sort queue so priority patients move ahead (iteration + selection)
    reorder_queue()

    return True, f"{record['name']} added to the queue successfully."


def reorder_queue():
    """
    Re-orders the queue so that priority/emergency patients are
    placed ahead of regular patients, while preserving FIFO order
    within each group.
    Demonstrates: iteration (loop), selection, modularity.
    """
    priority_list = []
    normal_list = []

    for patient in patient_queue:          # iteration
        if patient["priority"]:            # selection
            priority_list.append(patient)
        else:
            normal_list.append(patient)

    patient_queue.clear()
    patient_queue.extend(priority_list)
    patient_queue.extend(normal_list)


def call_next_patient():
    """
    Removes and returns the next patient to be served (front of queue).
    Demonstrates: selection, modularity.
    """
    if len(patient_queue) == 0:
        return None, "The queue is empty. No patients waiting."

    next_patient = patient_queue.pop(0)
    return next_patient, f"Now serving: {next_patient['name']} (ID: {next_patient['id']})"


def search_patient(search_term):
    """
    Searches the queue by patient name or ID.
    Demonstrates: iteration, selection.
    """
    results = []
    search_term = search_term.strip().lower()

    for patient in patient_queue:                       # iteration
        if (search_term in patient["name"].lower()) or (search_term == str(patient["id"])):
            results.append(patient)

    return results


def remove_patient(patient_id):
    """
    Removes a specific patient from the queue by ID (e.g. if they leave).
    Demonstrates: iteration, selection.
    """
    for i in range(len(patient_queue)):       # iteration
        if patient_queue[i]["id"] == patient_id:   # selection
            removed = patient_queue.pop(i)
            return True, f"{removed['name']} removed from the queue."
    return False, "Patient ID not found."


def clear_queue():
    """Clears the entire queue. Demonstrates modularity."""
    patient_queue.clear()
    return True, "Queue has been cleared."


def export_queue_to_csv(filename="clinic_queue_export.csv"):
    """
    Exports the current queue to a CSV file.
    Demonstrates data accessibility / interoperability requirement.
    """
    if len(patient_queue) == 0:
        return False, "No patients in queue to export."

    try:
        with open(filename, "w", newline="") as csvfile:
            fieldnames = ["id", "name", "age", "reason", "priority", "time_added"]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for patient in patient_queue:        # iteration
                writer.writerow(patient)
        return True, f"Queue exported successfully to {filename}"
    except Exception as e:
        return False, f"Export failed: {str(e)}"


def get_queue_count():
    """Returns total number of patients and count of priority patients."""
    total = len(patient_queue)
    priority_count = 0
    for patient in patient_queue:      # iteration
        if patient["priority"]:        # selection
            priority_count += 1
    return total, priority_count


# ---------------------------------------------------------------
# GUI APPLICATION CLASS
# ---------------------------------------------------------------

class ClinicQueueApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("950x700")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        self.build_header()
        self.build_input_section()
        self.build_action_buttons()
        self.build_queue_display()
        self.build_status_bar()

        self.refresh_queue_display()

    # -------------------- GUI SECTIONS --------------------

    def build_header(self):
        header = tk.Frame(self.root, bg=HEADER_COLOR, height=70)
        header.pack(fill="x")

        title_label = tk.Label(
            header,
            text="🏥 Clinic Queue System",
            font=FONT_HEADER,
            bg=HEADER_COLOR,
            fg="white"
        )
        title_label.pack(side="left", padx=20, pady=15)

        subtitle = tk.Label(
            header,
            text="SDG 3: Good Health and Well-being",
            font=("Tahoma", 9, "italic"),
            bg=HEADER_COLOR,
            fg="#C8E6C9"
        )
        subtitle.pack(side="right", padx=20)

    def build_input_section(self):
        frame = tk.LabelFrame(
            self.root, text="Register Patient", font=FONT_LABEL,
            bg=BG_COLOR, padx=15, pady=15
        )
        frame.place(x=20, y=90, width=450, height=320)

        # Name
        tk.Label(frame, text="Full Name:", font=FONT_LABEL, bg=BG_COLOR).grid(row=0, column=0, sticky="w", pady=8)
        self.name_entry = tk.Entry(frame, font=FONT_LABEL, width=28)
        self.name_entry.grid(row=0, column=1, pady=8)

        # Age
        tk.Label(frame, text="Age:", font=FONT_LABEL, bg=BG_COLOR).grid(row=1, column=0, sticky="w", pady=8)
        self.age_entry = tk.Entry(frame, font=FONT_LABEL, width=28)
        self.age_entry.grid(row=1, column=1, pady=8)

        # Reason for visit
        tk.Label(frame, text="Reason for Visit:", font=FONT_LABEL, bg=BG_COLOR).grid(row=2, column=0, sticky="w", pady=8)
        self.reason_entry = tk.Entry(frame, font=FONT_LABEL, width=28)
        self.reason_entry.grid(row=2, column=1, pady=8)

        # Priority checkbox
        self.priority_var = tk.BooleanVar()
        priority_check = tk.Checkbutton(
            frame, text="Mark as Priority / Emergency Case",
            variable=self.priority_var, font=FONT_LABEL, bg=BG_COLOR,
            fg=PRIORITY_COLOR, selectcolor=BG_COLOR
        )
        priority_check.grid(row=3, column=0, columnspan=2, sticky="w", pady=12)

        # Add button
        add_btn = tk.Button(
            frame, text="+ Add Patient to Queue", font=FONT_BUTTON,
            bg=HEADER_COLOR, fg="white", activebackground=NORMAL_COLOR,
            command=self.handle_add_patient, width=30, height=2, bd=0
        )
        add_btn.grid(row=4, column=0, columnspan=2, pady=10)

    def build_action_buttons(self):
        frame = tk.LabelFrame(
            self.root, text="Queue Actions", font=FONT_LABEL,
            bg=BG_COLOR, padx=15, pady=15
        )
        frame.place(x=490, y=90, width=440, height=320)

        call_btn = tk.Button(
            frame, text="📋 Call Next Patient", font=FONT_BUTTON,
            bg=NORMAL_COLOR, fg="white", width=32, height=2, bd=0,
            command=self.handle_call_next
        )
        call_btn.pack(pady=6)

        # Search section
        search_label = tk.Label(frame, text="Search by Name or ID:", font=FONT_LABEL, bg=BG_COLOR)
        search_label.pack(anchor="w", pady=(15, 2))

        search_row = tk.Frame(frame, bg=BG_COLOR)
        search_row.pack(fill="x")
        self.search_entry = tk.Entry(search_row, font=FONT_LABEL, width=22)
        self.search_entry.pack(side="left")
        search_btn = tk.Button(
            search_row, text="Search", font=FONT_LABEL, bg="#2196F3",
            fg="white", bd=0, command=self.handle_search
        )
        search_btn.pack(side="left", padx=8)

        # Remove section
        remove_label = tk.Label(frame, text="Remove Patient by ID:", font=FONT_LABEL, bg=BG_COLOR)
        remove_label.pack(anchor="w", pady=(15, 2))

        remove_row = tk.Frame(frame, bg=BG_COLOR)
        remove_row.pack(fill="x")
        self.remove_entry = tk.Entry(remove_row, font=FONT_LABEL, width=22)
        self.remove_entry.pack(side="left")
        remove_btn = tk.Button(
            remove_row, text="Remove", font=FONT_LABEL, bg=PRIORITY_COLOR,
            fg="white", bd=0, command=self.handle_remove
        )
        remove_btn.pack(side="left", padx=8)

        # Clear & Export row
        bottom_row = tk.Frame(frame, bg=BG_COLOR)
        bottom_row.pack(fill="x", pady=(20, 0))

        clear_btn = tk.Button(
            bottom_row, text="Clear Queue", font=FONT_LABEL, bg="#9E9E9E",
            fg="white", bd=0, width=14, command=self.handle_clear
        )
        clear_btn.pack(side="left")

        export_btn = tk.Button(
            bottom_row, text="Export to CSV", font=FONT_LABEL, bg="#FF9800",
            fg="white", bd=0, width=14, command=self.handle_export
        )
        export_btn.pack(side="left", padx=10)

    def build_queue_display(self):
        frame = tk.LabelFrame(
            self.root, text="Current Queue", font=FONT_LABEL,
            bg=BG_COLOR, padx=10, pady=10
        )
        frame.place(x=20, y=430, width=910, height=230)

        columns = ("id", "name", "age", "reason", "priority", "time")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=7)

        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("age", text="Age")
        self.tree.heading("reason", text="Reason for Visit")
        self.tree.heading("priority", text="Priority")
        self.tree.heading("time", text="Time Added")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=180)
        self.tree.column("age", width=60, anchor="center")
        self.tree.column("reason", width=280)
        self.tree.column("priority", width=100, anchor="center")
        self.tree.column("time", width=110, anchor="center")

        self.tree.pack(fill="both", expand=True)

    def build_status_bar(self):
        self.status_var = tk.StringVar()
        self.status_var.set("Ready. Queue is empty.")
        status_label = tk.Label(
            self.root, textvariable=self.status_var, font=("Tahoma", 9),
            bg="#E0E0E0", anchor="w", padx=10
        )
        status_label.place(x=0, y=660, width=950, height=30)



    def handle_add_patient(self):
        name = self.name_entry.get()
        age = self.age_entry.get()
        reason = self.reason_entry.get()
        is_priority = self.priority_var.get()

        success, message = add_patient(name, age, reason, is_priority)

        if success:
            messagebox.showinfo("Patient Added", message)
            self.name_entry.delete(0, tk.END)
            self.age_entry.delete(0, tk.END)
            self.reason_entry.delete(0, tk.END)
            self.priority_var.set(False)
        else:
            messagebox.showerror("Input Error", message)

        self.refresh_queue_display()

    def handle_call_next(self):
        patient, message = call_next_patient()
        if patient is None:
            messagebox.showwarning("Queue Empty", message)
        else:
            messagebox.showinfo("Next Patient", message)
        self.refresh_queue_display()

    def handle_search(self):
        term = self.search_entry.get()
        results = search_patient(term)

        if len(results) == 0:
            messagebox.showinfo("Search Results", "No matching patient found.")
        else:
            output_lines = []
            for r in results:
                tag = "PRIORITY" if r["priority"] else "Normal"
                output_lines.append(f"ID {r['id']}: {r['name']} ({tag}) - {r['reason']}")
            messagebox.showinfo("Search Results", "\n".join(output_lines))

    def handle_remove(self):
        pid_text = self.remove_entry.get().strip()
        if not pid_text.isdigit():
            messagebox.showerror("Invalid ID", "Please enter a valid numeric Patient ID.")
            return

        success, message = remove_patient(int(pid_text))
        if success:
            messagebox.showinfo("Removed", message)
            self.remove_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Not Found", message)

        self.refresh_queue_display()

    def handle_clear(self):
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to clear the entire queue?")
        if confirm:
            success, message = clear_queue()
            messagebox.showinfo("Queue Cleared", message)
            self.refresh_queue_display()

    def handle_export(self):
        success, message = export_queue_to_csv()
        if success:
            messagebox.showinfo("Export Successful", message)
        else:
            messagebox.showwarning("Export Failed", message)

    def refresh_queue_display(self):
        # Clear current rows
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Re-populate from patient_queue (iteration)
        for patient in patient_queue:
            tag = "PRIORITY" if patient["priority"] else "Normal"
            self.tree.insert("", "end", values=(
                patient["id"], patient["name"], patient["age"],
                patient["reason"], tag, patient["time_added"]
            ))

        total, priority_count = get_queue_count()
        self.status_var.set(
            f"Total patients in queue: {total}  |  Priority cases: {priority_count}"
        )



def main():
    root = tk.Tk()
    app = ClinicQueueApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()