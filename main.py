import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

FILE_NAME = "tasks.json"


class TaskTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Task Manager")
        self.root.geometry("900x560")
        self.root.minsize(760, 480)

        self.tasks = self.load_tasks()
        self.selected_index = None

        self.build_ui()
        self.refresh_task_list()
        self.update_progress_label()

    def load_tasks(self):
        if os.path.exists(FILE_NAME):
            try:
                with open(FILE_NAME, "r") as file:
                    return json.load(file)
            except:
                return []
        return []

    def save_tasks(self):
        with open(FILE_NAME, "w") as file:
            json.dump(self.tasks, file, indent=4)

    def build_ui(self):
        main_frame = tk.Frame(self.root, padx=14, pady=14)
        main_frame.pack(fill="both", expand=True)

        title_label = tk.Label(
            main_frame,
            text="Task Manager",
            font=("Arial", 20, "bold")
        )
        title_label.pack(anchor="w", pady=(0, 10))

        top_row = tk.Frame(main_frame)
        top_row.pack(fill="x", pady=(0, 10))

        self.progress_label = tk.Label(
            top_row,
            text="Progress: 0/0 tasks completed",
            font=("Arial", 11)
        )
        self.progress_label.pack(side="left")

        filter_frame = tk.Frame(top_row)
        filter_frame.pack(side="right")

        tk.Label(filter_frame, text="Show:").pack(side="left", padx=(0, 6))
        self.filter_var = tk.StringVar(value="All")
        filter_box = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_var,
            values=["All", "Incomplete", "Completed"],
            state="readonly",
            width=12
        )
        filter_box.pack(side="left")
        filter_box.bind("<<ComboboxSelected>>", lambda event: self.refresh_task_list())

        middle_frame = tk.Frame(main_frame)
        middle_frame.pack(fill="both", expand=True)

        left_frame = tk.Frame(middle_frame)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        columns = ("status", "title", "priority", "due")
        self.tree = ttk.Treeview(left_frame, columns=columns, show="headings", height=16)
        self.tree.heading("status", text="Status")
        self.tree.heading("title", text="Task")
        self.tree.heading("priority", text="Priority")
        self.tree.heading("due", text="Due Date")

        self.tree.column("status", width=100, anchor="center")
        self.tree.column("title", width=290)
        self.tree.column("priority", width=100, anchor="center")
        self.tree.column("due", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_task_select)

        right_frame = tk.Frame(middle_frame, width=260)
        right_frame.pack(side="right", fill="y")
        right_frame.pack_propagate(False)

        form_title = tk.Label(right_frame, text="Task Details", font=("Arial", 13, "bold"))
        form_title.pack(anchor="w", pady=(0, 10))

        tk.Label(right_frame, text="Task Name").pack(anchor="w")
        self.title_entry = tk.Entry(right_frame, font=("Arial", 11))
        self.title_entry.pack(fill="x", pady=(3, 10))

        tk.Label(right_frame, text="Priority").pack(anchor="w")
        self.priority_var = tk.StringVar(value="Medium")
        self.priority_box = ttk.Combobox(
            right_frame,
            textvariable=self.priority_var,
            values=["Low", "Medium", "High"],
            state="readonly"
        )
        self.priority_box.pack(fill="x", pady=(3, 10))

        tk.Label(right_frame, text="Due Date (YYYY-MM-DD)").pack(anchor="w")
        self.due_entry = tk.Entry(right_frame, font=("Arial", 11))
        self.due_entry.pack(fill="x", pady=(3, 10))

        self.completed_var = tk.BooleanVar(value=False)
        self.completed_check = tk.Checkbutton(
            right_frame,
            text="Completed",
            variable=self.completed_var
        )
        self.completed_check.pack(anchor="w", pady=(2, 14))

        button_frame = tk.Frame(right_frame)
        button_frame.pack(fill="x")

        add_button = tk.Button(button_frame, text="Add Task", command=self.add_task)
        add_button.pack(fill="x", pady=(0, 7))

        update_button = tk.Button(button_frame, text="Update Task", command=self.update_task)
        update_button.pack(fill="x", pady=(0, 7))

        delete_button = tk.Button(button_frame, text="Delete Task", command=self.delete_task)
        delete_button.pack(fill="x", pady=(0, 7))

        clear_button = tk.Button(button_frame, text="Clear Fields", command=self.clear_form)
        clear_button.pack(fill="x")

        bottom_row = tk.Frame(main_frame)
        bottom_row.pack(fill="x", pady=(10, 0))

        tip_label = tk.Label(
            bottom_row,
            text="Tip: Select a task from the list to edit or delete it.",
            font=("Arial", 10),
            fg="#444444"
        )
        tip_label.pack(anchor="w")

    def is_valid_date(self, date_text):
        if date_text == "":
            return True
        try:
            datetime.strptime(date_text, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def get_filtered_tasks(self):
        selected_filter = self.filter_var.get()
        filtered = []

        for index in range(len(self.tasks)):
            task = self.tasks[index]

            if selected_filter == "Incomplete" and task["completed"]:
                continue
            if selected_filter == "Completed" and not task["completed"]:
                continue

            filtered.append((index, task))

        return filtered

    def refresh_task_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        filtered_tasks = self.get_filtered_tasks()

        for real_index, task in filtered_tasks:
            if task["completed"]:
                status = "Done"
            else:
                status = "Not Done"

            due_text = task.get("due_date", "")
            if due_text == "":
                due_text = "No due date"

            self.tree.insert(
                "",
                "end",
                iid=str(real_index),
                values=(status, task["title"], task["priority"], due_text)
            )

    def update_progress_label(self):
        total = len(self.tasks)
        completed = 0

        for task in self.tasks:
            if task["completed"]:
                completed += 1

        self.progress_label.config(text=f"Progress: {completed}/{total} tasks completed")

    def clear_form(self):
        self.selected_index = None
        self.title_entry.delete(0, tk.END)
        self.priority_var.set("Medium")
        self.due_entry.delete(0, tk.END)
        self.completed_var.set(False)
        self.tree.selection_remove(self.tree.selection())

    def on_task_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return

        task_index = int(selected[0])
        task = self.tasks[task_index]
        self.selected_index = task_index

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, task["title"])

        self.priority_var.set(task["priority"])

        self.due_entry.delete(0, tk.END)
        self.due_entry.insert(0, task.get("due_date", ""))

        self.completed_var.set(task["completed"])

    def add_task(self):
        title = self.title_entry.get().strip()
        priority = self.priority_var.get()
        due_date = self.due_entry.get().strip()
        completed = self.completed_var.get()

        if title == "":
            messagebox.showwarning("Missing Task", "Please enter a task name.")
            return

        if not self.is_valid_date(due_date):
            messagebox.showwarning("Invalid Date", "Please use YYYY-MM-DD for the due date.")
            return

        new_task = {
            "title": title,
            "priority": priority,
            "due_date": due_date,
            "completed": completed
        }

        self.tasks.append(new_task)
        self.save_tasks()
        self.refresh_task_list()
        self.update_progress_label()
        self.clear_form()
        messagebox.showinfo("Task Added", "Your task was added successfully.")

    def update_task(self):
        if self.selected_index is None:
            messagebox.showwarning("No Selection", "Please select a task to update.")
            return

        title = self.title_entry.get().strip()
        priority = self.priority_var.get()
        due_date = self.due_entry.get().strip()
        completed = self.completed_var.get()

        if title == "":
            messagebox.showwarning("Missing Task", "Task name cannot be empty.")
            return

        if not self.is_valid_date(due_date):
            messagebox.showwarning("Invalid Date", "Please use YYYY-MM-DD for the due date.")
            return

        self.tasks[self.selected_index]["title"] = title
        self.tasks[self.selected_index]["priority"] = priority
        self.tasks[self.selected_index]["due_date"] = due_date
        self.tasks[self.selected_index]["completed"] = completed

        self.save_tasks()
        self.refresh_task_list()
        self.update_progress_label()
        self.clear_form()
        messagebox.showinfo("Task Updated", "Task updated successfully.")

    def delete_task(self):
        if self.selected_index is None:
            messagebox.showwarning("No Selection", "Please select a task to delete.")
            return

        answer = messagebox.askyesno("Delete Task", "Are you sure you want to delete this task?")
        if answer:
            del self.tasks[self.selected_index]
            self.save_tasks()
            self.refresh_task_list()
            self.update_progress_label()
            self.clear_form()
            messagebox.showinfo("Task Deleted", "Task deleted successfully.")


root = tk.Tk()
app = TaskTrackerApp(root)
root.mainloop()
