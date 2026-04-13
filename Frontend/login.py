#frontend - Login Screen
from tkinter import *
import tkinter.messagebox
import sys
import os

# Add Backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'Backend'))
import auth_backend as auth

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Portal")
        self.root.geometry("520x360+380+150")
        self.root.config(bg="#e8eff7")
        self.root.resizable(False, False)

        # Initialize authentication database
        auth.init_auth_db()

        # Main card frame
        card = Frame(self.root, bg="white", bd=0, relief=RIDGE)
        card.place(relx=0.5, rely=0.5, anchor=CENTER, width=460, height=320)

        header = Frame(card, bg="#4b79a1", height=90)
        header.pack(fill=X)
        title = Label(header, text="Welcome Back", font=('Segoe UI', 20, 'bold'), bg="#4b79a1", fg="white")
        title.place(x=20, y=18)
        subtitle = Label(header, text="Login to access student records", font=('Segoe UI', 10), bg="#4b79a1", fg="#dbe6f2")
        subtitle.place(x=20, y=52)

        content = Frame(card, bg="white", padx=20, pady=20)
        content.pack(fill=BOTH, expand=True)

        self.lblUsername = Label(content, text="Username", font=('Segoe UI', 10, 'bold'), bg="white", fg="#284b73")
        self.lblUsername.pack(anchor=W, pady=(0, 4))
        self.txtUsername = Entry(content, font=('Segoe UI', 11), bd=0, highlightthickness=1, highlightcolor="#4b79a1", highlightbackground="#d6dce7", relief=FLAT)
        self.txtUsername.pack(fill=X, pady=(0, 12), ipady=8)

        self.lblPassword = Label(content, text="Password", font=('Segoe UI', 10, 'bold'), bg="white", fg="#284b73")
        self.lblPassword.pack(anchor=W, pady=(0, 4))
        self.txtPassword = Entry(content, font=('Segoe UI', 11), bd=0, highlightthickness=1, highlightcolor="#4b79a1", highlightbackground="#d6dce7", relief=FLAT, show="*")
        self.txtPassword.pack(fill=X, pady=(0, 16), ipady=8)

        self.btnLogin = Button(content, text="Login", font=('Segoe UI', 11, 'bold'), bg="#4b79a1", fg="white", activebackground="#3a617d", activeforeground="white", bd=0, relief=FLAT, command=self.login)
        self.btnLogin.pack(fill=X, pady=(0, 10), ipady=10)

        button_row = Frame(content, bg="white")
        button_row.pack(fill=X)

        self.btnRegister = Button(button_row, text="Register", font=('Segoe UI', 10, 'bold'), bg="#f0f3f8", fg="#4b79a1", bd=0, relief=FLAT, command=self.register)
        self.btnRegister.pack(side=LEFT, expand=True, fill=X, ipady=8, padx=(0, 6))

        self.btnExit = Button(button_row, text="Exit", font=('Segoe UI', 10, 'bold'), bg="#f0f3f8", fg="#d9534f", bd=0, relief=FLAT, command=self.root.destroy)
        self.btnExit.pack(side=RIGHT, expand=True, fill=X, ipady=8, padx=(6, 0))

    def login(self):
        username = self.txtUsername.get()
        password = self.txtPassword.get()

        if not username or not password:
            tkinter.messagebox.showerror("Error", "Please enter username and password!")
            return

        success, message, access_level = auth.authenticate_user(username, password)
        if success:
            tkinter.messagebox.showinfo("Success", message)
            self.root.destroy()
            from frontend import Student
            main_root = Tk()
            app = Student(main_root, username, access_level)
            main_root.mainloop()
        else:
            tkinter.messagebox.showerror("Error", message)

    def register(self):
        username = self.txtUsername.get()
        password = self.txtPassword.get()

        if not username or not password:
            tkinter.messagebox.showerror("Error", "Please enter username and password!")
            return

        if len(password) < 4:
            tkinter.messagebox.showerror("Error", "Password must be at least 4 characters!")
            return

        success, message = auth.register_user(username, password)
        if success:
            tkinter.messagebox.showinfo("Success", message)
            self.txtUsername.delete(0, END)
            self.txtPassword.delete(0, END)
        else:
            tkinter.messagebox.showerror("Error", message)

if __name__ == '__main__':
    root = Tk()
    login_app = LoginWindow(root)
    root.mainloop()
