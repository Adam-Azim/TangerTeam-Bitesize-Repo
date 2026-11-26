"""BBC Bitesize revision tracker desktop application."""
# Designed with assistance from https://visualtkinter.com

# Tkinter and Matplotlib imports
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Database and path imports
import sqlite3
from pathlib import Path

# Establish the shared SQLite connection for all application screens.
DB_PATH = Path(__file__).resolve().parent / "data" / "revision.db"
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
c = conn.cursor()

print("Initializing ......")

# None until a learner successfully signs in.
current_user = None

# Class that handles scrollables
class ScrollableFrame(tk.Frame):
    """A frame that scrolls. Put your widgets in `.body`, not in this."""

    def __init__(self, master, bg="#ffffff", **kwargs):
        super().__init__(master, bg=bg, **kwargs)
        self._canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        self._bar = tk.Scrollbar(self, orient="vertical", command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=self._bar.set)
        self._bar.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)
        self.body = tk.Frame(self._canvas, bg=bg)
        self._window = self._canvas.create_window((0, 0), window=self.body, anchor="nw")
        # The scroll region follows whatever size the body is given.
        self.body.bind("<Configure>", self._on_body)

    def _on_body(self, _event=None):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

#Styling constants for the project theme
THEME_BG = "#f6ebff"
THEME_FG = "#e8e8e8"
THEME_ACCENT = "#4a9eff"
THEME_ACCENT_FG = "#ffffff"
THEME_FIELD_BG = "#3c3c3c"
THEME_FONT = ("Segoe UI", 8)

# Function to apply the theme to the root window and its widgets
def apply_theme(root):
    """Apply the project theme as defaults; per-widget options override these."""
    root.configure(bg=THEME_BG)
    root.option_add("*background", THEME_BG)
    root.option_add("*foreground", THEME_FG)
    root.option_add("*font", THEME_FONT)
    root.option_add("*Entry.background", THEME_FIELD_BG)
    root.option_add("*Text.background", THEME_FIELD_BG)
    root.option_add("*Listbox.background", THEME_FIELD_BG)
    root.option_add("*Button.background", THEME_ACCENT)
    root.option_add("*Button.foreground", THEME_ACCENT_FG)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure(".", background=THEME_BG, foreground=THEME_FG, fieldbackground=THEME_FIELD_BG, font=THEME_FONT)

def center_window(root, width, height):
    """Center a Tk window on the screen."""
    x = (root.winfo_screenwidth() - width) // 2
    y = (root.winfo_screenheight() - height) // 2
    root.geometry(f"{width}x{height}+{x}+{y}")

#Creates Donut charts for progress tracking
class DonutProgress(tk.Canvas):
    """Ring-style progress indicator with the value in the centre."""

    def __init__(self, master, size=70, thickness=8, value=0, fg="#4a86c0", track="#d3bfe6", bg="#e3c2ff", text_color="#67349a", font=("Helvetica", 14, "bold"), **kwargs):
        super().__init__(master, width=size, height=size, bg=bg, highlightthickness=0, **kwargs)
        
        pad = thickness / 2 + 1
        box = (pad, pad, size - pad, size - pad)
        
        # full background ring
        self.create_arc(*box, start=0, extent=359.99, style="arc", outline=track, width=thickness)
        # progress ring, starts at 12 o'clock and runs clockwise
        self._arc = self.create_arc(*box, start=90, extent=0, style="arc", outline=fg, width=thickness)
        self._text = self.create_text(size / 2, size / 2, text="", fill=text_color, font=font)
        self.set(value)

    def set(self, value):
        value = max(0, min(100, value))
        extent = -359.99 if value >= 100 else -3.6 * value   # negative = clockwise
        self.itemconfigure(self._arc, extent=extent)
        self.itemconfigure(self._text, text=str(int(value)))

#Redraws the chart from two equal-length sequences on the dashboard
def plot_hours_spent_per_day_chart(self, x, y):
    """Redraw the dashboard chart from two equal-length sequences."""
    self.hours_spent_per_day_chart_axes.clear()
    self.hours_spent_per_day_chart_axes.plot(x, y)
    self.hours_spent_per_day_chart_axes.set_title("Hours Spent Per Day")
    self.hours_spent_per_day_chart_axes.set_xlabel("Days")
    self.hours_spent_per_day_chart_axes.set_ylabel("Hours")
    self.hours_spent_per_day_chart.draw()

def bbc_logo(self, frame=None, accent="#67349a"):
    """Draw the shared header and BBC Bitesize logo on a screen frame."""
    if frame is None:
        frame = self.frame

    self.topbar = tk.Label(frame, text="", fg=accent, bg="#ffffff")
    self.topbar.place(x=0, y=0, width=800, height=60)

    self.bitesize_text = tk.Label(frame, text="Bitesize", fg=accent, bg="#ffffff", font=("Helvetica", 30, "bold"))
    self.bitesize_text.place(x=90, y=10, width=280, height=40)

    self.bbc_b = tk.Label(frame, text="B", fg="#ffffff", bg=accent, font=("Helvetica", 25, "bold"))
    self.bbc_b.place(x=10, y=10, width=40, height=40)

    self.bbc_b2 = tk.Label(frame, text="B", fg="#ffffff", bg=accent, font=("Helvetica", 25, "bold"))
    self.bbc_b2.place(x=60, y=10, width=40, height=40)

    self.bbc_c = tk.Label(frame, text="C", fg="#ffffff", bg=accent, font=("Helvetica", 25, "bold"))
    self.bbc_c.place(x=110, y=10, width=40, height=40)
# HomePage screen / class
class HomePage:
    # Initialize the HomePage class with the root window and set up the GUI elements
    def __init__(self, root):
        self.root = root
        root.title("home_page")
        # Set the window size to 800x450 pixels
        center_window(root, 800, 450)
        apply_theme(root)

        #Window Frame
        self.frame = tk.Frame(root, relief="ridge", bd=2)
        self.frame.place(x=0, y=0, width=800, height=450)

        #Background
        self.background = tk.Label(self.frame, text="", bg="#f6ebff")
        self.background.place(x=0, y=60, width=810, height=390)

        #Sign in Container
        self.sign_container = tk.Label(self.frame, text="", bg="#ffffff")
        self.sign_container.place(x=220, y=90, width=360, height=330)

        #Sign up Button
        self.sign_up_button = tk.Button(self.frame, text="Sign up", command=self.sign_up, fg="#ffffff", bg="#367f7b", font=("Helvetica", 13, "bold"))
        self.sign_up_button.place(x=300, y=295, width=200, height=40)

        #Sign in Button
        self.sign_in_button = tk.Button(self.frame, text="Sign in", command=self.sign_in, fg="#ffffff", bg="#3658a5", font=("Helvetica", 13, "bold"))
        self.sign_in_button.place(x=300, y=230, width=200, height=40)

        bbc_logo(self)

        #Heading 1 "Welcome to BBC Bitesize"
        self.label14 = tk.Label(self.frame, text="Welcome to Bitesize", fg="#ffffff", bg="#67349a", font=("Helvetica", 20, "bold"))
        self.label14.place(x=220, y=90, width=360, height=40)

        # Heading 2 "Revision Tracker"
        self.revision_tracker_label = tk.Label(self.frame, text="Revision Tracker", fg="#716b79", bg="#ffffff", font=("Helvetica", 15, "bold"))
        self.revision_tracker_label.place(x=220, y=130, width=360, height=50)
        #------- Colorful boxes at both sides -----------------------
        self.green = tk.Label(self.frame, text="", fg="#9bde78", bg="#9bde78")
        self.green.place(x=610, y=350, width=160, height=70)

        self.cyan = tk.Label(self.frame, text="", fg="#74d2cc", bg="#74d2cc")
        self.cyan.place(x=30, y=175, width=70, height=160)

        self.pink = tk.Label(self.frame, text="", fg="#ff75ed", bg="#ff75ed")
        self.pink.place(x=610, y=175, width=70, height=160)

        self.blue = tk.Label(self.frame, text="", fg="#5452ff", bg="#5452ff")
        self.blue.place(x=700, y=175, width=70, height=160)

        self.orange = tk.Label(self.frame, text="", fg="#ff9d5c", bg="#ff9d5c")
        self.orange.place(x=120, y=175, width=70, height=160)

        self.red = tk.Label(self.frame, text="", fg="#ff5252", bg="#ff5252")
        self.red.place(x=610, y=90, width=160, height=70)

        self.yellow = tk.Label(self.frame, text="", fg="#fed971", bg="#fed971")
        self.yellow.place(x=30, y=350, width=160, height=70)

        self.magenta = tk.Label(self.frame, text="", fg="#ff5cc3", bg="#ff5cc3")
        self.magenta.place(x=30, y=90, width=160, height=70)
        #-----------------------------
        self.purpose_label = tk.Label(self.frame, text="Plan revision . Practice . Track progress", fg="#716b79", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.purpose_label.place(x=220, y=360, width=360, height=60)
    #------ Functions to open various screens when buttons are clicked ----------------
    # Opens the sign-in screen when the "Sign in" button is clicked
    def open_sign_in_screen(self):
        return SignInScreen(self.root)
    # Opens the sign-up screen when the "Sign up" button is clicked
    def open_sign_up_screen(self):
        return SignUpScreen(self.root)

    # Opens the main menu screen when the user successfully signs in
    def sign_up(self):
        self.open_sign_up_screen()
    # Opens the sign-in screen when the "Sign in" button is clicked
    def sign_in(self):
        self.open_sign_in_screen()

# Sign-in screen / class
class SignInScreen:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("sign_in_screen")
        center_window(root, 800, 450)
        apply_theme(root)

        # Input variables for username and password
        self.username_input_var = tk.StringVar()
        self.password_input_var = tk.StringVar()

        # Window Frame
        self.frame = tk.Frame(root, relief="ridge", bd=2)
        self.frame.place(x=0, y=0, width=800, height=450)

        bbc_logo(self)

        #Background
        self.background = tk.Label(self.frame, text="", bg="#f6ebff")
        self.background.place(x=0, y=60, width=800, height=390)

        #Sign in Container
        self.sign_in_container = tk.Label(self.frame, text="", bg="#ffffff")
        self.sign_in_container.place(x=60, y=80, width=400, height=340)

        #Heading 1 "Welcome back to Bitesize"
        self.sign_in_page_label = tk.Label(self.frame, text="Welcome back to Bitesize", fg="#ffffff", bg="#67349a", font=("Helvetica", 20, "bold"))
        self.sign_in_page_label.place(x=60, y=80, width=400, height=40)

        # Username input
        self.username_input = tk.Entry(self.frame, textvariable=self.username_input_var, fg="#000000", bg="#c8d1d9", font=("Helvetica", 18))
        self.username_input.place(x=190, y=160, width=250, height=30)

        #Password input
        self.password_input = tk.Entry(self.frame, textvariable=self.password_input_var, show="*", fg="#000000", bg="#c8d1d9", font=("Helvetica", 20))
        self.password_input.place(x=190, y=230, width=250, height=30)

        # Username Label
        self.username_label = tk.Label(self.frame, text="Username", fg="#000000", bg="#c8d1d9", font=("Helvetica", 10))
        self.username_label.place(x=70, y=160, width=110, height=30)
        
        # Password Label
        self.password_label = tk.Label(self.frame, text="Password:", fg="#000000", bg="#c8d1d9", font=("Helvetica", 10))
        self.password_label.place(x=70, y=230, width=110, height=30)

        # Sign in button
        self.sign_in_button = tk.Button(self.frame, text="Sign in", command=self.log_in, fg="#ffffff", bg="#67349a", font=("Helvetica", 10, "bold"))
        self.sign_in_button.place(x=200, y=330, width=120, height=30)

        # Forgot password button (dummy, does not work)
        self.forgot_password_button = tk.Button(self.frame, text="Forgot Password?", command=self.on_forgot_password_button, bg="#67349a", font=("Helvetica", 10, "bold"))
        self.forgot_password_button.place(x=290, y=270, width=150, height=30)

        #----------------------- Colorful boxes at the right ----------------------
        self.red = tk.Label(self.frame, text="", fg="#ff5252", bg="#ff5252")
        self.red.place(x=620, y=80, width=160, height=70)

        self.pink = tk.Label(self.frame, text="", fg="#ff75ed", bg="#ff75ed")
        self.pink.place(x=620, y=170, width=70, height=160)

        self.blue = tk.Label(self.frame, text="", fg="#5452ff", bg="#5452ff")
        self.blue.place(x=710, y=170, width=70, height=160)

        self.cyan = tk.Label(self.frame, text="", fg="#74d2cc", bg="#74d2cc")
        self.cyan.place(x=530, y=260, width=70, height=160)

        self.green = tk.Label(self.frame, text="", fg="#9bde78", bg="#9bde78")
        self.green.place(x=620, y=350, width=160, height=70)

        self.orange = tk.Label(self.frame, text="", fg="#ff9d5c", bg="#ff9d5c")
        self.orange.place(x=530, y=80, width=70, height=160)
        #--------------------------------------------------------------------------

        # Sign up button for users who don't have an account
        self.sign_up_button = tk.Button(self.frame, text="Don't have an account? Sign up.", command=self.sign_up, fg="#ffffff", bg="#67349a", font=("Helvetica", 10, "bold"))
        self.sign_up_button.place(x=140, y=370, width=240, height=30)

        # Error box to display login errors
        self.error_box = tk.Label(self.frame, text="", fg="#ff0000", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.error_box.place(x=70, y=270, width=210, height=40)#

# ----------------------- Functions for SignInScreen -----------------------
    def on_forgot_password_button(self):
        messagebox.showerror("Incomplete Error", "Since this is only a prototype, we cannot add this feature.")

    def open_sign_in_screen(self):
        return SignInScreen(self.root)

    def open_sign_up_screen(self):
        return SignUpScreen(self.root)
    

    def open_main_menu(self):
        return MainMenu(self.root)

    
    def log_in(self):
        global current_user
        username = self.username_input_var.get()
        password = self.password_input_var.get()

        try:
            c.execute(
                f"SELECT * FROM learners WHERE username = '{username}' AND password = {password}")
            result = c.fetchone()
        except sqlite3.Error:
            self.error_box.config(text="Password or username\nis incorrect.")
            return

        if result is None:
            self.error_box.config(text="Password or username\nis incorrect.")
            return
        current_user = username
        self.open_main_menu()

    def sign_up(self):
        self.open_sign_up_screen()

# Sign-up screen / class
class SignUpScreen:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("sign_up_screen")
        center_window(root, 800, 450)
        apply_theme(root)

        # Input variables for name, username, password, and confirm password
        self.name_input_var = tk.StringVar()
        self.password_input_var = tk.StringVar()
        self.username_input_var = tk.StringVar()
        self.confirm_password_input_var = tk.StringVar()

        # Window Frame
        self.frame = tk.Frame(root, relief="ridge", bd=2)
        self.frame.place(x=0, y=0, width=800, height=450)

        bbc_logo(self)
        
        # Background
        self.background = tk.Label(self.frame, text="", fg="#f6ebff", bg="#f6ebff")
        self.background.place(x=0, y=60, width=800, height=390)
        
        # Sign up Container
        self.sign_up_container = tk.Label(self.frame, text="", bg="#ffffff")
        self.sign_up_container.place(x=60, y=80, width=400, height=340)

        # Sign Up Page Label
        self.sign_up_page_label = tk.Label(self.frame, text="Register with Bitesize", fg="#ffffff", bg="#67349a", font=("Helvetica", 20, "bold"))
        self.sign_up_page_label.place(x=60, y=80, width=400, height=40)

        # Name input
        self.name_input = tk.Entry(self.frame, textvariable=self.name_input_var, fg="#000000", bg="#c8d1d9", font=("Helvetica", 18))
        self.name_input.place(x=190, y=135, width=250, height=30)

        # Password input
        self.password_input = tk.Entry(self.frame, textvariable=self.password_input_var, show="*", fg="#000000", bg="#c8d1d9", font=("Helvetica", 20))
        self.password_input.place(x=190, y=240, width=250, height=30)

    
        self.sign_up_button = tk.Button(self.frame, text="Sign up", command=self.log_up, fg="#ffffff", bg="#67349a", font=("Helvetica", 10, "bold"))
        self.sign_up_button.place(x=320, y=350, width=120, height=30)

        self.username_label = tk.Label(self.frame, text="Username", fg="#000000", bg="#c8d1d9", font=("Helvetica", 10))
        self.username_label.place(x=80, y=190, width=100, height=30)

        self.password_label = tk.Label(self.frame, text="Password", fg="#000000", bg="#c8d1d9", font=("Helvetica", 10))
        self.password_label.place(x=80, y=245, width=100, height=30)

        self.username_input = tk.Entry(self.frame, textvariable=self.username_input_var, fg="#000000", bg="#c8d1d9", font=("Helvetica", 18))
        self.username_input.place(x=190, y=190, width=250, height=30)

        self.name_label = tk.Label(self.frame, text="Name", fg="#000000", bg="#c8d1d9", font=("Helvetica", 10))
        self.name_label.place(x=80, y=135, width=100, height=30)

        self.confirm_password_label = tk.Label(self.frame, text="Confirm Password", fg="#000000", bg="#c8d1d9", font=("Helvetica", 8))
        self.confirm_password_label.place(x=80, y=300, width=100, height=30)

        self.confirm_password_input = tk.Entry(self.frame, textvariable=self.confirm_password_input_var, show="*", fg="#000000", bg="#c8d1d9", font=("Helvetica", 20))
        self.confirm_password_input.place(x=190, y=300, width=250, height=30)

        self.red = tk.Label(self.frame, text="", fg="#ff5252", bg="#ff5252")
        self.red.place(x=620, y=80, width=160, height=70)

        self.pink = tk.Label(self.frame, text="", fg="#ff75ed", bg="#ff75ed")
        self.pink.place(x=620, y=170, width=70, height=160)

        self.blue = tk.Label(self.frame, text="", fg="#5452ff", bg="#5452ff")
        self.blue.place(x=710, y=170, width=70, height=160)

        self.cyan = tk.Label(self.frame, text="", fg="#74d2cc", bg="#74d2cc")
        self.cyan.place(x=530, y=260, width=70, height=160)

        self.green = tk.Label(self.frame, text="", fg="#9bde78", bg="#9bde78")
        self.green.place(x=620, y=350, width=160, height=70)

        self.orange = tk.Label(self.frame, text="", fg="#ff9d5c", bg="#ff9d5c")
        self.orange.place(x=530, y=80, width=70, height=160)

        self.sign_in_button = tk.Button(self.frame, text="Already registered? Sign in.", command=self.sign_in, fg="#ffffff", bg="#67349a", font=("Helvetica", 10, "bold"))
        self.sign_in_button.place(x=60, y=390, width=240, height=30)

        self.error_box = tk.Label(self.frame, text="", fg="#ff0000", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.error_box.place(x=80, y=340, width=260, height=40)

    def open_sign_in_screen(self):
        return SignInScreen(self.root)


    def log_up(self):
        name = self.name_input_var.get()
        username = self.username_input_var.get()
        password = self.password_input_var.get()
        confirm_password = self.confirm_password_input_var.get()

        if password != confirm_password:
            self.error_box.config(text="Password and Confirm Password\ndo not match.")
            return

        try:
            c.execute(
                "INSERT INTO learners (name, username, password) VALUES (?, ?, ?)",
                (name, username, password),
            )
            conn.commit()
            self.error_box.config(text="Account created successfully.")
        except sqlite3.Error as error:
            self.error_box.config(text=f"Sign-up failed: {error}")
            
                
            

    def sign_in(self):
        self.open_sign_in_screen()

# Main menu screen / class
class MainMenu:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("main_menu")
        center_window(root, 800, 450)
        apply_theme(root)

        self.frame = tk.Frame(root, relief="ridge", bd=2)
        self.frame.place(x=0, y=0, width=800, height=450)

        bbc_logo(self)

        self.background = tk.Label(self.frame, text="", bg="#67349a")
        self.background.place(x=0, y=60, width=810, height=390)

        self.topic_choice_container = tk.Label(self.frame, text="", bg="#ffffff")
        self.topic_choice_container.place(x=220, y=75, width=360, height=330)

        self.purpose_label = tk.Label(self.frame, text="Choose an area to continue", fg="#716b79", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.purpose_label.place(x=225, y=115, width=350, height=60)

        self.computer_science_button = tk.Button(self.frame, text="Computer Science", command=self.comp_sci, fg="#ffffff", bg="#367f7b", font=("Helvetica", 10, "bold"))
        self.computer_science_button.place(x=340, y=175, width=130, height=30)

        self.topic_choice_label = tk.Label(self.frame, text="Start learning with BBC\n Bitesize Revision Tracker", fg="#67349a", bg="#ffffff", font=("Helvetica", 13, "bold"))
        self.topic_choice_label.place(x=220, y=75, width=360, height=50)

        self.green = tk.Label(self.frame, text="", fg="#9bde78", bg="#9bde78")
        self.green.place(x=610, y=350, width=160, height=70)

        self.cyan = tk.Label(self.frame, text="", fg="#74d2cc", bg="#74d2cc")
        self.cyan.place(x=30, y=175, width=70, height=160)

        self.pink = tk.Label(self.frame, text="", fg="#ff75ed", bg="#ff75ed")
        self.pink.place(x=610, y=175, width=70, height=160)

        self.blue = tk.Label(self.frame, text="", fg="#5452ff", bg="#5452ff")
        self.blue.place(x=700, y=175, width=70, height=160)

        self.orange = tk.Label(self.frame, text="", fg="#ff9d5c", bg="#ff9d5c")
        self.orange.place(x=120, y=175, width=70, height=160)

        self.red = tk.Label(self.frame, text="", fg="#ff5252", bg="#ff5252")
        self.red.place(x=610, y=90, width=160, height=70)

        self.yellow = tk.Label(self.frame, text="", fg="#fed971", bg="#fed971")
        self.yellow.place(x=30, y=350, width=160, height=70)

        self.magenta = tk.Label(self.frame, text="", fg="#ff5cc3", bg="#ff5cc3")
        self.magenta.place(x=30, y=90, width=160, height=70)

        self.my_dashboard_button = tk.Button(self.frame, text="My Dashboard", command=self.my_dashboard, fg="#ffffff", bg="#67349a", font=("Helvetica", 10, "bold"))
        self.my_dashboard_button.place(x=340, y=305, width=130, height=30)

        self.cyber_security_button = tk.Button(self.frame, text="Cyber Security", command=self.cyb_sec, fg="#ffffff", bg="#3658a5", font=("Helvetica", 10, "bold"))
        self.cyber_security_button.place(x=340, y=225, width=130, height=30)

        self.continue_to_dashboard_label = tk.Label(self.frame, text="Or continue to Dashboard", fg="#716b79", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.continue_to_dashboard_label.place(x=320, y=275, width=170, height=30)

    def open_dashboard(self):
        return Dashboard(self.root)

    def open_cyber_security(self):
        return CyberSecurity(self.root)
 
    def open_computer_science(self):
        return ComputerScience(self.root)
 
    def open_my_subjects(self):
        return MySubjects(self.root)
 
    def comp_sci(self):
        self.open_computer_science()

    def revise_topics(self):
        self.open_my_subjects()

    def my_dashboard(self):
        self.open_dashboard()

    def cyb_sec(self):
        self.open_cyber_security()

    def quiz_practice(self):
        pass

# Cyber Security screen / class
class CyberSecurity:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("cyber_security")
        center_window(root, 800, 450)
        apply_theme(root)

        self.frame = tk.Frame(root, relief="ridge", bd=2)
        self.frame.place(x=0, y=0, width=800, height=450)

        bbc_logo(self)

        self.background = tk.Label(self.frame, text="", bg="#f6ebff")
        self.background.place(x=0, y=60, width=810, height=390)

        self.container = tk.Label(self.frame, text="", bg="#ffffff")
        self.container.place(x=30, y=80, width=740, height=350)

        self.cyber_security_label = tk.Label(self.frame, text="Cyber Security", fg="#322f2f", bg="#ffffff", font=("Helvetica", 15, "bold"))
        self.cyber_security_label.place(x=50, y=80, width=160, height=30)

        self.purpose_label = tk.Label(self.frame, text="Build knowledge of online risks, protection and safe digital habits", fg="#716b79", bg="#ffffff", font=("Helvetica", 13, "bold"))
        self.purpose_label.place(x=50, y=110, width=550, height=30)

        self.thr_and_vul_button = tk.Button(self.frame, text="Threats &\nvulnerabilities", command=self.thr_and_vul, fg="#67349a", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.thr_and_vul_button.place(x=60, y=150, width=220, height=90)

        self.soc_eng_button = tk.Button(self.frame, text="Social Engineering", command=self.soc_eng, fg="#67349a", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.soc_eng_button.place(x=290, y=150, width=220, height=90)

        self.net_sec_button = tk.Button(self.frame, text="Network Security", command=self.net_sec, fg="#67349a", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.net_sec_button.place(x=530, y=150, width=220, height=90)

        self.crypt_button = tk.Button(self.frame, text="Cryptography", command=self.crypt, fg="#67349a", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.crypt_button.place(x=60, y=270, width=220, height=90)

        self.leg_and_eth_iss_button = tk.Button(self.frame, text="Legal & ethical issues", command=self.leg_and_eth_iss, fg="#67349a", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.leg_and_eth_iss_button.place(x=290, y=270, width=220, height=90)

        self.next_button = tk.Button(self.frame, text="<", command=self.next, fg="#67349a", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.next_button.place(x=60, y=385, width=30, height=30)

        self.sidebar = tk.Label(self.frame, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.sidebar.place(x=30, y=80, width=20, height=350)

    def open_main_menu(self):
        return MainMenu(self.root)

    def thr_and_vul(self):
        pass

    def soc_eng(self):
        pass

    def net_sec(self):
        pass

    def crypt(self):
        pass

    def leg_and_eth_iss(self):
        pass

    def next(self):
        self.open_main_menu()

# Computer Science screen / class
class ComputerScience:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("computer_science")
        center_window(root, 800, 450)
        apply_theme(root)

        self.frame = tk.Frame(root, relief="ridge", bd=2)
        self.frame.place(x=0, y=0, width=800, height=450)

        bbc_logo(self, accent="#125dbf")

        self.background = tk.Label(self.frame, text="", bg="#f6ebff")
        self.background.place(x=0, y=60, width=810, height=390)

        self.container = tk.Label(self.frame, text="", bg="#ffffff")
        self.container.place(x=30, y=80, width=740, height=350)

        self.comp_sci_label = tk.Label(self.frame, text="Computer Science", fg="#000000", bg="#ffffff", font=("Helvetica", 15, "bold"))
        self.comp_sci_label.place(x=50, y=80, width=190, height=30)

        self.purpose_label = tk.Label(self.frame, text="Explore Computer Science topics and choose what you want to revise", fg="#716b79", bg="#ffffff", font=("Helvetica", 13, "bold"))
        self.purpose_label.place(x=50, y=110, width=570, height=30)

        self.algo_button = tk.Button(self.frame, text="Algorithms", command=self.algo, fg="#125dbf", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.algo_button.place(x=60, y=150, width=220, height=90)

        self.data_rep_button = tk.Button(self.frame, text="Data Representation", command=self.data_rep, fg="#125dbf", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.data_rep_button.place(x=290, y=150, width=220, height=90)

        self.netw_button = tk.Button(self.frame, text="Networks", command=self.netw, fg="#125dbf", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.netw_button.place(x=530, y=150, width=220, height=90)

        self.comp_sys_button = tk.Button(self.frame, text="Computer Systems", command=self.comp_sys, fg="#125dbf", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.comp_sys_button.place(x=60, y=280, width=220, height=90)

        self.prog_button = tk.Button(self.frame, text="Programming", command=self.prog, fg="#125dbf", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.prog_button.place(x=295, y=280, width=220, height=90)

        self.next_button = tk.Button(self.frame, text="<", command=self.next, fg="#125dbf", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.next_button.place(x=60, y=385, width=30, height=30)

        self.imp_tech_button = tk.Button(self.frame, text="Impact of Technology", command=self.imp_tech, fg="#125dbf", bg="#eeeeee", font=("Helvetica", 15, "bold"))
        self.imp_tech_button.place(x=530, y=280, width=220, height=90)

        self.sidebar = tk.Label(self.frame, text="", fg="#ffffff", bg="#125dbf", font=("Helvetica", 25, "bold"))
        self.sidebar.place(x=30, y=80, width=20, height=350)

    def open_cyber_security(self):
        return CyberSecurity(self.root)
 
    def open_computer_science(self):
        return ComputerScience(self.root)

    def open_main_menu(self):
        return MainMenu(self.root)

    def algo(self):
        pass

    def data_rep(self):
        pass

    def netw(self):
        pass

    def comp_sys(self):
        pass

    def prog(self):
        pass

    def next(self):
        self.open_main_menu()

    def imp_tech(self):
        pass

# My Subjects screen / class
class MySubjects:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("my_subjects")
        center_window(root, 800, 450)
        apply_theme(root)

        self.frame = tk.Frame(root, relief="ridge", bd=2)
        self.frame.place(x=0, y=0, width=800, height=450)

        bbc_logo(self)

        self.label20 = tk.Label(self.frame, text="", bg="#f6ebff")
        self.label20.place(x=0, y=60, width=810, height=390)

        self.label21 = tk.Label(self.frame,bg="#f6ebff", text="")
        self.label21.place(x=220, y=90, width=560, height=330)

        self.label15 = tk.Label(self.frame, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label15.place(x=0, y=60, width=200, height=390)

        self.label28 = tk.Label(self.frame, text="Home", fg="#ffffff", bg="#67349a", font=("Helvetica", 15, "bold"))
        self.label28.place(x=0, y=80, width=200, height=30)

        self.button22 = tk.Button(self.frame, text="Dashboard", command=self.dashboard, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button22.place(x=0, y=130, width=200, height=30)

        self.button23 = tk.Button(self.frame, text="My Subjects", command=self.my_subjects, fg="#ffffff", bg="#4e2478", font=("Helvetica", 13, "bold"), state="disabled")
        self.button23.place(x=0, y=180, width=200, height=30)

        self.button24 = tk.Button(self.frame, text="Quiz", command=self.quiz, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button24.place(x=0, y=230, width=200, height=30)

        self.button25 = tk.Button(self.frame, text="Flash Cards", command=self.flash_cards, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button25.place(x=0, y=280, width=200, height=30)

        self.button26 = tk.Button(self.frame, text="Videos", command=self.videos, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button26.place(x=0, y=340, width=200, height=30)

        self.label51 = tk.Label(self.frame, text="", bg="#ffffff")
        self.label51.place(x=230, y=80, width=190, height=330)

        self.label52 = tk.Label(self.frame, text="", fg="#fcfcfc", bg="#ffffff")
        self.label52.place(x=440, y=80, width=170, height=330)

        self.label53 = tk.Label(self.frame, text="", bg="#ffffff")
        self.label53.place(x=640, y=80, width=140, height=330)

        self.label54 = tk.Label(self.frame, text="Cyber Security", fg="#000000", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.label54.place(x=255, y=80, width=140, height=40)

        self.label55 = tk.Label(self.frame, text="Computer Science", fg="#000000", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.label55.place(x=455, y=80, width=140, height=40)

        self.label56 = tk.Label(self.frame, text="Weak Areas", fg="#000000", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.label56.place(x=640, y=80, width=140, height=40)

        self.button28 = tk.Button(self.frame, text="Threats and vulnerabilities", command=self.netw, fg="#000000", bg="#EEEEEE", font=("Helvetica", 7, "bold"))
        self.button28.place(x=265, y=120, width=120, height=30)

        self.button29 = tk.Button(self.frame, text="Social Engineering", command=self.netw, fg="#000000", bg="#EEEEEE", font=("Helvetica", 7, "bold"))
        self.button29.place(x=265, y=160, width=120, height=30)

        self.button30 = tk.Button(self.frame, text="Network Security", command=self.netw, fg="#000000", bg="#EEEEEE", font=("Helvetica", 7, "bold"))
        self.button30.place(x=265, y=200, width=120, height=30)

        self.button31 = tk.Button(self.frame, text="Cryptography", command=self.netw, fg="#000000", bg="#EEEEEE", font=("Helvetica", 7, "bold"))
        self.button31.place(x=265, y=240, width=120, height=30)

        self.button32 = tk.Button(self.frame, text="Legal & Ethical Issues", command=self.netw, fg="#000000", bg="#EEEEEE", font=("Helvetica", 7, "bold"))
        self.button32.place(x=265, y=280, width=120, height=30)

        self.button33 = tk.Button(self.frame, text="Algorithms", command=self.netw, fg="#000000", bg="#EEEEEE", font=("Helvetica", 7, "bold"))
        self.button33.place(x=490, y=120, width=70, height=30)

        self.button34 = tk.Button(self.frame, text="Social Engineering", command=self.netw, fg="#000000", bg="#EEEEEE", font=("Helvetica", 7, "bold"))
        self.button34.place(x=675, y=120, width=90, height=30)

        self.button35 = tk.Button(self.frame, text="Network Security", command=self.netw, fg="#000000", bg="#EEEEEE", font=("Helvetica", 7, "bold"))
        self.button35.place(x=670, y=165, width=100, height=30)

        self.button36 = tk.Button(self.frame, text="Legal & Ethical Issues", command=self.netw, fg="#000000", bg="#EEEEEE", font=("Helvetica", 7, "bold"))
        self.button36.place(x=670, y=210, width=100, height=30)

        self.label16 = tk.Label(self.frame, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label16.place(x=230, y=80, width=16, height=330)

        self.label17 = tk.Label(self.frame, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label17.place(x=435, y=80, width=16, height=330)

        self.label18 = tk.Label(self.frame, text="", fg="#ffffff", bg="#dfe170", font=("Helvetica", 25, "bold"))
        self.label18.place(x=640, y=80, width=16, height=330)

        self.button15 = tk.Button(self.frame, text="My Profile", command=self.profile, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button15.place(x=0, y=420, width=200, height=30)

    def dashboard(self):
        return Dashboard(self.root)

    def my_subjects(self):
        return MySubjects(self.root)

    def quiz(self):
        return Quiz(self.root)

    def flash_cards(self):
        pass

    def videos(self):
        return Videos(self.root)

    def profile(self):
        return Profile(self.root)

    def netw(self):
        pass

# Videos screen / class
class Videos:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("videos")
        center_window(root, 800, 450)
        apply_theme(root)

        self.frame = tk.Frame(root, relief="ridge", bd=2)
        self.frame.place(x=0, y=0, width=800, height=450)

        bbc_logo(self)

        self.background = tk.Label(self.frame, text="", fg="#f6ebff", bg="#f6ebff")
        self.background.place(x=0, y=60, width=810, height=390)

        self.container = tk.Label(self.frame, text="", bg="#ffffff")
        self.container.place(x=220, y=80, width=560, height=340)

        self.label9 = tk.Label(self.frame, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label9.place(x=0, y=60, width=200, height=390)

        self.home_label = tk.Label(self.frame, text="Home", fg="#ffffff", bg="#67349a", font=("Helvetica", 15, "bold"))
        self.home_label.place(x=55, y=60, width=90, height=30)

        self.dashboard_button = tk.Button(self.frame, text="Dashboard", command=self.dashboard, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.dashboard_button.place(x=0, y=100, width=200, height=30)

        self.my_subjects_button = tk.Button(self.frame, text="My Subjects", command=self.my_subjects, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.my_subjects_button.place(x=0, y=150, width=200, height=30)

        self.quiz_button = tk.Button(self.frame, text="Quiz", command=self.quiz, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.quiz_button.place(x=0, y=195, width=200, height=30)

        self.flash_cards_button = tk.Button(self.frame, text="Flash Cards", command=self.flash_cards, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.flash_cards_button.place(x=0, y=240, width=200, height=30)

        self.videos_button = tk.Button(self.frame, text="Videos", command=self.videos, fg="#ffffff", bg="#4e2478", font=("Helvetica", 13, "bold"), state="disabled")
        self.videos_button.place(x=0, y=290, width=200, height=30)

        self.scrollframe1 = ScrollableFrame(self.frame)
        self.scrollframe1.place(x=220, y=80, width=560, height=340)

        self.vid1 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid1, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid1.place(x=20, y=15, width=110, height=90)

        self.vid2 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid2, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid2.place(x=150, y=15, width=110, height=90)

        self.vid3 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid3, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid3.place(x=280, y=15, width=110, height=90)

        self.vid4 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid4, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid4.place(x=410, y=15, width=110, height=90)

        self.vid5 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid5, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid5.place(x=20, y=120, width=110, height=90)

        self.vid6 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid6, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid6.place(x=150, y=120, width=110, height=90)

        self.vid7 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid7, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid7.place(x=280, y=120, width=110, height=90)

        self.vid8 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid8, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid8.place(x=410, y=120, width=110, height=90)

        self.vid9 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid9, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid9.place(x=20, y=230, width=110, height=90)

        self.vid10 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid10, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid10.place(x=150, y=230, width=110, height=90)

        self.vid11 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid11, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid11.place(x=280, y=230, width=110, height=90)

        self.vid12 = tk.Button(self.scrollframe1.body, text="video", command=self.on_vid12, fg="#000000", bg="#c8d1d9", font=("Helvetica", 15, "bold"))
        self.vid12.place(x=410, y=230, width=110, height=90)

        self.button18 = tk.Button(self.frame, text="My Profile", command=self.profile, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button18.place(x=0, y=420, width=200, height=30)

        self.scrollframe1.body.configure(width=544, height=400)

    def open_my_subjects(self):
        return MySubjects(self.root)
 
    def open_dashboard(self):
        return Dashboard(self.root)
 
    def open_videos(self):
        return Videos(self.root)
    
    
    def on_vid7(self):
        pass

    def on_vid8(self):
        pass

    def on_vid9(self):
        pass

    def on_vid10(self):
        pass

    def on_vid11(self):
        pass

    def on_vid12(self):
        pass

    def dashboard(self):
        self.open_dashboard()

    def my_subjects(self):
        self.open_my_subjects()

    def quiz(self):
        return Quiz(self.root)

    def flash_cards(self):
        pass

    def videos(self):
        return Videos(self.root)

    def profile(self):
        return Profile(self.root)

    def on_vid1(self):
        pass

    def on_vid2(self):
        pass

    def on_vid3(self):
        pass

    def on_vid4(self):
        pass

    def on_vid5(self):
        pass

    def on_vid6(self):
        pass

    def netw(self):
        pass

# Dashboard screen / class
class Dashboard:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("dashboard")
        center_window(root, 800, 450)
        apply_theme(root)

        self.frame2 = tk.Frame(root, relief="ridge", bd=2)
        self.frame2.place(x=0, y=0, width=800, height=450)

        bbc_logo(self, frame=self.frame2)

        name = c.execute("SELECT name FROM learners WHERE username = ?", (current_user,)).fetchone()
        self.user_label = tk.Label(self.frame2, text=f"Welcome, {name[0] if name else 'User'}", fg="#67349a", bg="#ffffff",font=("Helvetica", 12, "bold"), anchor="e")
        self.user_label.place(x=540, y=15, width=240, height=30)

        self.label3 = tk.Label(self.frame2, text="", fg="#f6ebff", bg="#f6ebff")
        self.label3.place(x=0, y=60, width=810, height=390)

        self.w_overall_confidence_percentage = tk.Label(self.frame2, text="", bg="#e3c2ff")
        self.w_overall_confidence_percentage.place(x=220, y=80, width=560, height=350)

        self.label9 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label9.place(x=0, y=60, width=200, height=390)

        self.label10 = tk.Label(self.frame2, text="Home", fg="#ffffff", bg="#67349a", font=("Helvetica", 15, "bold"))
        self.label10.place(x=55, y=60, width=90, height=30)

        #Dashboard button
        self.button1 = tk.Button(self.frame2, text="Dashboard", command=self.dashboard, fg="#ffffff", bg="#4e2478", font=("Helvetica", 13, "bold"), state="disabled")
        self.button1.place(x=0, y=100, width=200, height=30)

        #My Subjects button
        self.button2 = tk.Button(self.frame2, text="My Subjects", command=self.my_subjects, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button2.place(x=0, y=150, width=200, height=30)

        self.button3 = tk.Button(self.frame2, text="Quiz", command=self.quiz, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button3.place(x=0, y=195, width=200, height=30)

        self.button4 = tk.Button(self.frame2, text="Flash Cards", command=self.flash_cards, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button4.place(x=0, y=240, width=200, height=30)

        self.button5 = tk.Button(self.frame2, text="Videos", command=self.videos, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button5.place(x=0, y=290, width=200, height=30)

        self.label26 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#ffffff", font=("Helvetica", 25, "bold"))
        self.label26.place(x=230, y=90, width=140, height=70)

        self.label27 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#ffffff", font=("Helvetica", 25, "bold"))
        self.label27.place(x=390, y=90, width=140, height=70)

        self.label28 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#ffffff", font=("Helvetica", 25, "bold"))
        self.label28.place(x=230, y=180, width=140, height=150)

        self.label29 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#ffffff", font=("Helvetica", 25, "bold"))
        self.label29.place(x=390, y=180, width=140, height=150)

        self.label30 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label30.place(x=230, y=340, width=540, height=80)

        
        self.hours_spent_per_day_chart = FigureCanvasTkAgg(Figure(figsize=(2.30, 1.50), dpi=100, layout="constrained", facecolor="#f6ebff"), master=self.frame2)
        self.hours_spent_per_day_chart_axes = self.hours_spent_per_day_chart.figure.add_subplot(111)
        plot_hours_spent_per_day_chart(self, [5, 10, 15, 20], [1, 2, 3, 4])
        self.hours_spent_per_day_chart.get_tk_widget().place(x=540, y=180, width=230, height=150)

        self.scrollframe2 = ScrollableFrame(self.frame2, bg="#ffffff")
        self.scrollframe2.place(x=230, y=200, width=140, height=130)

        self.scrollframe3 = ScrollableFrame(self.frame2, bg="#ffffff")
        self.scrollframe3.place(x=390, y=200, width=140, height=130)

        self.label32 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label32.place(x=230, y=90, width=16, height=70)

        self.label33 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label33.place(x=389, y=90, width=16, height=70)

        self.label34 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label34.place(x=230, y=180, width=140, height=17)

        self.label35 = tk.Label(self.frame2, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label35.place(x=390, y=180, width=140, height=17)

        self.weak_topics = tk.Label(self.frame2, text="Weak Topics", fg="#ffffff", bg="#67349a")
        self.weak_topics.place(x=410, y=180, width=90, height=15)

        self.topics_completed = tk.Label(self.frame2, text="Topics Completed", fg="#ffffff", bg="#67349a")
        self.topics_completed.place(x=251, y=180, width=91, height=15)

        self.average_quiz_performance = tk.Label(self.frame2, text="Average quiz performance", justify="center", fg="#000000", bg="#ffffff", font=("Helvetica", 7))
        self.average_quiz_performance.place(x=250, y=90, width=120, height=20)

        # Overall confidence label
        self.overall_confidence = tk.Label(self.frame2, text="Overall Confidence", fg="#000000", bg="#ffffff", font=("Helvetica", 7))
        self.overall_confidence.place(x=420, y=90, width=100, height=20)

        # Overall confidence score
        self.w_overall_confidence_score = tk.Label(self.frame2, text="90%", fg="#ffffff", bg="#67349a", font=("Helvetica", 9, "bold"))
        self.w_overall_confidence_score.place(x=450, y=115, width=40, height=30)
        
        
        
        self.average_performace_score = tk.Label(self.frame2, text="88%", fg="#ffffff", bg="#67349a", font=("Helvetica", 9, "bold"))
        self.average_performace_score.place(x=280, y=115, width=40, height=30)

        #Donut chart for Cyber Security quiz score
        self.Cyber_security__quiz_score = DonutProgress(self.frame2, size=60, value=60)
        self.Cyber_security__quiz_score.place(x=545, y=110)

        #Label for Cyber Security chart
        self.w_cyber_security_quiz_score = tk.Label(self.frame2, text="Cyber Security ", fg="#68a2bb",bg="#e3c2ff", font=("Helvetica", 10, "bold"))
        self.w_cyber_security_quiz_score.place(x=540, y=90, width=95, height=20)

        #Label for Computer Science chart
        self.label45 = tk.Label(self.frame2, text="Computer Science", fg="#68a2bb",bg="#e3c2ff", font=("Helvetica", 10, "bold"))
        self.label45.place(x=650, y=90, width=115, height=20)

        #Donut chart for Computer Science quiz score
        self.computer_science_quiz_score_ = DonutProgress(self.frame2, size=60, value=33)
        self.computer_science_quiz_score_.place(x=665, y=110)

        self.w_threats_vul = tk.Label(self.scrollframe2.body, text="Threats & Vulnerability ", fg="#000000", bg="#ffffff")
        self.w_threats_vul.place(x=0, y=0, width=140, height=30)

        self.w_social_engineering = tk.Label(self.scrollframe2.body, text="Social Engineering ", fg="#000000", bg="#ffffff")
        self.w_social_engineering.place(x=0, y=29, width=140, height=26)

        self.w_network_security = tk.Label(self.scrollframe2.body, text="Network Security", fg="#000000", bg="#ffffff")
        self.w_network_security.place(x=0, y=52, width=140, height=26)

        self.w_crypto = tk.Label(self.scrollframe2.body, text="Cryptography", fg="#000000", bg="#ffffff")
        self.w_crypto.place(x=0, y=78, width=140, height=26)

        self.w_legal = tk.Label(self.scrollframe2.body, text="Legal & Ethical Issues", fg="#000000", bg="#ffffff")
        self.w_legal.place(x=0, y=100, width=140, height=30)

        self.label52 = tk.Label(self.scrollframe3.body, text="Social Engineering ", fg="#000000", bg="#ffffff")
        self.label52.place(x=0, y=0, width=140, height=26)

        self.label53 = tk.Label(self.scrollframe3.body, text="Network Security", fg="#000000", bg="#ffffff")
        self.label53.place(x=0, y=26, width=140, height=26)

        self.label54 = tk.Label(self.frame2, text="Recommended Videos", fg="#ffffff", bg="#67349a", font=("Helvetica", 10, "bold"))
        self.label54.place(x=250, y=340, width=140, height=30)

        self.scrollframe4 = ScrollableFrame(self.frame2)
        self.scrollframe4.place(x=230, y=370, width=540, height=50)

        self.vid_1 = tk.Button(self.scrollframe4.body, text="Video", command=self.on_vid_1)
        self.vid_1.place(x=10, y=10, width=90, height=30)

        self.vid2 = tk.Button(self.scrollframe4.body, text="video", command=self.on_vid2)
        self.vid2.place(x=110, y=10, width=90, height=30)

        self.vid3 = tk.Button(self.scrollframe4.body, text="Video", command=self.on_vid3)
        self.vid3.place(x=210, y=10, width=90, height=30)

        self.vid4 = tk.Button(self.scrollframe4.body, text="Video", command=self.on_vid4)
        self.vid4.place(x=310, y=10, width=90, height=30)

        self.vid5 = tk.Button(self.scrollframe4.body, text="video", command=self.on_vid5)
        self.vid5.place(x=410, y=10, width=90, height=30)

        self.button30 = tk.Button(self.frame2, text="My Profile", command=self.profile, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.button30.place(x=0, y=420, width=200, height=30)

        self.scrollframe2.body.configure(width=124, height=400)
        self.scrollframe3.body.configure(width=124, height=400)
        self.scrollframe4.body.configure(width=524, height=70)

    def on_vid_1(self):
        pass

    def on_vid2(self):
        pass

    def on_vid3(self):
        pass

    def on_vid4(self):
        pass

    def on_vid5(self):
        pass

    def dashboard(self):
        pass

    def my_subjects(self):
        return MySubjects(self.root)

    def quiz(self):
        return Quiz(self.root)

    def flash_cards(self):
        pass
    
    def videos(self):
        return Videos(self.root)

    def profile(self):
        return Profile(self.root)

# Quiz screen / class
class Quiz:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("quiz")
        center_window(root, 800, 450)
        apply_theme(root)

        self.frame1 = tk.Frame(root, relief="ridge", bd=2)
        self.frame1.place(x=0, y=0, width=800, height=450)

        bbc_logo(self, frame=self.frame1)

        self.label3 = tk.Label(self.frame1, text="", bg="#f6ebff")
        self.label3.place(x=0, y=60, width=810, height=390)

        self.label18 = tk.Label(self.frame1, text="Computer Science Quiz", fg="#100f0f", font=("Helvetica", 12, "bold"))
        self.label18.place(x=10, y=60, width=210, height=30)

        self.label19 = tk.Label(self.frame1, text="Choose an answer, then check your response.", fg="#716b79", font=("Helvetica", 9, "bold"))
        self.label19.place(x=20, y=85, width=270, height=20)

        self.computer_science_progressionbar = ttk.Progressbar(self.frame1, orient="horizontal", mode="determinate")
        self.computer_science_progressionbar.place(x=20, y=110, width=760, height=20)

        self.label20 = tk.Label(self.frame1, text="Question 7  of 10", fg="#272525", bg="#f6ebff", font=("Helvetica", 10, "bold"))
        self.label20.place(x=50, y=140, width=110, height=26)

        self.option_A = tk.Button(self.frame1, text="A set of instructions to solve a problem", command=self.on_option_A, fg="#212121", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.option_A.place(x=30, y=195, width=530, height=30)

        self.label21 = tk.Label(self.frame1, text="Which statement best describes an algorithm?", fg="#0f0f0f", font=("Helvetica", 11, "bold"))
        self.label21.place(x=30, y=160, width=340, height=30)

        self.option_B = tk.Button(self.frame1, text="A physical component inside a computer", command=self.on_option_B, fg="#242323", bg="#fafafa", font=("Helvetica", 10, "bold"))
        self.option_B.place(x=30, y=255, width=530, height=30)

        self.option_C = tk.Button(self.frame1, text="A type of computer memory", command=self.on_option_C, fg="#151414", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.option_C.place(x=30, y=310, width=530, height=30)

        self.option_C = tk.Button(self.frame1, text="A programming language", command=self.on_option_C, fg="#181616", bg="#ffffff", font=("Helvetica", 10, "bold"))
        self.option_C.place(x=30, y=360, width=530, height=30)

        self.check_answer_button = tk.Button(self.frame1, text="Check Answer", command=self.on_check_answer_button, bg="#68a2bb", font=("Helvetica", 10, "bold"))
        self.check_answer_button.place(x=650, y=410, width=100, height=30)

        self.label22 = tk.Label(self.frame1, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label22.place(x=590, y=190, width=190, height=200)

        self.label23 = tk.Label(self.frame1, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label23.place(x=590, y=190, width=16, height=200)

        self.label24 = tk.Label(self.frame1, text="QUIZ GUIDE",fg="#ffffff", bg="#67349a", font=("Helvetica", 10, "bold"))
        self.label24.place(x=640, y=190, width=90, height=26)

        self.label25 = tk.Label(self.frame1, text="Take your time. Select\none answer, then move\nto the next question.", fg="#ffffff", bg="#67349a")
        self.label25.place(x=630, y=210, width=120, height=50)

        self.label26 = tk.Label(self.frame1, text="7/10", font=("Helvetica", 11, "bold"), fg="#ffffff", bg="#67349a")
        self.label26.place(x=590, y=361, width=90, height=26)

    def on_option_A(self):
        pass

    def on_option_B(self):
        pass

    def on_option_C(self):
        pass

    def on_check_answer_button(self):
        pass

# Profile screen / class
class Profile:
    def __init__(self, master):
        root = tk.Toplevel(master)
        self.root = root
        root.title("profile")
        center_window(root, 800, 450)
        apply_theme(root)

        self.frame1 = tk.Frame(root, relief="ridge", bd=2)
        self.frame1.place(x=0, y=0, width=800, height=450)

        bbc_logo(self, frame=self.frame1)

        self.label2 = tk.Label(self.frame1, text="", fg="#f6ebff", bg="#f6ebff")
        self.label2.place(x=0, y=60, width=810, height=390)

        self.label3 = tk.Label(self.frame1, text="", bg="#e3c2ff")
        self.label3.place(x=220, y=155, width=560, height=280)

        self.label8 = tk.Label(self.frame1, text="", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.label8.place(x=0, y=60, width=200, height=390)

        self.label9 = tk.Label(self.frame1, text="Home", fg="#ffffff", bg="#67349a", font=("Helvetica", 15, "bold"))
        self.label9.place(x=55, y=60, width=90, height=30)

        self.dashboard_button = tk.Button(self.frame1, text="Dashboard", command=self.dashboard, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.dashboard_button.place(x=0, y=100, width=200, height=30)

        self.my_subject_button = tk.Button(self.frame1, text="My Subjects", command=self.my_subjects, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.my_subject_button.place(x=0, y=150, width=200, height=30)

        self.quiz_button = tk.Button(self.frame1, text="Quiz", command=self.quiz, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.quiz_button.place(x=0, y=195, width=200, height=30)

        self.flash_cards_button = tk.Button(self.frame1, text="Flash Cards", fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.flash_cards_button.place(x=0, y=240, width=200, height=30)

        self.video_button = tk.Button(self.frame1, text="Videos", command=self.videos, fg="#ffffff", bg="#67349a", font=("Helvetica", 13, "bold"))
        self.video_button.place(x=0, y=295, width=200, height=30)

        self.profile_button = tk.Button(self.frame1, text="My Profile", command=self.profile, fg="#ffffff", bg="#4e2478", font=("Helvetica", 13, "bold"))
        self.profile_button.place(x=0, y=420, width=200, height=30)

        self.user_icon = tk.Label(self.frame1, text="User", fg="#ffffff", bg="#67349a", font=("Helvetica", 25, "bold"))
        self.user_icon.place(x=430, y=85, width=120, height=110)

        self.log_out_button = tk.Button(self.frame1, text="Log Out >", command=self.on_log_out_button, bg="#67349a", font=("Helvetica", 10, "bold"))
        self.log_out_button.place(x=670, y=390, width=96, height=32)

        self.label36 = tk.Label(self.frame1, text= f"{current_user}", fg="#67349a", bg="#f6ebff", font=("Helvetica", 14, "bold"))
        self.label36.place(x=435, y=210, width=110, height=30)

        learner_id = c.execute("SELECT LearnerID FROM learners WHERE username = ?", (current_user,)).fetchone()

        self.label37 = tk.Label(self.frame1, text=f"Learner ID: {learner_id[0] if learner_id else 'N/A'}", fg="#67349a", bg="#f6ebff", font=("Helvetica", 14, "bold"))
        self.label37.place(x=395, y=255, width=180, height=30)

        self.label40 = tk.Label(self.frame1, text="", fg="#ffffff", bg="#f6ebff", font=("Helvetica", 25, "bold"))
        self.label40.place(x=410, y=290, width=160, height=90)

        self.label41 = tk.Label(self.frame1, text="Computer Science", fg="#67349a", font=("Helvetica", 10, "bold"))
        self.label41.place(x=420, y=315, width=130, height=30)

        self.label42 = tk.Label(self.frame1, text="Cyber Security", fg="#67349a", font=("Helvetica", 10, "bold"))
        self.label42.place(x=420, y=345, width=130, height=30)

        self.label43 = tk.Label(self.frame1, text="Courses", fg="#67349a", font=("Helvetica", 12, "bold underline"))
        self.label43.place(x=425, y=285, width=130, height=30)

        target_grade = c.execute("SELECT TargetGrade FROM learners WHERE username = ?", (current_user,)).fetchone()

        self.label44 = tk.Label(self.frame1, text=f"Target Grade: {target_grade[0] if target_grade else 'N/A'}", fg="#67349a", bg="#f6ebff", font=("Helvetica", 14, "bold"))
        self.label44.place(x=405, y=391, width=170, height=30)

    def on_log_out_button(self):
        return SignInScreen(self.root)

    def dashboard(self):
        return Dashboard(self.root)

    def my_subjects(self):
        return MySubjects(self.root)

    def quiz(self):
        return Quiz(self.root)

    def flash_cards(self):
        pass
    
    def videos(self):
        return Videos(self.root)

    def profile(self):
        pass

if __name__ == "__main__":
    root = tk.Tk()
    try:
        HomePage(root)
        root.mainloop()
    finally:
        conn.close()

