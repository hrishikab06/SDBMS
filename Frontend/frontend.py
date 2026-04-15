#frontend
from ast import pattern
from tkinter import *
from tkinter import ttk
import tkinter.messagebox
import sys
import os
import re

# Add Backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'Backend'))
import dbbackend
import auth_backend

def filter_row_for_access_level(row, access_level):
    """Filter row data based on user access level"""
    if access_level in ['admin', 'teachers']:
        return row
    
    # For pune users, mask restricted fields
    if access_level == 'pune':
        # Row format: (id, StdID, Firstname, Surname, DoB, Age, Gender, Address, Mobile, Branch, div, year)
        # Restricted indices: 4 (DoB), 7 (Address), 8 (Mobile)
        filtered_row = list(row)
        filtered_row[4] = "[RESTRICTED]"  # DoB
        filtered_row[7] = "[RESTRICTED]"  # Address
        filtered_row[8] = "[RESTRICTED]"  # Mobile
        return tuple(filtered_row)
    
    return row

class Student:

    def __init__(self, root, username="", access_level="pune"):
        self.root = root
        self.username = username
        self.access_level = access_level
        self.root.title(f"Student Dashboard - {username} ({access_level})")
        
        # Get screen dimensions
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        
        # Set window to 90% of screen size
        window_width = int(screen_width * 0.9)
        window_height = int(screen_height * 0.85)
        x_pos = int((screen_width - window_width) / 2)
        y_pos = int((screen_height - window_height) / 2)
        
        self.root.geometry(f"{window_width}x{window_height}+{x_pos}+{y_pos}")
        self.root.config(bg="#e9eef6")
        self.root.resizable(True, True)

        self.StdID = StringVar()
        self.Firstname = StringVar()
        self.Surname = StringVar()
        self.DoB = StringVar()
        self.Age = StringVar()
        self.Gender = StringVar()
        self.Address = StringVar()
        self.Mobile = StringVar()
        self.Branch = StringVar()
        self.div = StringVar()
        self.year = StringVar()
        self.email=StringVar()

        self.SearchStdID = StringVar()
        self.SearchName = StringVar()
        self.SearchBranch = StringVar()
        self.SearchDiv = StringVar()
        self.SearchYear = StringVar()
        self.EditSearchStdID = StringVar()

        def iExit():
            answer = tkinter.messagebox.askyesno("Exit", "Are you sure you want to exit?")
            if answer:
                root.destroy()

        def clear_add_fields():
            self.addStdID_entry.delete(0, END)
            self.addFirstname_entry.delete(0, END)
            self.addSurname_entry.delete(0, END)
            self.addDoB_entry.delete(0, END)
            self.addAge_entry.delete(0, END)
            self.addGender_entry.delete(0, END)
            self.addAddress_entry.delete(0, END)
            self.addMobile_entry.delete(0, END)
            self.addBranch_entry.delete(0, END)
            self.addDiv_entry.delete(0, END)
            self.addYear_entry.delete(0, END)
            self.addEmail_entry.delete(0, END)

        def clear_edit_fields():
            self.editStdID_entry.delete(0, END)
            self.editFirstname_entry.delete(0, END)
            self.editSurname_entry.delete(0, END)
            self.editDoB_entry.delete(0, END)
            self.editAge_entry.delete(0, END)
            self.editBranch_entry.delete(0, END)
            self.editDiv_entry.delete(0, END)
            self.editYear_entry.delete(0, END)
            self.editGender_entry.delete(0, END)
            self.editAddress_entry.delete(0, END)
            self.editMobile_entry.delete(0, END)
            self.editEmail_entry.delete(0, END)
            self.selected_id = None

        def clear_search_fields():
            self.searchStdID_entry.delete(0, END)
            self.searchName_entry.delete(0, END)

        def validate_branch_div_year():
            """Validate Branch, Division, and Year fields"""
            branch = self.Branch.get().strip().upper()
            div = self.div.get().strip().upper()
            year = self.year.get().strip()
            
            valid_branches = ["COMP", "CIVIL", "MECH", "CHEM"]
            valid_divs = ["A", "B", "C", "D"]
            valid_years = ["1", "2", "3", "4"]
            
            if branch and branch not in valid_branches:
                tkinter.messagebox.showerror("Invalid Branch", f"Branch must be one of: {', '.join(valid_branches)}")
                return False
            
            if div and div not in valid_divs:
                tkinter.messagebox.showerror("Invalid Division", f"Division must be one of: {', '.join(valid_divs)}")
                return False
            
            if year and year not in valid_years:
                tkinter.messagebox.showerror("Invalid Year", f"Year must be one of: {', '.join(valid_years)}")
                return False
            
            return True

        def add_data():
            if self.access_level == 'pune':
                tkinter.messagebox.showerror("Access Denied", "Peon users cannot add or modify student records.")
                return
            
            if len(self.StdID.get().strip()) == 0:
                tkinter.messagebox.showwarning("Missing Data", "Please enter a Student ID.")
                return
            
            # Validate Branch, Division, and Year
            if not validate_branch_div_year():
                return
            
            if not re.match(r'^(\+91[\-\s]?)?[6-9]\d{9}$', self.Mobile.get().strip()) or None:
                tkinter.messagebox.showerror("Invalid Mobile Number", "Please enter a valid Indian mobile number.")
                return
            
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', self.email.get().strip()) or None:
                tkinter.messagebox.showerror("Invalid Email", "Please enter a valid email address.")
                return

            dbbackend.addStdRec(
                self.StdID.get().strip(),
                self.Firstname.get().strip(),
                self.Surname.get().strip(),
                self.DoB.get().strip(),
                self.Age.get().strip(),
                self.Gender.get().strip(),
                self.Address.get().strip(),
                self.Mobile.get().strip(),
                self.Branch.get().strip(),
                self.div.get().strip(),
                self.year.get().strip(),
                self.email.get().strip()

            )
            tkinter.messagebox.showinfo("Success", "Student record added successfully.")
            clear_add_fields()
            refresh_edit_table()

        def search_data():
            try:
                std_id = self.SearchStdID.get().strip()
                name = self.SearchName.get().strip()
                branch = self.SearchBranch.get().strip().upper()
                div = self.SearchDiv.get().strip().upper()
                year = self.SearchYear.get().strip()
                
                if not std_id and not name and not branch and not div and not year:
                    tkinter.messagebox.showwarning("Empty Search", "Please enter at least one search criteria.")
                    return
                
                # Get all data and filter by criteria
                all_rows = dbbackend.viewData()
                filtered_rows = []
                
                for row in all_rows:
                    # row format: (id, StdID, Firstname, Surname, DoB, Age, Gender, Address, Mobile, Branch, div, year)
                    row_std_id = str(row[1]).lower() if row[1] else ""
                    row_firstname = str(row[2]).lower() if row[2] else ""
                    row_surname = str(row[3]).lower() if row[3] else ""
                    row_branch = str(row[9]).upper() if len(row) > 9 and row[9] else ""
                    row_div = str(row[10]).upper() if len(row) > 10 and row[10] else ""
                    row_year = str(row[11]) if len(row) > 11 and row[11] else ""
                    row_email = str(row[12]) if len(row) > 12 and row[12] else ""
                    
                    # Check StdID match
                    std_id_match = True
                    if std_id:
                        std_id_match = std_id.lower() in row_std_id
                    
                    # Check Name match (Firstname or Surname)
                    name_match = True
                    if name:
                        name_lower = name.lower()
                        name_match = name_lower in row_firstname or name_lower in row_surname
                    
                    # Check Branch match
                    branch_match = True
                    if branch:
                        branch_match = branch == row_branch
                    
                    # Check Division match
                    div_match = True
                    if div:
                        div_match = div == row_div
                    
                    # Check Year match
                    year_match = True
                    if year:
                        year_match = year == row_year
                    
                    # Add row if all criteria match
                    if std_id_match and name_match and branch_match and div_match and year_match:
                        filtered_rows.append(row)
                
                display_search_results(filtered_rows)
                
                if not filtered_rows:
                    tkinter.messagebox.showinfo("No Results", "No matching records found.")
            except Exception as e:
                print(f"DEBUG - Search Error: {str(e)}")
                import traceback
                traceback.print_exc()
                tkinter.messagebox.showerror("Search Error", f"An error occurred: {str(e)}\n\nCheck console for details.")

        def reset_search():
            try:
                clear_search_fields()
                self.SearchBranch.set("")
                self.SearchDiv.set("")
                self.SearchYear.set("")
                display_search_results(dbbackend.viewData())
            except Exception as e:
                print(f"DEBUG - Reset Error: {str(e)}")
                import traceback
                traceback.print_exc()

        def refresh_edit_table():
            self.edit_tree.delete(*self.edit_tree.get_children())
            for row in dbbackend.viewData():
                filtered_row = filter_row_for_access_level(row, self.access_level)
                self.edit_tree.insert('', END, values=filtered_row)

        def display_search_results(rows):
            try:
                self.search_tree.delete(*self.search_tree.get_children())
                if rows:
                    for row in rows:
                        filtered_row = filter_row_for_access_level(row, self.access_level)
                        self.search_tree.insert('', END, values=list(filtered_row))
                    print(f"DEBUG - Inserted {len(rows)} rows into search results")
                else:
                    print("DEBUG - No rows to display")
            except Exception as e:
                print(f"DEBUG - Display Error: {str(e)}")
                import traceback
                traceback.print_exc()

        def select_edit_record(event):
            selection = self.edit_tree.focus()
            if not selection:
                return
            values = self.edit_tree.item(selection, 'values')
            self.selected_id = values[0]
            self.editStdID_entry.delete(0, END)
            self.editStdID_entry.insert(END, values[1])
            self.editFirstname_entry.delete(0, END)
            self.editFirstname_entry.insert(END, values[2])
            self.editSurname_entry.delete(0, END)
            self.editSurname_entry.insert(END, values[3])
            self.editDoB_entry.delete(0, END)
            self.editDoB_entry.insert(END, values[4])
            self.editAge_entry.delete(0, END)
            self.editAge_entry.insert(END, values[5])
            self.editGender_entry.delete(0, END)
            self.editGender_entry.insert(END, values[6])
            self.editAddress_entry.delete(0, END)
            self.editAddress_entry.insert(END, values[7])
            self.editMobile_entry.delete(0, END)
            self.editMobile_entry.insert(END, values[8])
            self.editBranch_entry.delete(0, END)
            self.editBranch_entry.insert(END, values[9] if len(values) > 9 else "")
            self.editDiv_entry.delete(0, END)
            self.editDiv_entry.insert(END, values[10] if len(values) > 10 else "")
            self.editYear_entry.delete(0, END)
            self.editYear_entry.insert(END, values[11] if len(values) > 11 else "")
            self.editEmail_entry.delete(0, END)
            self.editEmail_entry.insert(END, values[12] if len(values) > 12 else "")
            
            # Disable restricted fields for pune users
            if self.access_level == 'pune':
                self.editDoB_entry.config(state='disabled')
                self.editAddress_entry.config(state='disabled')
                self.editMobile_entry.config(state='disabled')
            else:
                self.editDoB_entry.config(state='normal')
                self.editAddress_entry.config(state='normal')
                self.editMobile_entry.config(state='normal')

        def update_data():
            if self.access_level == 'pune':
                tkinter.messagebox.showerror("Access Denied", "Peon users cannot add or modify student records.")
                return
            
            if not hasattr(self, 'selected_id') or self.selected_id is None:
                tkinter.messagebox.showwarning("No Selection", "Please select a record from the edit table first.")
                return
            
            # Validate Branch, Division, and Year
            if not validate_branch_div_year():
                return
            
            dbbackend.dataUpdate(
                self.selected_id,
                self.editStdID_entry.get().strip(),
                self.editFirstname_entry.get().strip(),
                self.editSurname_entry.get().strip(),
                self.editDoB_entry.get().strip(),
                self.editAge_entry.get().strip(),
                self.editGender_entry.get().strip(),
                self.editAddress_entry.get().strip(),
                self.editMobile_entry.get().strip(),
                self.editBranch_entry.get().strip(),
                self.editDiv_entry.get().strip(),
                self.editYear_entry.get().strip(),
                self.editEmail_entry.get().strip() 
            )
            tkinter.messagebox.showinfo("Success", "Student record updated successfully.")
            clear_edit_fields()
            refresh_edit_table()

        def delete_data():
            if self.access_level == 'pune':
                tkinter.messagebox.showerror("Access Denied", "Peon users cannot add or modify student records.")
                return
            
            if not hasattr(self, 'selected_id') or self.selected_id is None:
                tkinter.messagebox.showwarning("No Selection", "Please select a record from the edit table first.")
                return
            confirm = tkinter.messagebox.askyesno("Confirm Delete", "Delete the selected student record?")
            if confirm:
                dbbackend.deleteRec(self.selected_id)
                tkinter.messagebox.showinfo("Deleted", "Student record deleted.")
                clear_edit_fields()
                refresh_edit_table()

        # Header
        header_frame = Frame(self.root, bg="#4b79a1", height=80)
        header_frame.pack(fill=X)
        header_label = Label(header_frame, text="Student Database", bg="#4b79a1", fg="white", font=('Segoe UI', 20, 'bold'))
        header_label.pack(pady=15)

        # Main content frame
        content_frame = Frame(self.root, bg="#e9eef6")
        content_frame.pack(fill=BOTH, expand=True, padx=15, pady=15)

        # Notebook for tabs
        tab_control = ttk.Notebook(content_frame)
        tab_control.pack(fill=BOTH, expand=True)

        search_tab = Frame(tab_control, bg="#f2f5fb")
        add_tab = Frame(tab_control, bg="#f2f5fb")
        edit_tab = Frame(tab_control, bg="#f2f5fb")

        tab_control.add(search_tab, text="Search")
        tab_control.add(add_tab, text="Add Student")
        tab_control.add(edit_tab, text="Edit / Delete")

        # Search Tab
        search_criteria_frame = Frame(search_tab, bg="#ffffff", relief=SOLID, bd=1, padx=15, pady=15)
        search_criteria_frame.pack(fill=X, padx=15, pady=15)

        Label(search_criteria_frame, text="Student ID:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, sticky=W, padx=(0, 10), pady=6)
        self.searchStdID_entry = Entry(search_criteria_frame, textvariable=self.SearchStdID, font=('Segoe UI', 10), bd=1, relief=SOLID, width=22)
        self.searchStdID_entry.grid(row=0, column=1, padx=(0, 30), pady=6)

        Label(search_criteria_frame, text="Name:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=1, column=0, sticky=W, padx=(0, 10), pady=6)
        self.searchName_entry = Entry(search_criteria_frame, textvariable=self.SearchName, font=('Segoe UI', 10), bd=1, relief=SOLID, width=48)
        self.searchName_entry.grid(row=1, column=1, columnspan=3, padx=(0, 30), pady=6, sticky=W)

        Label(search_criteria_frame, text="Branch:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=2, column=0, sticky=W, padx=(0, 10), pady=6)
        self.searchBranch_combo = ttk.Combobox(search_criteria_frame, textvariable=self.SearchBranch, font=('Segoe UI', 10), width=20, state='readonly', values=["", "COMP", "CIVIL", "MECH", "CHEM"])
        self.searchBranch_combo.grid(row=2, column=1, padx=(0, 30), pady=6)

        Label(search_criteria_frame, text="Division:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=2, column=2, sticky=W, padx=(0, 10), pady=6)
        self.searchDiv_combo = ttk.Combobox(search_criteria_frame, textvariable=self.SearchDiv, font=('Segoe UI', 10), width=10, state='readonly', values=["", "A", "B", "C", "D"])
        self.searchDiv_combo.grid(row=2, column=3, padx=(0, 30), pady=6)

        Label(search_criteria_frame, text="Year:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=3, column=0, sticky=W, padx=(0, 10), pady=6)
        self.searchYear_combo = ttk.Combobox(search_criteria_frame, textvariable=self.SearchYear, font=('Segoe UI', 10), width=10, state='readonly', values=["", "1", "2", "3", "4"])
        self.searchYear_combo.grid(row=3, column=1, padx=(0, 30), pady=6)

        search_button_frame = Frame(search_tab, bg="#f2f5fb")
        search_button_frame.pack(fill=X, padx=15)

        Button(search_button_frame, text="Search", bg="#4b79a1", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, command=search_data, activebackground="#3a617d", width=12).pack(side=LEFT, padx=(0, 5), pady=(0, 10))
        Button(search_button_frame, text="Reset", bg="#7a8fa6", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, command=reset_search, activebackground="#5f7489", width=12).pack(side=LEFT, padx=5, pady=(0, 10))

        search_results_frame = Frame(search_tab, bg="white", relief=SOLID, bd=1)
        search_results_frame.pack(fill=BOTH, expand=True, padx=15, pady=(0, 15))

        search_columns = ('id', 'student_id', 'firstname', 'surname', 'dob', 'age', 'gender', 'address', 'mobile', 'branch', 'div', 'year','email')
        self.search_tree = ttk.Treeview(search_results_frame, columns=search_columns, show='headings', height=14)
        for col, text, width in [
            ('id', 'ID', 40),
            ('student_id', 'Student ID', 90),
            ('firstname', 'First Name', 110),
            ('surname', 'Surname', 110),
            ('dob', 'DoB', 100),
            ('age', 'Age', 60),
            ('gender', 'Gender', 80),
            ('address', 'Address', 140),
            ('mobile', 'Mobile', 100),
            ('branch', 'Branch', 90),
            ('div', 'Division', 90),
            ('year', 'Year', 70),
            ('email', 'Email', 150)
        ]:
            self.search_tree.heading(col, text=text)
            self.search_tree.column(col, width=width, anchor=CENTER if col in ('id', 'student_id', 'age', 'gender', 'mobile', 'div', 'year') else W)
        self.search_tree.pack(fill=BOTH, expand=True, side=LEFT)

        search_scrollbar = Scrollbar(search_results_frame, orient=VERTICAL, command=self.search_tree.yview)
        search_scrollbar.pack(side=RIGHT, fill=Y)
        self.search_tree.configure(yscrollcommand=search_scrollbar.set)

        # Add Tab
        add_frame = Frame(add_tab, bg="#ffffff", relief=SOLID, bd=1, padx=20, pady=20)
        add_frame.pack(fill=X, padx=15, pady=15)

        Label(add_frame, text="Student ID:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, sticky=W, padx=(0, 10), pady=6)
        self.addStdID_entry = Entry(add_frame, textvariable=self.StdID, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addStdID_entry.grid(row=0, column=1, padx=(0, 30), pady=6)

        Label(add_frame, text="First Name:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=0, column=2, sticky=W, padx=(0, 10), pady=6)
        self.addFirstname_entry = Entry(add_frame, textvariable=self.Firstname, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addFirstname_entry.grid(row=0, column=3, padx=(0, 30), pady=6)

        Label(add_frame, text="Surname:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=1, column=0, sticky=W, padx=(0, 10), pady=6)
        self.addSurname_entry = Entry(add_frame, textvariable=self.Surname, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addSurname_entry.grid(row=1, column=1, padx=(0, 30), pady=6)

        Label(add_frame, text="DoB:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=1, column=2, sticky=W, padx=(0, 10), pady=6)
        self.addDoB_entry = Entry(add_frame, textvariable=self.DoB, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addDoB_entry.grid(row=1, column=3, padx=(0, 30), pady=6)

        Label(add_frame, text="Age:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=2, column=0, sticky=W, padx=(0, 10), pady=6)
        self.addAge_entry = Entry(add_frame, textvariable=self.Age, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addAge_entry.grid(row=2, column=1, padx=(0, 30), pady=6)

        Label(add_frame, text="Gender:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=2, column=2, sticky=W, padx=(0, 10), pady=6)
        self.addGender_entry = Entry(add_frame, textvariable=self.Gender, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addGender_entry.grid(row=2, column=3, padx=(0, 30), pady=6)

        Label(add_frame, text="Address:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=3, column=0, sticky=W, padx=(0, 10), pady=6)
        self.addAddress_entry = Entry(add_frame, textvariable=self.Address, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addAddress_entry.grid(row=3, column=1, padx=(0, 30), pady=6)

        Label(add_frame, text="Mobile:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=3, column=2, sticky=W, padx=(0, 10), pady=6)
        self.addMobile_entry = Entry(add_frame, textvariable=self.Mobile, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addMobile_entry.grid(row=3, column=3, padx=(0, 30), pady=6)

        Label(add_frame, text="Branch:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=4, column=0, sticky=W, padx=(0, 10), pady=6)
        self.addBranch_entry = Entry(add_frame, textvariable=self.Branch, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addBranch_entry.grid(row=4, column=1, padx=(0, 30), pady=6)

        Label(add_frame, text="Division:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=4, column=2, sticky=W, padx=(0, 10), pady=6)
        self.addDiv_entry = Entry(add_frame, textvariable=self.div, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addDiv_entry.grid(row=4, column=3, padx=(0, 30), pady=6)

        Label(add_frame, text="Year:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=5, column=0, sticky=W, padx=(0, 10), pady=6)
        self.addYear_entry = Entry(add_frame, textvariable=self.year, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addYear_entry.grid(row=5, column=1, padx=(0, 30), pady=6)

        Label(add_frame, text="Email:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=5, column=2, sticky=W, padx=(0, 10), pady=6)
        self.addEmail_entry = Entry(add_frame, textvariable=self.email, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.addEmail_entry.grid(row=5, column=3, padx=(0, 30), pady=6)

        add_button_frame = Frame(add_tab, bg="#f2f5fb")
        add_button_frame.pack(fill=X, padx=15)

        Button(add_button_frame, text="Add Student", bg="#4b79a1", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, command=add_data, activebackground="#3a617d", width=16).pack(side=LEFT, padx=(0, 5), pady=(0, 10))
        Button(add_button_frame, text="Clear", bg="#7a8fa6", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, command=clear_add_fields, activebackground="#5f7489", width=16).pack(side=LEFT, padx=5, pady=(0, 10))

        # Edit / Delete Tab
        edit_fields_frame = Frame(edit_tab, bg="#ffffff", relief=SOLID, bd=1, padx=20, pady=20)
        edit_fields_frame.pack(fill=X, padx=15, pady=15)

        Label(edit_fields_frame, text="Student ID:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, sticky=W, padx=(0, 10), pady=6)
        self.editStdID_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editStdID_entry.grid(row=0, column=1, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="First Name:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=0, column=2, sticky=W, padx=(0, 10), pady=6)
        self.editFirstname_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editFirstname_entry.grid(row=0, column=3, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="Surname:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=1, column=0, sticky=W, padx=(0, 10), pady=6)
        self.editSurname_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editSurname_entry.grid(row=1, column=1, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="DoB:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=1, column=2, sticky=W, padx=(0, 10), pady=6)
        self.editDoB_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editDoB_entry.grid(row=1, column=3, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="Age:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=2, column=0, sticky=W, padx=(0, 10), pady=6)
        self.editAge_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editAge_entry.grid(row=2, column=1, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="Gender:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=2, column=2, sticky=W, padx=(0, 10), pady=6)
        self.editGender_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editGender_entry.grid(row=2, column=3, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="Address:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=3, column=0, sticky=W, padx=(0, 10), pady=6)
        self.editAddress_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editAddress_entry.grid(row=3, column=1, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="Mobile:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=3, column=2, sticky=W, padx=(0, 10), pady=6)
        self.editMobile_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editMobile_entry.grid(row=3, column=3, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="Branch:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=4, column=0, sticky=W, padx=(0, 10), pady=6)
        self.editBranch_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editBranch_entry.grid(row=4, column=1, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="Division:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=4, column=2, sticky=W, padx=(0, 10), pady=6)
        self.editDiv_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editDiv_entry.grid(row=4, column=3, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="Year:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=5, column=0, sticky=W, padx=(0, 10), pady=6)
        self.editYear_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editYear_entry.grid(row=5, column=1, padx=(0, 30), pady=6)

        Label(edit_fields_frame, text="Email:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).grid(row=5, column=2, sticky=W, padx=(0, 10), pady=6)
        self.editEmail_entry = Entry(edit_fields_frame, font=('Segoe UI', 10), bd=1, relief=SOLID, width=24)
        self.editEmail_entry.grid(row=5, column=3, padx=(0, 30), pady=6)


        edit_button_frame = Frame(edit_tab, bg="#f2f5fb")
        edit_button_frame.pack(fill=X, padx=15)

        Button(edit_button_frame, text="Update", bg="#2b6b95", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, command=update_data, activebackground="#1f5073", width=14).pack(side=LEFT, padx=(0, 5), pady=(0, 10))
        Button(edit_button_frame, text="Delete", bg="#d9534f", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, command=delete_data, activebackground="#b03a2e", width=14).pack(side=LEFT, padx=5, pady=(0, 10))
        Button(edit_button_frame, text="Clear", bg="#7a8fa6", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, command=clear_edit_fields, activebackground="#5f7489", width=14).pack(side=LEFT, padx=5, pady=(0, 10))

        # Edit Search Frame
        edit_search_frame = Frame(edit_tab, bg="#ffffff", relief=SOLID, bd=1, padx=15, pady=15)
        edit_search_frame.pack(fill=X, padx=15, pady=15)

        def search_edit_data():
            try:
                std_id = self.EditSearchStdID.get().strip()
                
                if not std_id:
                    tkinter.messagebox.showwarning("Empty Search", "Please enter Student ID to search.")
                    return
                
                # Search for records matching the student ID
                rows = dbbackend.searchData(std_id, "")
                self.edit_tree.delete(*self.edit_tree.get_children())
                if rows:
                    for row in rows:
                        filtered_row = filter_row_for_access_level(row, self.access_level)
                        self.edit_tree.insert('', END, values=filtered_row)
                    tkinter.messagebox.showinfo("Search Results", f"Found {len(rows)} record(s).")
                else:
                    tkinter.messagebox.showinfo("No Results", "No records found with this Student ID.")
            except Exception as e:
                print(f"DEBUG - Edit Search Error: {str(e)}")
                import traceback
                traceback.print_exc()
                tkinter.messagebox.showerror("Search Error", f"An error occurred: {str(e)}")

        def reset_edit_search():
            try:
                self.EditSearchStdID.delete(0, END)
                refresh_edit_table()
            except Exception as e:
                print(f"DEBUG - Reset Edit Search Error: {str(e)}")
                import traceback
                traceback.print_exc()

        Label(edit_search_frame, text="Search by Student ID:", bg="white", fg="#2f4968", font=('Segoe UI', 10, 'bold')).pack(side=LEFT, padx=(0, 10))
        self.edit_search_entry = Entry(edit_search_frame, textvariable=self.EditSearchStdID, font=('Segoe UI', 10), bd=1, relief=SOLID, width=20)
        self.edit_search_entry.pack(side=LEFT, padx=(0, 10))
        
        Button(edit_search_frame, text="Search", bg="#4b79a1", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, command=search_edit_data, activebackground="#3a617d", width=10).pack(side=LEFT, padx=(0, 5))
        Button(edit_search_frame, text="Reset", bg="#7a8fa6", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, command=reset_edit_search, activebackground="#5f7489", width=10).pack(side=LEFT, padx=5)

        edit_results_frame = Frame(edit_tab, bg="white", relief=SOLID, bd=1)
        edit_results_frame.pack(fill=BOTH, expand=True, padx=15, pady=(0, 15))

        edit_columns = ('id', 'student_id', 'firstname', 'surname', 'dob', 'age', 'gender', 'address', 'mobile', 'branch', 'div', 'year', 'email')
        self.edit_tree = ttk.Treeview(edit_results_frame, columns=edit_columns, show='headings', height=14)
        for col, text, width in [
            ('id', 'ID', 40),
            ('student_id', 'Student ID', 90),
            ('firstname', 'First Name', 110),
            ('surname', 'Surname', 110),
            ('dob', 'DoB', 100),
            ('age', 'Age', 60),
            ('gender', 'Gender', 80),
            ('address', 'Address', 140),
            ('mobile', 'Mobile', 100),
            ('branch', 'Branch', 90),
            ('div', 'Division', 90),
            ('year', 'Year', 70),
            ('email', 'Email', 150)
        ]:
            self.edit_tree.heading(col, text=text)
            self.edit_tree.column(col, width=width, anchor=CENTER if col in ('id', 'student_id', 'age', 'gender', 'mobile', 'div', 'year') else W)
        self.edit_tree.pack(fill=BOTH, expand=True, side=LEFT)

        edit_scrollbar = Scrollbar(edit_results_frame, orient=VERTICAL, command=self.edit_tree.yview)
        edit_scrollbar.pack(side=RIGHT, fill=Y)
        self.edit_tree.configure(yscrollcommand=edit_scrollbar.set)
        self.edit_tree.bind('<<TreeviewSelect>>', select_edit_record)

        # Exit button at bottom
        self.btnExit = Button(self.root, text="Exit", bg="#d9534f", fg="white", font=('Segoe UI', 10, 'bold'), bd=0, relief=FLAT, command=iExit, activebackground="#b03a2e")
        self.btnExit.pack(pady=10, ipady=8, ipadx=15)

        # Disable restricted fields for pune users
        if self.access_level == 'pune':
            self.addDoB_entry.config(state='disabled')
            self.addAddress_entry.config(state='disabled')
            self.addMobile_entry.config(state='disabled')
            self.editDoB_entry.config(state='disabled')
            self.editAddress_entry.config(state='disabled')
            self.editMobile_entry.config(state='disabled')

        # Initialize tables with data
        try:
            # Load data into tables on startup
            all_rows = dbbackend.viewData()
            display_search_results(all_rows)
            refresh_edit_table()
        except Exception as e:
            print(f"DEBUG - Initialization Error: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    root = Tk()
    application = Student(root)
    root.mainloop()
