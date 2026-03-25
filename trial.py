import csv
import datetime
import random
import re  # For email validation
import sqlite3
import tkinter as tk
import webbrowser
from tkinter import ttk, messagebox

import qrcode  # For QR code generation
from PIL import Image, ImageTk


class RegistrationPage:
    def __init__(self, root, login_callback):
        self.root = root
        self.login_callback = login_callback
        self.conn = sqlite3.connect('hospital.db')
        self.cursor = self.conn.cursor()

        # Clear root window
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.title("BILLING SYSTEM - Registration")
        self.root.geometry("1550x800+0+0")
        self.root.configure(bg="white")

        # Setup background
        self.setup_background()

        # Create registration frame
        self.create_registration_frame()

    def setup_background(self):
        """Setup background image"""
        try:
            self.bg_image = Image.open("dr.png")
            self.bg_image = self.bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(self.bg_image)

            self.bg_label = tk.Label(self.root, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        except Exception as e:
            # Fallback to gradient background
            self.bg_label = tk.Label(self.root, bg="linear-gradient(135deg, #667eea 0%, #764ba2 100%)")
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            print(f"Background image not found, using fallback: {e}")

    def create_registration_frame(self):
        """Create registration form frame"""
        # Main registration frame with semi-transparent effect
        self.reg_frame = tk.Frame(self.root, bg="white", relief=tk.RAISED, bd=3)
        self.reg_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Header
        header_frame = tk.Frame(self.reg_frame, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="CREATE NEW ACCOUNT",
                 font=("Arial", 20, "bold"), bg="#2c3e50", fg="white").pack(expand=True)

        tk.Label(header_frame, text="Register to Access Hospital System",
                 font=("Arial", 12), bg="#2c3e50", fg="#ecf0f1").pack(expand=True)

        # Registration form
        form_frame = tk.Frame(self.reg_frame, bg="white", padx=30, pady=30)
        form_frame.pack(fill=tk.BOTH, expand=True)

        # Form fields
        fields = [
            ("Username*:", "username"),
            ("Password*:", "password", True),
            ("Confirm Password*:", "confirm_password", True),
            ("Full Name*:", "full_name"),
            ("Email:", "email"),
            ("Phone:", "phone"),
            ("Role*:", "role")
        ]

        self.reg_entries = {}

        for i, (label, field, *args) in enumerate(fields):
            tk.Label(form_frame, text=label, font=("Arial", 11, "bold"),
                     bg="white", fg="#2c3e50").grid(row=i, column=0, sticky="w", pady=(10, 5))

            if field == "role":
                role_var = tk.StringVar(value="Receptionist")
                role_combo = ttk.Combobox(form_frame, textvariable=role_var,
                                          font=("Arial", 11), width=25, state="readonly")
                role_combo['values'] = ['Administrator', 'Doctor', 'Receptionist', 'Nurse', 'Lab Technician',
                                        'Pharmacist']
                role_combo.grid(row=i, column=1, sticky="ew", pady=(10, 5))
                self.reg_entries[field] = role_var
            elif args and args[0]:  # Password field
                entry = tk.Entry(form_frame, font=("Arial", 11),
                                 width=28, show="•", relief=tk.GROOVE, bd=2)
                entry.grid(row=i, column=1, sticky="ew", pady=(10, 5))
                self.reg_entries[field] = entry
            else:
                entry = tk.Entry(form_frame, font=("Arial", 11),
                                 width=28, relief=tk.GROOVE, bd=2)
                entry.grid(row=i, column=1, sticky="ew", pady=(10, 5))
                self.reg_entries[field] = entry

        # Bind Enter key to move between fields
        for i, field in enumerate(['username', 'password', 'confirm_password', 'full_name', 'email', 'phone']):
            if field in self.reg_entries:
                if i < len(fields) - 1:
                    self.reg_entries[field].bind('<Return>',
                                                 lambda e, next_field=fields[i + 1][1]: self.focus_next_field(
                                                     next_field))

        # Registration button
        reg_btn = tk.Button(form_frame, text="REGISTER", font=("Arial", 14, "bold"),
                            bg="#27ae60", fg="white", width=20, height=2,
                            command=self.register_user, cursor="hand2")
        reg_btn.grid(row=len(fields), column=0, columnspan=2, pady=(20, 10))

        # Back to login button
        back_btn = tk.Button(form_frame, text="Back to Login", font=("Arial", 10),
                             bg="#95a5a6", fg="white", width=15,
                             command=self.back_to_login, cursor="hand2")
        back_btn.grid(row=len(fields) + 1, column=0, columnspan=2, pady=(10, 0))

        # Configure grid weights
        form_frame.grid_columnconfigure(1, weight=1)

        # Set focus to username field
        self.reg_entries['username'].focus_set()

    def focus_next_field(self, next_field):
        """Focus on next field when Enter is pressed"""
        if next_field in self.reg_entries:
            if isinstance(self.reg_entries[next_field], tk.Entry):
                self.reg_entries[next_field].focus_set()
            elif isinstance(self.reg_entries[next_field], tk.StringVar):
                # For combobox, find the widget and focus
                for widget in self.reg_entries[next_field].master.winfo_children():
                    if isinstance(widget, ttk.Combobox):
                        widget.focus_set()
                        break

    def validate_email(self, email):
        """Validate email format"""
        if not email:
            return True  # Email is optional
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def validate_phone(self, phone):
        """Validate phone number"""
        if not phone:
            return True  # Phone is optional
        # Basic phone validation - 10 digits
        return phone.isdigit() and len(phone) == 10

    def register_user(self):
        """Handle user registration"""
        # Get values
        username = self.reg_entries['username'].get().strip()
        password = self.reg_entries['password'].get().strip()
        confirm_password = self.reg_entries['confirm_password'].get().strip()
        full_name = self.reg_entries['full_name'].get().strip()
        email = self.reg_entries['email'].get().strip()
        phone = self.reg_entries['phone'].get().strip()
        role = self.reg_entries['role'].get()

        # Validation
        if not username or not password or not confirm_password or not full_name:
            messagebox.showerror("Error", "Please fill all required fields (marked with *)!")
            return

        if len(username) < 3:
            messagebox.showerror("Error", "Username must be at least 3 characters long!")
            return

        if len(password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters long!")
            return

        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match!")
            self.reg_entries['password'].delete(0, tk.END)
            self.reg_entries['confirm_password'].delete(0, tk.END)
            self.reg_entries['password'].focus_set()
            return

        if email and not self.validate_email(email):
            messagebox.showerror("Error", "Please enter a valid email address!")
            self.reg_entries['email'].focus_set()
            return

        if phone and not self.validate_phone(phone):
            messagebox.showerror("Error", "Please enter a valid 10-digit phone number!")
            self.reg_entries['phone'].focus_set()
            return

        # Check if username already exists
        self.cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        if self.cursor.fetchone():
            messagebox.showerror("Error", "Username already exists! Please choose a different one.")
            self.reg_entries['username'].focus_set()
            return

        try:
            # Insert new user
            self.cursor.execute('''
                INSERT INTO users (username, password, role, full_name)
                VALUES (?, ?, ?, ?)
            ''', (username, password, role, full_name))

            self.conn.commit()

            # If email or phone provided, you could store them in a separate table
            # For now, we'll just show success message

            messagebox.showinfo("Success",
                                f"Registration successful!\n\n"
                                f"Username: {username}\n"
                                f"Role: {role}\n"
                                f"Full Name: {full_name}\n\n"
                                f"You can now login with your credentials.")

            # Return to login page
            self.back_to_login()

        except Exception as e:
            messagebox.showerror("Error", f"Registration failed: {str(e)}")

    def back_to_login(self):
        """Return to login page"""
        self.reg_frame.destroy()
        self.bg_label.destroy()
        self.conn.close()
        self.login_callback()


class LoginPage:
    def __init__(self, root):
        self.root = root
        self.root.title("BILLING SYSTEM - Login")
        self.root.geometry("1550x800+0+0")
        self.root.configure(bg="white")

        # Initialize database for login
        self.init_database()

        # Load and set background image
        self.setup_background()

        # Create login frame
        self.create_login_frame()

    def setup_background(self):
        """Setup background image"""
        try:
            self.bg_image = Image.open("dr.png")
            self.bg_image = self.bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(self.bg_image)

            self.bg_label = tk.Label(self.root, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        except Exception as e:
            # Fallback to gradient background
            self.bg_label = tk.Label(self.root, bg="linear-gradient(135deg, #667eea 0%, #764ba2 100%)")
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            print(f"Background image not found, using fallback: {e}")

    def init_database(self):
        """Initialize database and create users table"""
        self.conn = sqlite3.connect('hospital.db')
        self.cursor = self.conn.cursor()

        # Create users table for login
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                full_name TEXT
            )
        ''')

        # Insert default users if not exists
        default_users = [
            ('admin', 'admin123', 'Administrator', 'System Administrator'),
            ('doctor', 'doctor123', 'Doctor', 'Dr. John Smith'),
            ('reception', 'reception123', 'Receptionist', 'Reception Staff'),
            ('sahil', '1234', 'Administrator', 'Sahil')
        ]

        for user in default_users:
            self.cursor.execute('''
                INSERT OR IGNORE INTO users (username, password, role, full_name)
                VALUES (?, ?, ?, ?)
            ''', user)

        self.conn.commit()

    def create_login_frame(self):
        """Create login form frame"""
        # Main login frame with semi-transparent effect
        self.login_frame = tk.Frame(self.root, bg="white", relief=tk.RAISED, bd=3)
        self.login_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Header
        header_frame = tk.Frame(self.login_frame, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="WELCOME MEDCARE",
                 font=("Arial", 20, "bold"), bg="#2c3e50", fg="white").pack(expand=True)

        tk.Label(header_frame, text="Login to Continue",
                 font=("Arial", 12), bg="#2c3e50", fg="#ecf0f1").pack(expand=True)

        # Login form
        form_frame = tk.Frame(self.login_frame, bg="white", padx=30, pady=30)
        form_frame.pack(fill=tk.BOTH, expand=True)

        # Username
        tk.Label(form_frame, text="Username:", font=("Arial", 12, "bold"),
                 bg="white", fg="#2c3e50").grid(row=0, column=0, sticky="w", pady=(20, 5))

        self.username_entry = tk.Entry(form_frame, font=("Arial", 12),
                                       width=25, relief=tk.GROOVE, bd=2)
        self.username_entry.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        self.username_entry.bind('<Return>', lambda e: self.password_entry.focus())

        # Password
        tk.Label(form_frame, text="Password:", font=("Arial", 12, "bold"),
                 bg="white", fg="#2c3e50").grid(row=2, column=0, sticky="w", pady=(10, 5))

        self.password_entry = tk.Entry(form_frame, font=("Arial", 12),
                                       width=25, show="•", relief=tk.GROOVE, bd=2)
        self.password_entry.grid(row=3, column=0, sticky="ew", pady=(0, 20))
        self.password_entry.bind('<Return>', lambda e: self.login())

        # Login button
        login_btn = tk.Button(form_frame, text="LOGIN", font=("Arial", 14, "bold"),
                              bg="#3498db", fg="white", width=20, height=2,
                              command=self.login, cursor="hand2")
        login_btn.grid(row=4, column=0, pady=(10, 10))

        # Register button
        register_btn = tk.Button(form_frame, text="REGISTER NEW USER", font=("Arial", 11),
                                 bg="#9b59b6", fg="white", width=20, height=1,
                                 command=self.open_registration, cursor="hand2")
        register_btn.grid(row=5, column=0, pady=(5, 10))

        # Default credentials
        cred_frame = tk.Frame(form_frame, bg="white")
        cred_frame.grid(row=6, column=0, pady=(20, 0))

        tk.Label(cred_frame, text="Default Credentials:", font=("Arial", 10, "bold"),
                 bg="white", fg="#7f8c8d").pack()

        cred_text = """Admin: sahil/1234
Doctor: doctor/doctor123
Reception: reception/reception123"""

        tk.Label(cred_frame, text=cred_text, font=("Arial", 9),
                 bg="white", fg="#95a5a6", justify=tk.LEFT).pack()

        # Set focus to username field
        self.username_entry.focus_set()

    def open_registration(self):
        """Open registration page"""
        RegistrationPage(self.root, lambda: LoginPage(self.root))

    def login(self):
        """Handle login process"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password!")
            return

        # Authenticate user
        self.cursor.execute('''
            SELECT * FROM users WHERE username = ? AND password = ?
        ''', (username, password))

        user = self.cursor.fetchone()

        if user:
            messagebox.showinfo("Success", f"Welcome {user[3]}!\nRole: {user[2]}")
            self.open_main_system(user)
        else:
            messagebox.showerror("Error", "Invalid username or password!")
            self.password_entry.delete(0, tk.END)
            self.username_entry.focus_set()

    def open_main_system(self, user):
        """Open the main hospital management system"""
        self.login_frame.destroy()
        self.bg_label.destroy()
        self.conn.close()

        # Pass user information to main system
        self.main_app = HospitalManagementSystem(self.root, user)


class UPIPaymentWindow:
    def __init__(self, parent, patient_info, amount):
        self.parent = parent
        self.patient_info = patient_info
        self.amount = amount

        # Create payment window
        self.payment_window = tk.Toplevel(parent)
        self.payment_window.title("UPI Payment")
        self.payment_window.geometry("500x650+500+200")
        self.payment_window.configure(bg="white")
        self.payment_window.resizable(False, False)

        # Make window modal
        self.payment_window.transient(parent)
        self.payment_window.grab_set()

        self.create_upi_interface()

    def create_upi_interface(self):
        """Create UPI payment interface"""
        # Header
        header_frame = tk.Frame(self.payment_window, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="UPI PAYMENT", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(expand=True)

        tk.Label(header_frame, text="Secure Digital Payment", font=("Arial", 12),
                 bg="#2c3e50", fg="#ecf0f1").pack(expand=True)

        # Patient and Amount info
        info_frame = tk.Frame(self.payment_window, bg="white", padx=20, pady=10)
        info_frame.pack(fill=tk.X)

        tk.Label(info_frame, text=f"Patient: {self.patient_info['name']}",
                 font=("Arial", 12, "bold"), bg="white").pack(anchor="w")
        tk.Label(info_frame, text=f"Amount: ₹{self.amount:,.2f}",
                 font=("Arial", 14, "bold"), bg="white", fg="#e74c3c").pack(anchor="w")
        tk.Label(info_frame, text=f"Patient ID: {self.patient_info['id']}",
                 font=("Arial", 10), bg="white", fg="#7f8c8d").pack(anchor="w")

        # Payment Options Frame
        options_frame = tk.Frame(self.payment_window, bg="white", padx=20, pady=20)
        options_frame.pack(fill=tk.BOTH, expand=True)

        # QR Code Section
        qr_frame = tk.LabelFrame(options_frame, text="Scan QR Code", font=("Arial", 12, "bold"),
                                 bg="white", fg="#2c3e50", padx=10, pady=10)
        qr_frame.pack(fill=tk.X, pady=10)

        # Create a frame for QR code
        qr_display_frame = tk.Frame(qr_frame, bg="white")
        qr_display_frame.pack(pady=10)

        # Generate and display real QR code
        self.generate_real_qr_code(qr_display_frame)

        tk.Label(qr_frame, text="Scan with any UPI app to pay",
                 font=("Arial", 10), bg="white").pack()

        # UPI ID Section
        upi_frame = tk.LabelFrame(options_frame, text="Pay via UPI ID", font=("Arial", 12, "bold"),
                                  bg="white", fg="#2c3e50", padx=10, pady=10)
        upi_frame.pack(fill=tk.X, pady=10)

        # Hospital UPI ID
        hospital_upi = "hospital.payment@upi"
        upi_id_frame = tk.Frame(upi_frame, bg="white")
        upi_id_frame.pack(fill=tk.X, pady=5)

        tk.Label(upi_id_frame, text="Hospital UPI ID:", font=("Arial", 10, "bold"),
                 bg="white").pack(side=tk.LEFT)

        upi_entry = tk.Entry(upi_id_frame, font=("Arial", 12), width=20, justify=tk.CENTER,
                             relief=tk.SUNKEN, bd=2, state='readonly')
        upi_entry.pack(side=tk.LEFT, padx=5)
        upi_entry.insert(0, hospital_upi)

        copy_btn = tk.Button(upi_id_frame, text="Copy", font=("Arial", 9),
                             bg="#3498db", fg="white", command=lambda: self.copy_upi_id(hospital_upi))
        copy_btn.pack(side=tk.LEFT, padx=5)

        # Payment Apps
        apps_frame = tk.Frame(upi_frame, bg="white")
        apps_frame.pack(fill=tk.X, pady=10)

        tk.Label(apps_frame, text="Open UPI App:", font=("Arial", 10, "bold"),
                 bg="white").pack()

        apps_btn_frame = tk.Frame(apps_frame, bg="white")
        apps_btn_frame.pack(pady=5)

        upi_apps = [
            ("PhonePe", "#5c2d91"),
            ("Google Pay", "#4285f4"),
            ("Paytm", "#002e6e"),
            ("BHIM UPI", "#3b5998")
        ]

        for app, color in upi_apps:
            btn = tk.Button(apps_btn_frame, text=app, font=("Arial", 9, "bold"),
                            bg=color, fg="white", width=8,
                            command=lambda a=app: self.open_upi_app(a))
            btn.pack(side=tk.LEFT, padx=5)

        # Payment Status
        status_frame = tk.Frame(options_frame, bg="white")
        status_frame.pack(fill=tk.X, pady=10)

        self.status_var = tk.StringVar(value="Waiting for payment...")
        status_label = tk.Label(status_frame, textvariable=self.status_var,
                                font=("Arial", 11), bg="white", fg="#e67e22")
        status_label.pack()

        # Action Buttons
        action_frame = tk.Frame(self.payment_window, bg="white", padx=20, pady=10)
        action_frame.pack(fill=tk.X)

        tk.Button(action_frame, text="Simulate Payment", font=("Arial", 11, "bold"),
                  bg="#27ae60", fg="white", width=15, command=self.simulate_payment).pack(side=tk.LEFT, padx=5)

        tk.Button(action_frame, text="Cancel", font=("Arial", 11, "bold"),
                  bg="#e74c3c", fg="white", width=15, command=self.cancel_payment).pack(side=tk.RIGHT, padx=5)

        # Payment timer (simulation)
        self.payment_timer = 0
        self.check_payment_status()

    def generate_real_qr_code(self, parent_frame):
        """Generate and display a real QR code"""
        try:
            # Create UPI payment URL
            upi_id = "hospital.payment@upi"
            amount = self.amount
            patient_name = self.patient_info['name'].replace(" ", "%20")

            # Standard UPI payment URL format
            upi_url = f"upi://pay?pa={upi_id}&pn=Hospital&am={amount}&tn=Payment%20for%20{patient_name}&cu=INR"

            # Generate QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=6,
                border=4,
            )
            qr.add_data(upi_url)
            qr.make(fit=True)

            # Create QR code image
            qr_img = qr.make_image(fill_color="black", back_color="white")

            # Convert PIL Image to PhotoImage
            self.qr_photo = ImageTk.PhotoImage(qr_img)

            # Display QR code
            qr_label = tk.Label(parent_frame, image=self.qr_photo, bg="white")
            qr_label.pack()

            # Store for reference
            self.qr_label = qr_label

        except Exception as e:
            # Fallback to simple QR if qrcode library is not available
            print(f"QR code generation error: {e}")
            self.create_fallback_qr(parent_frame)

    def create_fallback_qr(self, parent_frame):
        """Create fallback QR code representation"""
        canvas = tk.Canvas(parent_frame, width=200, height=200, bg="white", highlightthickness=1)
        canvas.pack()

        # Draw border
        canvas.create_rectangle(10, 10, 190, 190, outline="black", width=2)

        # Draw QR-like pattern
        positions = [(20, 20), (20, 80), (20, 140),
                     (80, 20), (140, 20),
                     (80, 80), (140, 140)]

        for x, y in positions:
            canvas.create_rectangle(x, y, x + 30, y + 30, fill="black")

        canvas.create_text(100, 180, text="Scan QR Code", font=("Arial", 8))

    def copy_upi_id(self, upi_id):
        """Copy UPI ID to clipboard"""
        self.payment_window.clipboard_clear()
        self.payment_window.clipboard_append(upi_id)
        messagebox.showinfo("Copied", "UPI ID copied to clipboard!")

    def open_upi_app(self, app_name):
        """Simulate opening UPI app"""
        self.status_var.set(f"Opening {app_name}...")

        # Create deep links for different UPI apps
        app_links = {
            "PhonePe": f"phonepe://pay?pa=hospital.payment@upi&pn=Hospital&am={self.amount}&tn=Payment",
            "Google Pay": f"gpay://upi/pay?pa=hospital.payment@upi&pn=Hospital&am={self.amount}",
            "Paytm": f"paytmmp://upi/pay?pa=hospital.payment@upi&pn=Hospital&am={self.amount}",
            "BHIM UPI": f"bhim://upi/pay?pa=hospital.payment@upi&pn=Hospital&am={self.amount}"
        }

        link = app_links.get(app_name)
        if link:
            try:
                webbrowser.open(link)
                messagebox.showinfo("UPI App",
                                    f"Opening {app_name} app...\nIf not opened, please open {app_name} manually.")
            except:
                messagebox.showinfo("UPI App", f"Please open {app_name} app and use the QR code or UPI ID")
        else:
            messagebox.showinfo("UPI App", f"Please open {app_name} app and complete the payment")

    def simulate_payment(self):
        """Simulate a successful payment"""
        self.status_var.set("Payment successful! ✅")

        # Generate transaction details
        transaction_id = f"TXN{random.randint(100000, 999999)}"
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        messagebox.showinfo("Payment Successful",
                            f"Payment of ₹{self.amount:,.2f} received successfully!\n\n"
                            f"Transaction ID: {transaction_id}\n"
                            f"Patient: {self.patient_info['name']}\n"
                            f"Time: {timestamp}\n"
                            f"Payment Mode: UPI")

        # Return success status
        self.payment_result = {
            "success": True,
            "amount": self.amount,
            "transaction_id": transaction_id,
            "timestamp": timestamp
        }
        self.payment_window.destroy()

    def cancel_payment(self):
        """Cancel payment process"""
        self.payment_result = {"success": False}
        self.payment_window.destroy()

    def check_payment_status(self):
        """Simulate checking payment status"""
        if hasattr(self, 'payment_window') and self.payment_window.winfo_exists():
            self.payment_timer += 1
            if self.payment_timer % 5 == 0:
                self.status_var.set(f"Waiting for payment... ({self.payment_timer}s)")
            self.payment_window.after(1000, self.check_payment_status)


class HospitalManagementSystem:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.root.title("Hospital Management Billing System")
        self.root.geometry("1550x800+0+0")

        # Initialize database
        self.init_database()

        # Main container
        self.main_container = tk.Frame(self.root, bg="white")
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # Title bar
        self.create_title_bar()

        # Main Frame
        main_frame = tk.Frame(self.main_container, bg="lightgray")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Left Frame - Buttons
        self.left_frame = tk.Frame(main_frame, bg="#2c3e50", width=200)
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y)
        self.left_frame.pack_propagate(False)

        # Right Frame - Content
        self.right_frame = tk.Frame(main_frame, bg="lightgray")
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Create buttons
        self.create_buttons()

        # Show home page
        self.show_home_page()

    def create_title_bar(self):
        """Create title bar with user info"""
        title_frame = tk.Frame(self.main_container, bg="#34495e", height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        # Title
        title_label = tk.Label(title_frame, text="HOSPITAL MANAGEMENT BILLING SYSTEM",
                               font=("Arial", 24, "bold"), bg="#34495e", fg="white")
        title_label.pack(side=tk.LEFT, padx=20, pady=10)

        # User info
        user_info = f"Welcome: {self.user[3]} ({self.user[2]})"
        user_label = tk.Label(title_frame, text=user_info, font=("Arial", 12, "bold"),
                              bg="#34495e", fg="#ecf0f1")
        user_label.pack(side=tk.RIGHT, padx=20, pady=10)

        # Logout button
        logout_btn = tk.Button(title_frame, text="Logout", font=("Arial", 10, "bold"),
                               bg="#e74c3c", fg="white", command=self.logout)
        logout_btn.pack(side=tk.RIGHT, padx=10, pady=10)

    def init_database(self):
        """Initialize SQLite database with proper table structure"""
        self.conn = sqlite3.connect('hospital.db')
        self.cursor = self.conn.cursor()

        # Drop and recreate tables to ensure proper structure
        self.cursor.execute('DROP TABLE IF EXISTS patients')
        self.cursor.execute('DROP TABLE IF EXISTS doctors')
        self.cursor.execute('DROP TABLE IF EXISTS appointments')
        self.cursor.execute('DROP TABLE IF EXISTS lab_tests')
        self.cursor.execute('DROP TABLE IF EXISTS pharmacy_orders')

        # Create patients table with all required columns
        self.cursor.execute('''
            CREATE TABLE patients (
                patient_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                address TEXT,
                phone TEXT,
                disease TEXT,
                doctor TEXT,
                admission_date TEXT,
                discharge_date TEXT,
                room_type TEXT,
                room_charges REAL,
                medicine_charges REAL,
                doctor_charges REAL,
                other_charges REAL,
                total_amount REAL,
                paid_amount REAL,
                balance REAL,
                status TEXT
            )
        ''')

        # Create doctors table
        self.cursor.execute('''
            CREATE TABLE doctors (
                doctor_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                specialization TEXT,
                phone TEXT,
                email TEXT,
                salary REAL,
                experience TEXT,
                qualifications TEXT,
                availability TEXT
            )
        ''')

        # Create appointments table
        self.cursor.execute('''
            CREATE TABLE appointments (
                appointment_id TEXT PRIMARY KEY,
                patient_name TEXT NOT NULL,
                doctor TEXT NOT NULL,
                date TEXT,
                time TEXT,
                reason TEXT,
                status TEXT
            )
        ''')

        # Create lab_tests table
        self.cursor.execute('''
            CREATE TABLE lab_tests (
                test_id TEXT PRIMARY KEY,
                patient_id TEXT,
                patient_name TEXT,
                test_type TEXT,
                sample_type TEXT,
                urgency TEXT,
                instructions TEXT,
                order_date TEXT,
                status TEXT
            )
        ''')

        # Create pharmacy_orders table
        self.cursor.execute('''
            CREATE TABLE pharmacy_orders (
                order_id TEXT PRIMARY KEY,
                patient_id TEXT,
                patient_name TEXT,
                medicines TEXT,
                total_amount REAL,
                order_date TEXT,
                status TEXT
            )
        ''')

        # Insert sample data with more professional doctor profiles
        self.insert_sample_data()

        self.conn.commit()

    def insert_sample_data(self):
        """Insert sample data with professional doctors"""
        # Sample doctors with professional profiles
        sample_doctors = [
            ('D001', 'Dr. Rajesh Sharma', 'Cardiology', '9876543210', 'dr.sharma@hospital.com', 150000,
             '15 years', 'MD, DM Cardiology', 'Mon-Fri: 9AM-5PM'),
            ('D002', 'Dr. Priya Patel', 'Neurology', '9876543211', 'dr.patel@hospital.com', 140000,
             '12 years', 'MD, DM Neurology', 'Mon-Sat: 10AM-6PM'),
            ('D003', 'Dr. Amit Kumar', 'Orthopedics', '9876543212', 'dr.kumar@hospital.com', 120000,
             '10 years', 'MS Orthopedics, DNB', 'Tue-Sat: 9AM-4PM'),
            ('D004', 'Dr. Sneha Gupta', 'Pediatrics', '9876543213', 'dr.gupta@hospital.com', 110000,
             '8 years', 'MD Pediatrics', 'Mon-Fri: 10AM-7PM'),
            ('D005', 'Dr. Ramesh Singh', 'General Medicine', '9876543214', 'dr.singh@hospital.com', 90000,
             '7 years', 'MD General Medicine', 'Mon-Sat: 8AM-8PM'),
            ('D006', 'Dr. Anjali Reddy', 'Pathology', '9876543215', 'dr.reddy@hospital.com', 100000,
             '9 years', 'MD Pathology', '24/7 Emergency'),
            ('D007', 'Dr. Sanjay Verma', 'Emergency Medicine', '9876543216', 'dr.verma@hospital.com', 130000,
             '11 years', 'MD Emergency Medicine', '24/7 Emergency'),
            ('D008', 'Dr. Meera Nair', 'Dermatology', '9876543217', 'dr.nair@hospital.com', 95000,
             '6 years', 'MD Dermatology', 'Mon-Wed-Fri: 11AM-7PM'),
            ('D009', 'Dr. Vikram Joshi', 'Psychiatry', '9876543218', 'dr.joshi@hospital.com', 125000,
             '14 years', 'MD Psychiatry', 'Tue-Thu-Sat: 10AM-5PM'),
            ('D010', 'Dr. Neha Kapoor', 'Oncology', '9876543219', 'dr.kapoor@hospital.com', 160000,
             '16 years', 'DM Oncology', 'Mon-Fri: 9AM-4PM'),
            ('D011', 'Dr. Arjun Malhotra', 'Urology', '9876543220', 'dr.malhotra@hospital.com', 135000,
             '13 years', 'MCh Urology', 'Wed-Sat: 9AM-6PM'),
            ('D012', 'Dr. Pooja Chawla', 'Gynecology', '9876543221', 'dr.chawla@hospital.com', 115000,
             '9 years', 'MD Gynecology', 'Mon-Sat: 10AM-8PM')
        ]
        self.cursor.executemany('INSERT INTO doctors VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', sample_doctors)

        # Sample patients with all required fields including room_type
        sample_patients = [
            ('P001', 'Rahul Verma', 35, 'Male', 'Delhi', '9876543201', 'Fever', 'Dr. Rajesh Sharma',
             '2024-01-15', '', 'General Ward', 1000, 500, 300, 100, 1900, 1000, 900, 'Admitted'),
            ('P002', 'Priya Singh', 28, 'Female', 'Mumbai', '9876543202', 'Fracture', 'Dr. Amit Kumar',
             '2024-01-16', '', 'General Ward', 1000, 800, 400, 200, 2400, 1500, 900, 'Admitted'),
            ('P003', 'Amit Patel', 45, 'Male', 'Bangalore', '9876543203', 'Heart Issue', 'Dr. Rajesh Sharma',
             '2024-01-10', '2024-01-18', 'ICU', 5000, 1500, 800, 300, 7600, 7600, 0, 'Discharged'),
            ('P004', 'Sneha Reddy', 32, 'Female', 'Chennai', '9876543204', 'Pneumonia', 'Dr. Sneha Gupta',
             '2024-01-17', '', 'Private Room', 2000, 1200, 600, 400, 4200, 2000, 2200, 'Admitted'),
            ('P005', 'Rajesh Khanna', 50, 'Male', 'Kolkata', '9876543205', 'Diabetes', 'Dr. Ramesh Singh',
             '2024-01-18', '', 'General Ward', 1000, 600, 300, 150, 2050, 1000, 1050, 'Admitted'),
            ('P006', 'Meera Nair', 25, 'Female', 'Hyderabad', '9876543206', 'Migraine', 'Dr. Priya Patel',
             '2024-01-19', '', 'Private Room', 2000, 400, 400, 100, 2900, 1500, 1400, 'Admitted')
        ]
        self.cursor.executemany('''
            INSERT INTO patients VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_patients)

        # Sample appointments
        sample_appointments = [
            ('A001', 'Rahul Verma', 'Dr. Rajesh Sharma', '2024-01-20', '10:00 AM', 'Follow-up', 'Scheduled'),
            ('A002', 'Priya Singh', 'Dr. Amit Kumar', '2024-01-21', '11:00 AM', 'Check-up', 'Scheduled'),
            ('A003', 'Amit Patel', 'Dr. Rajesh Sharma', '2024-01-22', '09:30 AM', 'Review', 'Completed'),
            ('A004', 'Sneha Reddy', 'Dr. Sneha Gupta', '2024-01-23', '02:00 PM', 'Consultation', 'Scheduled'),
            ('A005', 'Rajesh Khanna', 'Dr. Ramesh Singh', '2024-01-24', '03:30 PM', 'Diabetes Check', 'Scheduled')
        ]
        self.cursor.executemany('INSERT INTO appointments VALUES (?, ?, ?, ?, ?, ?, ?)', sample_appointments)

    def create_buttons(self):
        """Create navigation buttons"""
        buttons = [
            ("🏠 Home", self.show_home_page),
            ("👥 Add Patient", self.show_add_patient),
            ("📋 Patient Details", self.show_patient_details),
            ("👨‍⚕️ Doctor Specialists", self.show_doctor_specialists),
            ("💰 Billing", self.show_billing),
            ("📅 Appointments", self.show_appointments),
            ("🏥 Ward Management", self.show_ward_management),
            ("📈 Reports", self.show_reports),
            ("❌ Exit", self.exit_system)
        ]

        for text, command in buttons:
            btn = tk.Button(self.left_frame, text=text, font=("Arial", 12, "bold"),
                            bg="#34495e", fg="white", width=18, height=2,
                            command=command, anchor="w")
            btn.pack(pady=5, padx=10)

    def clear_right_frame(self):
        """Clear the right frame"""
        for widget in self.right_frame.winfo_children():
            widget.destroy()

    def show_home_page(self):
        """Show home page with service buttons"""
        self.clear_right_frame()

        # Create a simple home page with service buttons
        home_frame = tk.Frame(self.right_frame, bg="white")
        home_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = tk.Label(home_frame, text="MEDCARE HOSPITAL SERVICES",
                               font=("Arial", 24, "bold"), bg="white", fg="#2c3e50")
        title_label.pack(pady=30)

        # Services Grid
        services_frame = tk.Frame(home_frame, bg="white")
        services_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=20)

        # Define services with their commands
        services = [
            ("🏥 Emergency Care", self.show_emergency_services, "#e74c3c"),
            ("❤️ Cardiology", lambda: self.show_specialization_filter("Cardiology"), "#c0392b"),
            ("🧠 Neurology", lambda: self.show_specialization_filter("Neurology"), "#8e44ad"),
            ("🦴 Orthopedics", lambda: self.show_specialization_filter("Orthopedics"), "#3498db"),
            ("👶 Pediatrics", lambda: self.show_specialization_filter("Pediatrics"), "#f39c12"),
            ("🔬 Pathology", self.show_lab_services, "#1abc9c"),
            ("💊 Pharmacy", self.show_pharmacy_services, "#27ae60"),
            ("🩺 General Medicine", lambda: self.show_specialization_filter("General Medicine"), "#2c3e50"),
        ]

        # Create buttons in 2x4 grid
        for i, (text, command, color) in enumerate(services):
            row = i // 4
            col = i % 4

            btn = tk.Button(services_frame, text=text, font=("Arial", 12, "bold"),
                            bg=color, fg="white", width=15, height=3,
                            command=command)
            btn.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

            # Configure grid weights
            services_frame.grid_rowconfigure(row, weight=1)
            services_frame.grid_columnconfigure(col, weight=1)

        # Quick actions frame
        quick_frame = tk.Frame(home_frame, bg="white")
        quick_frame.pack(fill=tk.X, padx=50, pady=20)

        quick_actions = [
            ("📋 Book Appointment", self.show_appointments, "#3498db"),
            ("👥 Add Patient", self.show_add_patient, "#27ae60"),
            ("💰 Billing", self.show_billing, "#9b59b6"),
            ("📊 Reports", self.show_reports, "#e67e22"),
        ]

        for i, (text, command, color) in enumerate(quick_actions):
            btn = tk.Button(quick_frame, text=text, font=("Arial", 11),
                            bg=color, fg="white", width=15, height=2,
                            command=command)
            btn.pack(side=tk.LEFT, padx=5, pady=5)

    def show_emergency_services(self):
        """Show emergency services information"""
        self.clear_right_frame()

        # Try to load background image
        try:
            bg_image = Image.open("dr.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo  # Keep reference
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#ecf0f1")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Content frame
        content_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1200, height=600)

        # Title
        title = tk.Label(content_frame, text="🚨 EMERGENCY SERVICES",
                         font=("Arial", 28, "bold"), bg="white", fg="#e74c3c")
        title.pack(pady=20)

        # Emergency info
        info_frame = tk.Frame(content_frame, bg="white", padx=30, pady=20)
        info_frame.pack(fill=tk.BOTH, expand=True)

        services = [
            "• 24/7 Emergency Room with ICU Facilities",
            "• Ambulance Service - Call 108",
            "• Critical Care Unit",
            "• Trauma Center",
            "• Emergency Surgery",
            "• Cardiac Emergency",
            "• Pediatric Emergency",
            "• Emergency Pharmacy"
        ]

        tk.Label(info_frame, text="Available 24/7 - Immediate Medical Attention",
                 font=("Arial", 16, "bold"), bg="white", fg="#2c3e50").pack(pady=10)

        for service in services:
            tk.Label(info_frame, text=service, font=("Arial", 14),
                     bg="white", fg="#34495e", anchor="w").pack(fill=tk.X, pady=5)

        # Contact info
        contact_frame = tk.Frame(info_frame, bg="#ffebee", padx=20, pady=15)
        contact_frame.pack(fill=tk.X, pady=20)

        tk.Label(contact_frame, text="📞 EMERGENCY CONTACT: 108",
                 font=("Arial", 18, "bold"), bg="#ffebee", fg="#d32f2f").pack()
        tk.Label(contact_frame, text="📞 Hospital Emergency: 1800-123-4567",
                 font=("Arial", 14), bg="#ffebee", fg="#c62828").pack()

    def show_specialization_filter(self, specialization):
        """Show doctors by specialization"""
        self.clear_right_frame()

        # Try to load background image
        try:
            bg_image = Image.open("hos.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#f0f8ff")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Content frame
        content_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1300, height=650)

        # Title
        title = tk.Label(content_frame, text=f"{specialization} DEPARTMENT",
                         font=("Arial", 26, "bold"), bg="white", fg="#2c3e50")
        title.pack(pady=20)

        # Table frame
        table_frame = tk.Frame(content_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Create treeview
        columns = ("ID", "Name", "Specialization", "Phone", "Email", "Experience", "Availability")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120 if col != "Name" else 150)

        # Load doctors by specialization
        self.cursor.execute(
            "SELECT doctor_id, name, specialization, phone, email, experience, availability FROM doctors WHERE specialization=?",
            (specialization,))
        doctors = self.cursor.fetchall()

        if doctors:
            for doctor in doctors:
                tree.insert("", tk.END, values=doctor)
        else:
            # Show default doctors if none found
            self.cursor.execute(
                "SELECT doctor_id, name, specialization, phone, email, experience, availability FROM doctors LIMIT 5")
            default_doctors = self.cursor.fetchall()
            for doctor in default_doctors:
                tree.insert("", tk.END, values=doctor)

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Info frame
        info_frame = tk.Frame(content_frame, bg="white")
        info_frame.pack(pady=10)

        tk.Label(info_frame, text=f"{specialization} Department - Expert Medical Care",
                 font=("Arial", 12), bg="white", fg="#7f8c8d").pack()

    def show_lab_services(self):
        """Show lab services information"""
        self.clear_right_frame()

        # Try to load background image
        try:
            bg_image = Image.open("q6.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#e8f5e9")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Content frame
        content_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1200, height=600)

        # Title
        title = tk.Label(content_frame, text="🔬 PATHOLOGY & LABORATORY SERVICES",
                         font=("Arial", 26, "bold"), bg="white", fg="#1abc9c")
        title.pack(pady=20)

        # Info frame
        info_frame = tk.Frame(content_frame, bg="white", padx=30, pady=20)
        info_frame.pack(fill=tk.BOTH, expand=True)

        # Services list
        services = [
            "🩸 Blood Tests (CBC, Lipid Profile, Sugar, etc.)",
            "🧪 Urine & Stool Analysis",
            "🔬 Microbiology & Culture Tests",
            "🧬 Pathology & Biopsy Services",
            "📊 Radiology (X-Ray, MRI, CT Scan)",
            "💉 Biochemistry Tests",
            "🧫 Immunology Tests",
            "🦠 COVID-19 Testing",
            "🧪 Hormone Tests",
            "🔬 Genetic Testing"
        ]

        tk.Label(info_frame, text="Available Laboratory Services:",
                 font=("Arial", 16, "bold"), bg="white", fg="#2c3e50").pack(pady=10)

        for service in services:
            tk.Label(info_frame, text=service, font=("Arial", 13),
                     bg="white", fg="#34495e", anchor="w").pack(fill=tk.X, pady=3)

        # Timings and info
        timing_frame = tk.Frame(info_frame, bg="#e8f5e9", padx=20, pady=15)
        timing_frame.pack(fill=tk.X, pady=20)

        tk.Label(timing_frame, text="🕒 Service Hours: 24/7",
                 font=("Arial", 14, "bold"), bg="#e8f5e9", fg="#2e7d32").pack()
        tk.Label(timing_frame, text="📞 Lab Contact: 1800-123-4567 ext. 100",
                 font=("Arial", 12), bg="#e8f5e9", fg="#388e3c").pack()

        # Action buttons
        action_frame = tk.Frame(content_frame, bg="white", pady=10)
        action_frame.pack()

        tk.Button(action_frame, text="Order Lab Test", font=("Arial", 12, "bold"),
                  bg="#1abc9c", fg="white", command=self.order_lab_test).pack(side=tk.LEFT, padx=10)
        tk.Button(action_frame, text="View Lab Reports", font=("Arial", 12, "bold"),
                  bg="#3498db", fg="white", command=self.view_lab_reports).pack(side=tk.LEFT, padx=10)

    def show_pharmacy_services(self):
        """Show pharmacy services information"""
        self.clear_right_frame()

        # Try to load background image
        try:
            bg_image = Image.open("q4.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#e8f8f5")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Content frame
        content_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1200, height=600)

        # Title
        title = tk.Label(content_frame, text="💊 PHARMACY SERVICES",
                         font=("Arial", 26, "bold"), bg="white", fg="#27ae60")
        title.pack(pady=20)

        # Info frame
        info_frame = tk.Frame(content_frame, bg="white", padx=30, pady=20)
        info_frame.pack(fill=tk.BOTH, expand=True)

        # Categories
        categories = [
            ("💊 Allopathic Medicines", "All prescription and OTC medicines"),
            ("🌿 Ayurvedic & Herbal", "Traditional and herbal remedies"),
            ("💉 Injections & Vaccines", "Emergency injections and vaccines"),
            ("🩹 Medical Supplies", "Bandages, syringes, gloves, etc."),
            ("🧴 Personal Care", "Sanitizers, masks, PPE kits"),
            ("🍼 Baby Care", "Infant formulas, diapers, baby products"),
            ("🏋️‍♂️ Health Supplements", "Vitamins, proteins, nutrition"),
            ("📋 Prescription Services", "Doctor prescribed medicines")
        ]

        tk.Label(info_frame, text="Pharmacy Categories:",
                 font=("Arial", 16, "bold"), bg="white", fg="#2c3e50").pack(pady=10)

        # Create grid for categories
        grid_frame = tk.Frame(info_frame, bg="white")
        grid_frame.pack(fill=tk.BOTH, expand=True)

        for i, (category, description) in enumerate(categories):
            row = i // 2
            col = i % 2

            category_frame = tk.Frame(grid_frame, bg="#f1f8e9", relief=tk.RAISED, bd=1)
            category_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

            tk.Label(category_frame, text=category, font=("Arial", 12, "bold"),
                     bg="#f1f8e9", fg="#2e7d32").pack(pady=5)
            tk.Label(category_frame, text=description, font=("Arial", 10),
                     bg="#f1f8e9", fg="#558b2f", wraplength=250).pack(pady=5)

        grid_frame.grid_columnconfigure(0, weight=1)
        grid_frame.grid_columnconfigure(1, weight=1)

        # Pharmacy info
        info_frame2 = tk.Frame(info_frame, bg="#c8e6c9", padx=20, pady=15)
        info_frame2.pack(fill=tk.X, pady=20)

        tk.Label(info_frame2, text="🏪 24-Hour Pharmacy Available",
                 font=("Arial", 14, "bold"), bg="#c8e6c9", fg="#1b5e20").pack()
        tk.Label(info_frame2, text="📞 Pharmacy: 1800-123-4567 ext. 200 | 🛒 Home Delivery Available",
                 font=("Arial", 12), bg="#c8e6c9", fg="#2e7d32").pack()

        # Action buttons
        action_frame = tk.Frame(content_frame, bg="white", pady=10)
        action_frame.pack()

        tk.Button(action_frame, text="Order Medicines", font=("Arial", 12, "bold"),
                  bg="#27ae60", fg="white", command=self.order_medicines).pack(side=tk.LEFT, padx=10)
        tk.Button(action_frame, text="View Pharmacy Orders", font=("Arial", 12, "bold"),
                  bg="#3498db", fg="white", command=self.view_pharmacy_orders).pack(side=tk.LEFT, padx=10)

    def show_doctor_specialists(self):
        """Show professional doctor specialists window"""
        self.clear_right_frame()

        # Try to load background image
        try:
            bg_image = Image.open("q7.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#f0f8ff")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Main frame
        main_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1400, height=700)

        # Title
        title = tk.Label(main_frame, text="DOCTOR SPECIALISTS - MEDCARE HOSPITAL",
                         font=("Arial", 24, "bold"), bg="white", fg="#2c3e50")
        title.pack(pady=20)

        # Search and filter frame
        filter_frame = tk.Frame(main_frame, bg="white")
        filter_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(filter_frame, text="Search Doctor:", font=("Arial", 12, "bold"),
                 bg="white").pack(side=tk.LEFT, padx=5)

        self.doctor_search_var = tk.StringVar()
        search_entry = tk.Entry(filter_frame, textvariable=self.doctor_search_var,
                                font=("Arial", 12), width=25)
        search_entry.pack(side=tk.LEFT, padx=5)
        search_entry.bind('<Return>', lambda e: self.search_doctors())

        tk.Label(filter_frame, text="Specialization:", font=("Arial", 12, "bold"),
                 bg="white").pack(side=tk.LEFT, padx=(20, 5))

        self.specialization_var = tk.StringVar()
        specialization_combo = ttk.Combobox(filter_frame, textvariable=self.specialization_var,
                                            font=("Arial", 12), width=20, state="readonly")
        specialization_combo.pack(side=tk.LEFT, padx=5)

        # Get unique specializations
        self.cursor.execute("SELECT DISTINCT specialization FROM doctors ORDER BY specialization")
        specializations = [row[0] for row in self.cursor.fetchall()]
        specialization_combo['values'] = ['All Specializations'] + specializations
        specialization_combo.set('All Specializations')
        specialization_combo.bind('<<ComboboxSelected>>', lambda e: self.filter_doctors_by_specialization())

        tk.Button(filter_frame, text="Search", font=("Arial", 10, "bold"),
                  bg="#3498db", fg="white", command=self.search_doctors).pack(side=tk.LEFT, padx=10)
        tk.Button(filter_frame, text="Show All", font=("Arial", 10, "bold"),
                  bg="#27ae60", fg="white", command=self.show_all_doctors).pack(side=tk.LEFT, padx=5)

        # Table frame
        table_frame = tk.Frame(main_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Create treeview with professional details
        columns = ("ID", "Name", "Specialization", "Experience", "Qualifications", "Phone", "Email", "Availability")
        self.doctor_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        # Configure columns
        column_widths = {
            "ID": 80,
            "Name": 200,
            "Specialization": 150,
            "Experience": 100,
            "Qualifications": 200,
            "Phone": 120,
            "Email": 200,
            "Availability": 150
        }

        for col in columns:
            self.doctor_tree.heading(col, text=col)
            self.doctor_tree.column(col, width=column_widths[col],
                                    anchor="w" if col in ["Name", "Qualifications", "Email"] else "center")

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.doctor_tree.yview)
        self.doctor_tree.configure(yscrollcommand=scrollbar.set)

        self.doctor_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind double-click to show doctor details
        self.doctor_tree.bind('<Double-Button-1>', self.show_doctor_profile)

        # Statistics frame
        stats_frame = tk.Frame(main_frame, bg="white")
        stats_frame.pack(fill=tk.X, padx=20, pady=10)

        # Get statistics
        self.cursor.execute("SELECT COUNT(*) FROM doctors")
        total_doctors = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(DISTINCT specialization) FROM doctors")
        total_specializations = self.cursor.fetchone()[0]

        stats_labels = [
            (f"Total Doctors: {total_doctors}", "#3498db"),
            (f"Specializations: {total_specializations}", "#27ae60"),
            ("24/7 Emergency Doctors Available", "#e74c3c"),
            ("All Doctors Verified & Certified", "#9b59b6")
        ]

        for text, color in stats_labels:
            label = tk.Label(stats_frame, text=text, font=("Arial", 11, "bold"),
                             bg=color, fg="white", padx=10, pady=5, relief=tk.RAISED)
            label.pack(side=tk.LEFT, padx=10, pady=5)

        # Load initial data
        self.show_all_doctors()

    def show_all_doctors(self):
        """Show all doctors in the table"""
        for item in self.doctor_tree.get_children():
            self.doctor_tree.delete(item)

        self.cursor.execute('''
            SELECT doctor_id, name, specialization, experience, qualifications, phone, email, availability 
            FROM doctors ORDER BY specialization, name
        ''')
        doctors = self.cursor.fetchall()

        for doctor in doctors:
            self.doctor_tree.insert("", tk.END, values=doctor, tags=('doctor',))

        # Apply tag configuration
        self.doctor_tree.tag_configure('doctor', background='white')
        self.doctor_tree.tag_configure('doctor', foreground='black')

    def search_doctors(self):
        """Search doctors based on search term"""
        search_term = self.doctor_search_var.get().strip().lower()
        specialization = self.specialization_var.get()

        for item in self.doctor_tree.get_children():
            self.doctor_tree.delete(item)

        if specialization == 'All Specializations' or not specialization:
            if search_term:
                self.cursor.execute('''
                    SELECT doctor_id, name, specialization, experience, qualifications, phone, email, availability 
                    FROM doctors 
                    WHERE LOWER(name) LIKE ? OR LOWER(specialization) LIKE ? OR LOWER(qualifications) LIKE ?
                    ORDER BY specialization, name
                ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
            else:
                self.cursor.execute('''
                    SELECT doctor_id, name, specialization, experience, qualifications, phone, email, availability 
                    FROM doctors ORDER BY specialization, name
                ''')
        else:
            if search_term:
                self.cursor.execute('''
                    SELECT doctor_id, name, specialization, experience, qualifications, phone, email, availability 
                    FROM doctors 
                    WHERE specialization=? AND (LOWER(name) LIKE ? OR LOWER(qualifications) LIKE ?)
                    ORDER BY name
                ''', (specialization, f'%{search_term}%', f'%{search_term}%'))
            else:
                self.cursor.execute('''
                    SELECT doctor_id, name, specialization, experience, qualifications, phone, email, availability 
                    FROM doctors WHERE specialization=? ORDER BY name
                ''', (specialization,))

        doctors = self.cursor.fetchall()
        for doctor in doctors:
            self.doctor_tree.insert("", tk.END, values=doctor)

    def filter_doctors_by_specialization(self):
        """Filter doctors by selected specialization"""
        self.search_doctors()

    def show_doctor_profile(self, event):
        """Show detailed doctor profile"""
        selected = self.doctor_tree.selection()
        if not selected:
            return

        values = self.doctor_tree.item(selected[0])['values']
        if not values:
            return

        doctor_id, name, specialization, experience, qualifications, phone, email, availability = values

        # Create profile window
        profile_window = tk.Toplevel(self.root)
        profile_window.title(f"Doctor Profile - {name}")
        profile_window.geometry("600x500")
        profile_window.configure(bg="white")
        profile_window.resizable(False, False)

        # Header
        header_frame = tk.Frame(profile_window, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="DOCTOR PROFILE", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(expand=True)

        # Profile content
        content_frame = tk.Frame(profile_window, bg="white", padx=30, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Doctor details
        details = [
            ("👨‍⚕️ Doctor Name:", name),
            ("🆔 Doctor ID:", doctor_id),
            ("🎯 Specialization:", specialization),
            ("📅 Experience:", experience),
            ("📜 Qualifications:", qualifications),
            ("📞 Contact:", phone),
            ("📧 Email:", email),
            ("⏰ Availability:", availability)
        ]

        for i, (label, value) in enumerate(details):
            tk.Label(content_frame, text=label, font=("Arial", 11, "bold"),
                     bg="white", fg="#2c3e50").grid(row=i, column=0, sticky="w", pady=8, padx=5)
            tk.Label(content_frame, text=value, font=("Arial", 11),
                     bg="white", fg="#34495e").grid(row=i, column=1, sticky="w", pady=8, padx=5)

        # Action buttons
        button_frame = tk.Frame(profile_window, bg="white", pady=20)
        button_frame.pack()

        tk.Button(button_frame, text="Book Appointment", font=("Arial", 12, "bold"),
                  bg="#27ae60", fg="white", width=20,
                  command=lambda: self.book_appointment_with_doctor(name, specialization)).pack(pady=5)

        tk.Button(button_frame, text="Close", font=("Arial", 12, "bold"),
                  bg="#e74c3c", fg="white", width=20,
                  command=profile_window.destroy).pack(pady=5)

    def book_appointment_with_doctor(self, doctor_name, specialization):
        """Open appointment booking for selected doctor"""
        messagebox.showinfo("Book Appointment",
                            f"Booking appointment with {doctor_name}\n"
                            f"Specialization: {specialization}\n\n"
                            f"Please go to the Appointments section to book.")
        # You can also automatically open the appointments page with this doctor pre-selected
        self.show_appointments()

    # Original Methods (Patient Management, Billing, etc.)
    def show_add_patient(self):
        """Show add patient form"""
        self.clear_right_frame()

        # Background
        try:
            bg_image = Image.open("q10.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#f5f5f5")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Main frame
        main_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1400, height=700)

        # Title
        title = tk.Label(main_frame, text="ADD NEW PATIENT",
                         font=("Arial", 24, "bold"), bg="white", fg="#2c3e50")
        title.pack(pady=20)

        # Form frame
        form_frame = tk.Frame(main_frame, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Personal Information
        personal_frame = tk.LabelFrame(form_frame, text="Personal Information",
                                       font=("Arial", 12, "bold"), bg="white")
        personal_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        fields = [
            ("Patient ID*:", "patient_id"),
            ("Full Name*:", "name"),
            ("Age:", "age"),
            ("Gender:", "gender"),
            ("Phone:", "phone")
        ]

        self.patient_entries = {}
        for i, (label, field) in enumerate(fields):
            tk.Label(personal_frame, text=label, font=("Arial", 10, "bold"),
                     bg="white").grid(row=i, column=0, sticky="w", pady=5, padx=5)

            if field == "gender":
                gender_var = tk.StringVar(value="Male")
                gender_frame = tk.Frame(personal_frame, bg="white")
                gender_frame.grid(row=i, column=1, sticky="w", pady=5, padx=5)
                tk.Radiobutton(gender_frame, text="Male", variable=gender_var,
                               value="Male", bg="white").pack(side=tk.LEFT)
                tk.Radiobutton(gender_frame, text="Female", variable=gender_var,
                               value="Female", bg="white").pack(side=tk.LEFT)
                self.patient_entries[field] = gender_var
            else:
                entry = tk.Entry(personal_frame, font=("Arial", 10), width=30)
                entry.grid(row=i, column=1, sticky="w", pady=5, padx=5)
                self.patient_entries[field] = entry

        # Address
        tk.Label(personal_frame, text="Address:", font=("Arial", 10, "bold"),
                 bg="white").grid(row=5, column=0, sticky="nw", pady=5, padx=5)
        self.address_text = tk.Text(personal_frame, font=("Arial", 10), width=30, height=3)
        self.address_text.grid(row=5, column=1, sticky="w", pady=5, padx=5)

        # Medical Information
        medical_frame = tk.LabelFrame(form_frame, text="Medical Information",
                                      font=("Arial", 12, "bold"), bg="white")
        medical_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        medical_fields = [
            ("Disease:", "disease"),
            ("Assigned Doctor:", "doctor"),
            ("Room Type:", "room_type"),
            ("Admission Date:", "admission_date"),
            ("Status:", "status")
        ]

        for i, (label, field) in enumerate(medical_fields):
            tk.Label(medical_frame, text=label, font=("Arial", 10, "bold"),
                     bg="white").grid(row=i, column=0, sticky="w", pady=5, padx=5)

            if field == "doctor":
                doctor_var = tk.StringVar()
                doctor_combo = ttk.Combobox(medical_frame, textvariable=doctor_var,
                                            font=("Arial", 10), width=27, state="readonly")
                doctor_combo.grid(row=i, column=1, sticky="w", pady=5, padx=5)
                # Populate doctors
                self.cursor.execute("SELECT name FROM doctors")
                doctors = [row[0] for row in self.cursor.fetchall()]
                doctor_combo['values'] = doctors
                if doctors:
                    doctor_combo.set(doctors[0])
                self.patient_entries[field] = doctor_var
            elif field == "room_type":
                room_var = tk.StringVar(value="General Ward")
                room_combo = ttk.Combobox(medical_frame, textvariable=room_var,
                                          font=("Arial", 10), width=27, state="readonly")
                room_combo['values'] = ['General Ward', 'ICU', 'Private Room']
                room_combo.grid(row=i, column=1, sticky="w", pady=5, padx=5)
                self.patient_entries[field] = room_var
            elif field == "status":
                status_var = tk.StringVar(value="Admitted")
                status_combo = ttk.Combobox(medical_frame, textvariable=status_var,
                                            font=("Arial", 10), width=27, state="readonly")
                status_combo['values'] = ['Admitted', 'Discharged', 'Under Observation']
                status_combo.grid(row=i, column=1, sticky="w", pady=5, padx=5)
                self.patient_entries[field] = status_var
            else:
                entry = tk.Entry(medical_frame, font=("Arial", 10), width=30)
                entry.grid(row=i, column=1, sticky="w", pady=5, padx=5)
                if field == "admission_date":
                    entry.insert(0, datetime.datetime.now().strftime("%Y-%m-%d"))
                self.patient_entries[field] = entry

        # Billing Information
        billing_frame = tk.LabelFrame(form_frame, text="Billing Information",
                                      font=("Arial", 12, "bold"), bg="white")
        billing_frame.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        billing_fields = [
            ("Room Charges:", "room_charges"),
            ("Medicine Charges:", "medicine_charges"),
            ("Doctor Charges:", "doctor_charges"),
            ("Other Charges:", "other_charges")
        ]

        for i, (label, field) in enumerate(billing_fields):
            tk.Label(billing_frame, text=label, font=("Arial", 10, "bold"),
                     bg="white").grid(row=0, column=i, sticky="w", pady=5, padx=5)

            entry = tk.Entry(billing_frame, font=("Arial", 10), width=15)
            entry.grid(row=1, column=i, sticky="w", pady=5, padx=5)
            entry.insert(0, "0")
            entry.bind('<KeyRelease>', lambda e: self.calculate_total())
            self.patient_entries[field] = entry

        # Total amount
        total_frame = tk.Frame(billing_frame, bg="white")
        total_frame.grid(row=2, column=0, columnspan=4, pady=10)

        self.total_var = tk.StringVar(value="Total: ₹0.00")
        tk.Label(total_frame, textvariable=self.total_var,
                 font=("Arial", 12, "bold"), bg="white", fg="#e74c3c").pack()

        # Buttons
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)

        tk.Button(button_frame, text="Save Patient", font=("Arial", 12, "bold"),
                  bg="#27ae60", fg="white", width=15, command=self.save_patient).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Clear Form", font=("Arial", 12, "bold"),
                  bg="#e67e22", fg="white", width=15, command=self.clear_patient_form).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Calculate Total", font=("Arial", 12, "bold"),
                  bg="#3498db", fg="white", width=15, command=self.calculate_total).pack(side=tk.LEFT, padx=10)

        # Configure grid weights
        form_frame.grid_rowconfigure(0, weight=1)
        form_frame.grid_rowconfigure(1, weight=1)
        form_frame.grid_columnconfigure(0, weight=1)
        form_frame.grid_columnconfigure(1, weight=1)

    def calculate_total(self):
        """Calculate total charges"""
        try:
            total = 0
            for field in ['room_charges', 'medicine_charges', 'doctor_charges', 'other_charges']:
                value = self.patient_entries[field].get()
                total += float(value) if value else 0

            self.total_var.set(f"Total: ₹{total:,.2f}")
        except ValueError:
            self.total_var.set("Total: ₹0.00")

    def save_patient(self):
        """Save patient to database"""
        try:
            # Get values
            patient_id = self.patient_entries['patient_id'].get().strip()
            name = self.patient_entries['name'].get().strip()

            if not patient_id or not name:
                messagebox.showerror("Error", "Patient ID and Name are required!")
                return

            # Calculate total
            room_charges = float(self.patient_entries['room_charges'].get() or 0)
            medicine_charges = float(self.patient_entries['medicine_charges'].get() or 0)
            doctor_charges = float(self.patient_entries['doctor_charges'].get() or 0)
            other_charges = float(self.patient_entries['other_charges'].get() or 0)
            total_amount = room_charges + medicine_charges + doctor_charges + other_charges

            # Get other values
            age = self.patient_entries['age'].get() or 0
            try:
                age = int(age)
            except ValueError:
                age = 0

            # Insert into database
            self.cursor.execute('''
                INSERT INTO patients VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                patient_id,
                name,
                age,
                self.patient_entries['gender'].get(),
                self.address_text.get("1.0", tk.END).strip(),
                self.patient_entries['phone'].get(),
                self.patient_entries['disease'].get(),
                self.patient_entries['doctor'].get(),
                self.patient_entries['admission_date'].get(),
                '',
                self.patient_entries['room_type'].get(),
                room_charges,
                medicine_charges,
                doctor_charges,
                other_charges,
                total_amount,
                0,  # paid_amount
                total_amount,  # balance
                self.patient_entries['status'].get()
            ))

            self.conn.commit()
            messagebox.showinfo("Success", "Patient added successfully!")
            self.clear_patient_form()

        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Patient ID already exists!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save patient: {str(e)}")

    def clear_patient_form(self):
        """Clear patient form"""
        for field, entry in self.patient_entries.items():
            if isinstance(entry, tk.Entry):
                entry.delete(0, tk.END)
                if field in ['room_charges', 'medicine_charges', 'doctor_charges', 'other_charges']:
                    entry.insert(0, "0")
            elif isinstance(entry, tk.StringVar):
                if field == 'gender':
                    entry.set("Male")
                elif field == 'room_type':
                    entry.set("General Ward")
                elif field == 'status':
                    entry.set("Admitted")
                else:
                    entry.set("")

        self.address_text.delete("1.0", tk.END)
        if 'admission_date' in self.patient_entries:
            self.patient_entries['admission_date'].delete(0, tk.END)
            self.patient_entries['admission_date'].insert(0, datetime.datetime.now().strftime("%Y-%m-%d"))
        self.calculate_total()

    def show_patient_details(self):
        """Show patient details"""
        self.clear_right_frame()

        # Background
        try:
            bg_image = Image.open("q9.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#f0f0f0")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Main frame
        main_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1400, height=700)

        # Title
        title = tk.Label(main_frame, text="PATIENT DETAILS",
                         font=("Arial", 24, "bold"), bg="white", fg="#2c3e50")
        title.pack(pady=20)

        # Search frame
        search_frame = tk.Frame(main_frame, bg="white")
        search_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(search_frame, text="Search:", font=("Arial", 12, "bold"),
                 bg="white").pack(side=tk.LEFT, padx=5)

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                font=("Arial", 12), width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        search_entry.bind('<Return>', lambda e: self.search_patients())

        tk.Button(search_frame, text="Search", font=("Arial", 10, "bold"),
                  bg="#3498db", fg="white", command=self.search_patients).pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Show All", font=("Arial", 10, "bold"),
                  bg="#27ae60", fg="white", command=self.show_all_patients).pack(side=tk.LEFT, padx=5)

        # Table frame
        table_frame = tk.Frame(main_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Create treeview
        columns = ("ID", "Name", "Age", "Gender", "Phone", "Disease", "Doctor", "Room Type", "Status", "Balance")
        self.patient_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        # Configure columns
        for col in columns:
            self.patient_tree.heading(col, text=col)
            self.patient_tree.column(col, width=100)

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.patient_tree.yview)
        self.patient_tree.configure(yscrollcommand=scrollbar.set)

        self.patient_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Action buttons
        action_frame = tk.Frame(main_frame, bg="white")
        action_frame.pack(pady=10)

        tk.Button(action_frame, text="Refresh", font=("Arial", 10, "bold"),
                  bg="#3498db", fg="white", command=self.show_all_patients).pack(side=tk.LEFT, padx=5)
        tk.Button(action_frame, text="Delete Selected", font=("Arial", 10, "bold"),
                  bg="#e74c3c", fg="white", command=self.delete_patient).pack(side=tk.LEFT, padx=5)
        tk.Button(action_frame, text="Export to CSV", font=("Arial", 10, "bold"),
                  bg="#9b59b6", fg="white", command=self.export_patients).pack(side=tk.LEFT, padx=5)

        # Load initial data
        self.show_all_patients()

    def show_all_patients(self):
        """Show all patients in the table"""
        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)

        self.cursor.execute('''
            SELECT patient_id, name, age, gender, phone, disease, doctor, room_type, status, balance 
            FROM patients
        ''')
        patients = self.cursor.fetchall()

        for patient in patients:
            self.patient_tree.insert("", tk.END, values=patient)

    def search_patients(self):
        """Search patients based on search term"""
        search_term = self.search_var.get().strip()
        if not search_term:
            self.show_all_patients()
            return

        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)

        self.cursor.execute('''
            SELECT patient_id, name, age, gender, phone, disease, doctor, room_type, status, balance 
            FROM patients 
            WHERE patient_id LIKE ? OR name LIKE ? OR phone LIKE ? OR disease LIKE ? OR room_type LIKE ?
        ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))

        patients = self.cursor.fetchall()
        for patient in patients:
            self.patient_tree.insert("", tk.END, values=patient)

    def delete_patient(self):
        """Delete selected patient"""
        selected = self.patient_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a patient to delete!")
            return

        patient_id = self.patient_tree.item(selected[0])['values'][0]
        patient_name = self.patient_tree.item(selected[0])['values'][1]

        if messagebox.askyesno("Confirm Delete", f"Delete patient {patient_name} (ID: {patient_id})?"):
            self.cursor.execute("DELETE FROM patients WHERE patient_id=?", (patient_id,))
            self.conn.commit()
            messagebox.showinfo("Success", "Patient deleted successfully!")
            self.show_all_patients()

    def export_patients(self):
        """Export patients to CSV"""
        try:
            filename = f"patients_export_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Patient ID", "Name", "Age", "Gender", "Phone", "Disease",
                                 "Doctor", "Room Type", "Status", "Balance"])

                self.cursor.execute('''
                    SELECT patient_id, name, age, gender, phone, disease, doctor, room_type, status, balance 
                    FROM patients
                ''')
                patients = self.cursor.fetchall()

                for patient in patients:
                    writer.writerow(patient)

            messagebox.showinfo("Success", f"Patients exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")

    def show_billing(self):
        """Show billing system"""
        self.clear_right_frame()

        # Background
        try:
            bg_image = Image.open("q4.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#f5f5f5")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Main frame
        main_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1400, height=700)

        # Title
        title = tk.Label(main_frame, text="BILLING & PAYMENTS",
                         font=("Arial", 24, "bold"), bg="white", fg="#2c3e50")
        title.pack(pady=20)

        # Patient selection
        selection_frame = tk.Frame(main_frame, bg="white")
        selection_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(selection_frame, text="Select Patient:", font=("Arial", 12, "bold"),
                 bg="white").pack(side=tk.LEFT, padx=5)

        self.billing_patient_var = tk.StringVar()
        patient_combo = ttk.Combobox(selection_frame, textvariable=self.billing_patient_var,
                                     font=("Arial", 12), width=30, state="readonly")
        patient_combo.pack(side=tk.LEFT, padx=5)

        # Load patients
        self.cursor.execute("SELECT patient_id, name FROM patients")
        patients = self.cursor.fetchall()
        patient_combo['values'] = [f"{pid} - {name}" for pid, name in patients]

        tk.Button(selection_frame, text="Load Bill", font=("Arial", 10, "bold"),
                  bg="#3498db", fg="white", command=self.load_patient_bill).pack(side=tk.LEFT, padx=10)

        # Bill details
        bill_frame = tk.LabelFrame(main_frame, text="Bill Details",
                                   font=("Arial", 12, "bold"), bg="white")
        bill_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Bill information
        bill_info_frame = tk.Frame(bill_frame, bg="white")
        bill_info_frame.pack(fill=tk.X, pady=10)

        bill_labels = ["Total Amount:", "Paid Amount:", "Balance Due:", "Payment Amount:"]
        self.bill_vars = {}

        for i, label in enumerate(bill_labels):
            tk.Label(bill_info_frame, text=label, font=("Arial", 11, "bold"),
                     bg="white").grid(row=i, column=0, sticky="w", pady=8, padx=10)

            var = tk.StringVar()
            entry = tk.Entry(bill_info_frame, textvariable=var, font=("Arial", 11),
                             width=20, state="readonly" if label != "Payment Amount:" else "normal")
            entry.grid(row=i, column=1, sticky="w", pady=8, padx=10)
            self.bill_vars[label.lower().replace(" ", "_").replace(":", "")] = var

        # Payment buttons
        payment_frame = tk.Frame(bill_frame, bg="white")
        payment_frame.pack(pady=20)

        tk.Button(payment_frame, text="Process Payment", font=("Arial", 12, "bold"),
                  bg="#27ae60", fg="white", width=15, command=self.process_payment).pack(side=tk.LEFT, padx=10)
        tk.Button(payment_frame, text="UPI Payment", font=("Arial", 12, "bold"),
                  bg="#9b59b6", fg="white", width=15, command=self.upi_payment).pack(side=tk.LEFT, padx=10)
        tk.Button(payment_frame, text="Generate Receipt", font=("Arial", 12, "bold"),
                  bg="#3498db", fg="white", width=15, command=self.generate_receipt).pack(side=tk.LEFT, padx=10)

    def load_patient_bill(self):
        """Load selected patient's bill"""
        selection = self.billing_patient_var.get()
        if not selection:
            messagebox.showwarning("Warning", "Please select a patient!")
            return

        patient_id = selection.split(" - ")[0]

        self.cursor.execute('''
            SELECT total_amount, paid_amount, balance FROM patients WHERE patient_id=?
        ''', (patient_id,))

        result = self.cursor.fetchone()
        if result:
            total, paid, balance = result
            self.bill_vars['total_amount'].set(f"₹{total:,.2f}")
            self.bill_vars['paid_amount'].set(f"₹{paid:,.2f}")
            self.bill_vars['balance_due'].set(f"₹{balance:,.2f}")
            self.bill_vars['payment_amount'].set("")
            self.current_billing_patient = patient_id

            # Get patient name for UPI payment
            self.cursor.execute('SELECT name FROM patients WHERE patient_id=?', (patient_id,))
            patient_name = self.cursor.fetchone()[0]
            self.current_patient_info = {"id": patient_id, "name": patient_name}
        else:
            messagebox.showerror("Error", "Patient not found!")

    def process_payment(self):
        """Process payment for selected patient"""
        if not hasattr(self, 'current_billing_patient'):
            messagebox.showwarning("Warning", "Please load a patient bill first!")
            return

        try:
            payment_text = self.bill_vars['payment_amount'].get().replace('₹', '').replace(',', '').strip()
            payment_amount = float(payment_text) if payment_text else 0

            if payment_amount <= 0:
                messagebox.showwarning("Warning", "Please enter a valid payment amount!")
                return

            # Get current balance
            self.cursor.execute('''
                SELECT paid_amount, balance FROM patients WHERE patient_id=?
            ''', (self.current_billing_patient,))

            current_paid, current_balance = self.cursor.fetchone()
            new_paid = current_paid + payment_amount
            new_balance = current_balance - payment_amount

            if new_balance < 0:
                messagebox.showwarning("Warning", "Payment amount exceeds balance due!")
                return

            # Update database
            self.cursor.execute('''
                UPDATE patients SET paid_amount=?, balance=? WHERE patient_id=?
            ''', (new_paid, new_balance, self.current_billing_patient))

            self.conn.commit()
            messagebox.showinfo("Success", f"Payment of ₹{payment_amount:,.2f} processed successfully!")
            self.load_patient_bill()

        except ValueError:
            messagebox.showerror("Error", "Please enter a valid payment amount!")

    def upi_payment(self):
        """Open UPI payment window"""
        if not hasattr(self, 'current_billing_patient'):
            messagebox.showwarning("Warning", "Please load a patient bill first!")
            return

        try:
            payment_text = self.bill_vars['payment_amount'].get().replace('₹', '').replace(',', '').strip()
            payment_amount = float(payment_text) if payment_text else 0

            if payment_amount <= 0:
                messagebox.showwarning("Warning", "Please enter a valid payment amount first!")
                return

            # Open UPI payment window
            upi_window = UPIPaymentWindow(self.root, self.current_patient_info, payment_amount)
            self.root.wait_window(upi_window.payment_window)

            # Check if payment was successful
            if hasattr(upi_window, 'payment_result') and upi_window.payment_result["success"]:
                transaction_id = upi_window.payment_result.get("transaction_id")
                self.process_upi_payment(payment_amount, transaction_id)

        except ValueError:
            messagebox.showerror("Error", "Please enter a valid payment amount!")

    def process_upi_payment(self, payment_amount, transaction_id=None):
        """Process UPI payment"""
        try:
            self.cursor.execute('''
                SELECT paid_amount, balance FROM patients WHERE patient_id=?
            ''', (self.current_billing_patient,))

            current_paid, current_balance = self.cursor.fetchone()
            new_paid = current_paid + payment_amount
            new_balance = current_balance - payment_amount

            self.cursor.execute('''
                UPDATE patients SET paid_amount=?, balance=? WHERE patient_id=?
            ''', (new_paid, new_balance, self.current_billing_patient))

            self.conn.commit()

            if transaction_id:
                messagebox.showinfo("Success",
                                    f"UPI Payment of ₹{payment_amount:,.2f} processed!\n"
                                    f"Transaction ID: {transaction_id}")
            else:
                messagebox.showinfo("Success", f"UPI Payment of ₹{payment_amount:,.2f} processed!")

            self.load_patient_bill()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to process UPI payment: {str(e)}")

    def generate_receipt(self):
        """Generate payment receipt"""
        if not hasattr(self, 'current_billing_patient'):
            messagebox.showwarning("Warning", "Please load a patient bill first!")
            return

        # Create receipt window
        receipt_window = tk.Toplevel(self.root)
        receipt_window.title("Payment Receipt")
        receipt_window.geometry("400x500")
        receipt_window.configure(bg="white")

        # Get patient info
        selection = self.billing_patient_var.get()
        patient_id = selection.split(" - ")[0]
        patient_name = selection.split(" - ")[1]

        self.cursor.execute('SELECT total_amount, paid_amount, balance FROM patients WHERE patient_id=?', (patient_id,))
        total, paid, balance = self.cursor.fetchone()

        receipt_text = f"""
        MEDCARE HOSPITAL
        {'=' * 30}

        Patient ID: {patient_id}
        Patient Name: {patient_name}
        Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

        {'-' * 30}

        Total Amount: ₹{total:,.2f}
        Amount Paid: ₹{paid:,.2f}
        Balance Due: ₹{balance:,.2f}

        {'=' * 30}

        Payment Status: {'FULLY PAID' if balance == 0 else 'PARTIALLY PAID'}

        Thank you for your payment!
        """

        tk.Label(receipt_window, text="PAYMENT RECEIPT",
                 font=("Arial", 16, "bold"), bg="white", fg="#2c3e50").pack(pady=20)

        receipt_widget = tk.Text(receipt_window, font=("Courier", 10),
                                 width=45, height=25, bg="white")
        receipt_widget.pack(padx=20, pady=10)
        receipt_widget.insert(tk.END, receipt_text)
        receipt_widget.config(state=tk.DISABLED)

    def show_appointments(self):
        """Show appointments management"""
        self.clear_right_frame()

        # Background
        try:
            bg_image = Image.open("q8.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#f9f9f9")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Main frame
        main_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1400, height=700)

        # Title
        title = tk.Label(main_frame, text="APPOINTMENT MANAGEMENT",
                         font=("Arial", 24, "bold"), bg="white", fg="#2c3e50")
        title.pack(pady=20)

        # Appointment form
        form_frame = tk.Frame(main_frame, bg="white")
        form_frame.pack(fill=tk.X, padx=20, pady=10)

        fields = [
            ("Appointment ID:", "appointment_id"),
            ("Patient Name:", "patient_name"),
            ("Doctor:", "doctor"),
            ("Date (YYYY-MM-DD):", "date"),
            ("Time:", "time"),
            ("Reason:", "reason")
        ]

        self.appointment_entries = {}
        for i, (label, field) in enumerate(fields):
            tk.Label(form_frame, text=label, font=("Arial", 10, "bold"),
                     bg="white").grid(row=i // 2, column=(i % 2) * 2, sticky="w", pady=5, padx=5)

            if field == "doctor":
                doctor_var = tk.StringVar()
                doctor_combo = ttk.Combobox(form_frame, textvariable=doctor_var,
                                            font=("Arial", 10), width=20, state="readonly")
                doctor_combo.grid(row=i // 2, column=(i % 2) * 2 + 1, sticky="w", pady=5, padx=5)
                # Populate doctors
                self.cursor.execute("SELECT name FROM doctors")
                doctors = [row[0] for row in self.cursor.fetchall()]
                doctor_combo['values'] = doctors
                if doctors:
                    doctor_combo.set(doctors[0])
                self.appointment_entries[field] = doctor_var
            elif field == "time":
                time_var = tk.StringVar(value="10:00 AM")
                time_combo = ttk.Combobox(form_frame, textvariable=time_var,
                                          font=("Arial", 10), width=20, state="readonly")
                time_combo['values'] = ["09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM",
                                        "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"]
                time_combo.grid(row=i // 2, column=(i % 2) * 2 + 1, sticky="w", pady=5, padx=5)
                self.appointment_entries[field] = time_var
            else:
                entry = tk.Entry(form_frame, font=("Arial", 10), width=22)
                entry.grid(row=i // 2, column=(i % 2) * 2 + 1, sticky="w", pady=5, padx=5)
                if field == "date":
                    entry.insert(0, datetime.datetime.now().strftime("%Y-%m-%d"))
                    # Add placeholder text
                    entry.config(fg="gray")
                    entry.bind("<FocusIn>", lambda e: self.on_date_focus_in(e))
                    entry.bind("<FocusOut>", lambda e: self.on_date_focus_out(e))
                self.appointment_entries[field] = entry

        # Add date validation message label
        self.date_validation_label = tk.Label(form_frame, text="", font=("Arial", 9),
                                              bg="white", fg="red")
        self.date_validation_label.grid(row=3, column=2, sticky="w", pady=5, padx=5, columnspan=2)

        # Buttons
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.grid(row=4, column=0, columnspan=4, pady=10)

        tk.Button(button_frame, text="Book Appointment", font=("Arial", 10, "bold"),
                  bg="#27ae60", fg="white", command=self.book_appointment).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Clear Form", font=("Arial", 10, "bold"),
                  bg="#e67e22", fg="white", command=self.clear_appointment_form).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Check Date Validity", font=("Arial", 10, "bold"),
                  bg="#3498db", fg="white", command=lambda: self.validate_appointment_date(show_message=True)).pack(
            side=tk.LEFT, padx=5)

        # Bind date validation on key release
        if "date" in self.appointment_entries:
            self.appointment_entries["date"].bind("<KeyRelease>", lambda e: self.validate_appointment_date())

        # Appointments table
        table_frame = tk.Frame(main_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columns = ("ID", "Patient", "Doctor", "Date", "Time", "Reason", "Status")
        self.appointment_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

        for col in columns:
            self.appointment_tree.heading(col, text=col)
            self.appointment_tree.column(col, width=120)

        # Load appointments
        self.cursor.execute("SELECT * FROM appointments")
        appointments = self.cursor.fetchall()

        for appointment in appointments:
            self.appointment_tree.insert("", tk.END, values=appointment)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.appointment_tree.yview)
        self.appointment_tree.configure(yscrollcommand=scrollbar.set)

        self.appointment_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Action buttons for table
        table_button_frame = tk.Frame(main_frame, bg="white")
        table_button_frame.pack(pady=10)

        tk.Button(table_button_frame, text="Refresh Appointments", font=("Arial", 10, "bold"),
                  bg="#3498db", fg="white", command=self.refresh_appointments).pack(side=tk.LEFT, padx=5)
        tk.Button(table_button_frame, text="Cancel Selected", font=("Arial", 10, "bold"),
                  bg="#e74c3c", fg="white", command=self.cancel_appointment).pack(side=tk.LEFT, padx=5)
        tk.Button(table_button_frame, text="Mark as Completed", font=("Arial", 10, "bold"),
                  bg="#27ae60", fg="white", command=self.complete_appointment).pack(side=tk.LEFT, padx=5)

    def on_date_focus_in(self, event):
        """Handle focus in event for date field"""
        if event.widget.get() == datetime.datetime.now().strftime("%Y-%m-%d"):
            event.widget.delete(0, tk.END)
            event.widget.config(fg="black")

    def on_date_focus_out(self, event):
        """Handle focus out event for date field"""
        if not event.widget.get():
            event.widget.insert(0, datetime.datetime.now().strftime("%Y-%m-%d"))
            event.widget.config(fg="gray")

    def validate_appointment_date(self, show_message=False):
        """Validate the appointment date"""
        date_str = self.appointment_entries['date'].get().strip()

        if not date_str:
            self.date_validation_label.config(text="Date is required!", fg="red")
            return False

        # Check format YYYY-MM-DD
        date_pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(date_pattern, date_str):
            self.date_validation_label.config(text="Invalid format. Use YYYY-MM-DD", fg="red")
            return False

        try:
            # Parse the date
            appointment_date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
            today = datetime.date.today()

            # Check if date is in the past
            if appointment_date < today:
                self.date_validation_label.config(text="Date cannot be in the past!", fg="red")
                return False

            # Check if date is too far in the future (e.g., more than 1 year)
            max_future_date = today + datetime.timedelta(days=365)
            if appointment_date > max_future_date:
                self.date_validation_label.config(text="Date cannot be more than 1 year in the future!", fg="red")
                return False

            # Check if it's a valid date (already done by strptime)
            # Additional check for February 30, April 31, etc.
            # strptime already handles this, but we can double-check
            if appointment_date.month == 2 and appointment_date.day > 29:
                self.date_validation_label.config(text="Invalid date for February!", fg="red")
                return False

            # Check for weekends (optional - you can remove this if appointments are allowed on weekends)
            if appointment_date.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
                self.date_validation_label.config(text="Appointments not available on weekends!", fg="orange")
                if show_message:
                    messagebox.showwarning("Weekend Appointment",
                                           "Note: This is a weekend appointment. Please confirm with the doctor's availability.")
                return True  # Still valid but with warning

            # Check if doctor has availability on this day
            doctor_name = self.appointment_entries['doctor'].get()
            if doctor_name:
                self.cursor.execute("SELECT availability FROM doctors WHERE name=?", (doctor_name,))
                result = self.cursor.fetchone()
                if result:
                    availability = result[0]
                    day_name = appointment_date.strftime("%a")  # Mon, Tue, etc.
                    if day_name not in availability:
                        self.date_validation_label.config(text=f"Doctor may not be available on {day_name}",
                                                          fg="orange")
                        if show_message:
                            messagebox.showwarning("Availability",
                                                   f"Doctor's availability: {availability}\nCheck if {day_name} is included.")
                        return True  # Still valid but with warning

            # Valid date
            if show_message:
                messagebox.showinfo("Date Valid", "The date is valid!")
            self.date_validation_label.config(text="✓ Date is valid", fg="green")
            return True

        except ValueError as e:
            self.date_validation_label.config(text=f"Invalid date: {str(e)}", fg="red")
            return False

    def book_appointment(self):
        """Book new appointment"""
        try:
            appointment_id = self.appointment_entries['appointment_id'].get().strip()
            patient_name = self.appointment_entries['patient_name'].get().strip()

            if not appointment_id or not patient_name:
                messagebox.showerror("Error", "Appointment ID and Patient Name are required!")
                return

            # Validate date before booking
            if not self.validate_appointment_date():
                messagebox.showerror("Error", "Please fix the date errors before booking!")
                return

            # Check if appointment ID already exists
            self.cursor.execute("SELECT * FROM appointments WHERE appointment_id=?", (appointment_id,))
            if self.cursor.fetchone():
                messagebox.showerror("Error", "Appointment ID already exists!")
                return

            # Check if patient has too many upcoming appointments (optional limit)
            self.cursor.execute('''SELECT COUNT(*) FROM appointments 
                                  WHERE patient_name=? AND status='Scheduled' 
                                  AND date >= ?''',
                                (patient_name, datetime.datetime.now().strftime("%Y-%m-%d")))
            appointment_count = self.cursor.fetchone()[0]
            if appointment_count >= 3:  # Limit to 3 upcoming appointments
                if not messagebox.askyesno("Too Many Appointments",
                                           f"Patient already has {appointment_count} upcoming appointments.\nBook anyway?"):
                    return

            # Check doctor's schedule for the same date and time
            doctor_name = self.appointment_entries['doctor'].get()
            date = self.appointment_entries['date'].get()
            time = self.appointment_entries['time'].get()

            self.cursor.execute('''SELECT COUNT(*) FROM appointments 
                                  WHERE doctor=? AND date=? AND time=? AND status='Scheduled' ''',
                                (doctor_name, date, time))
            doctor_busy_count = self.cursor.fetchone()[0]
            if doctor_busy_count > 0:
                if not messagebox.askyesno("Doctor Busy",
                                           f"Doctor already has an appointment at {time} on {date}.\nBook anyway?"):
                    return

            # Insert the appointment
            self.cursor.execute('''
                INSERT INTO appointments VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                appointment_id,
                patient_name,
                doctor_name,
                date,
                time,
                self.appointment_entries['reason'].get(),
                "Scheduled"
            ))

            self.conn.commit()
            messagebox.showinfo("Success", f"Appointment booked successfully!\n\n"
                                           f"ID: {appointment_id}\n"
                                           f"Patient: {patient_name}\n"
                                           f"Doctor: {doctor_name}\n"
                                           f"Date: {date}\n"
                                           f"Time: {time}")
            self.clear_appointment_form()
            self.refresh_appointments()

        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Appointment ID already exists!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to book appointment: {str(e)}")

    def refresh_appointments(self):
        """Refresh appointments table"""
        # Clear current table
        for item in self.appointment_tree.get_children():
            self.appointment_tree.delete(item)

        # Load appointments
        self.cursor.execute("SELECT * FROM appointments ORDER BY date, time")
        appointments = self.cursor.fetchall()

        # Color coding based on status and date
        for appointment in appointments:
            status = appointment[6]  # Status is the 7th column
            appointment_date = appointment[3]  # Date is the 4th column

            # Determine tag based on status
            tag = "scheduled"
            if status == "Completed":
                tag = "completed"
            elif status == "Cancelled":
                tag = "cancelled"
            else:
                # Check if appointment is today or in the past
                try:
                    app_date = datetime.datetime.strptime(appointment_date, "%Y-%m-%d").date()
                    today = datetime.date.today()
                    if app_date < today:
                        tag = "past"
                    elif app_date == today:
                        tag = "today"
                except:
                    pass

            item = self.appointment_tree.insert("", tk.END, values=appointment, tags=(tag,))

        # Configure tag colors
        self.appointment_tree.tag_configure("scheduled", background="white")
        self.appointment_tree.tag_configure("completed", background="#d4edda")  # Light green
        self.appointment_tree.tag_configure("cancelled", background="#f8d7da")  # Light red
        self.appointment_tree.tag_configure("past", background="#f0f0f0", foreground="gray")
        self.appointment_tree.tag_configure("today", background="#fff3cd")  # Light yellow

    def cancel_appointment(self):
        """Cancel selected appointment"""
        selected = self.appointment_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an appointment to cancel!")
            return

        appointment_id = self.appointment_tree.item(selected[0])['values'][0]
        patient_name = self.appointment_tree.item(selected[0])['values'][1]
        date = self.appointment_tree.item(selected[0])['values'][3]

        if messagebox.askyesno("Confirm Cancel",
                               f"Cancel appointment for {patient_name} on {date} (ID: {appointment_id})?"):
            self.cursor.execute("UPDATE appointments SET status='Cancelled' WHERE appointment_id=?", (appointment_id,))
            self.conn.commit()
            messagebox.showinfo("Success", "Appointment cancelled!")
            self.refresh_appointments()

    def complete_appointment(self):
        """Mark selected appointment as completed"""
        selected = self.appointment_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an appointment to mark as completed!")
            return

        appointment_id = self.appointment_tree.item(selected[0])['values'][0]
        patient_name = self.appointment_tree.item(selected[0])['values'][1]

        if messagebox.askyesno("Confirm Completion",
                               f"Mark appointment for {patient_name} as completed?"):
            self.cursor.execute("UPDATE appointments SET status='Completed' WHERE appointment_id=?", (appointment_id,))
            self.conn.commit()
            messagebox.showinfo("Success", "Appointment marked as completed!")
            self.refresh_appointments()

    def clear_appointment_form(self):
        """Clear appointment form"""
        for field, entry in self.appointment_entries.items():
            if isinstance(entry, tk.Entry):
                entry.delete(0, tk.END)
                if field == "date":
                    entry.insert(0, datetime.datetime.now().strftime("%Y-%m-%d"))
                    entry.config(fg="gray")
            elif isinstance(entry, tk.StringVar):
                if field == "doctor":
                    # Reset to first doctor
                    self.cursor.execute("SELECT name FROM doctors")
                    doctors = [row[0] for row in self.cursor.fetchall()]
                    if doctors:
                        entry.set(doctors[0])
                elif field == "time":
                    entry.set("10:00 AM")
                else:
                    entry.set("")

        # Clear validation message
        self.date_validation_label.config(text="")

    def show_ward_management(self):
        """Show ward management"""
        self.clear_right_frame()

        # Background
        try:
            bg_image = Image.open("dr.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#f0f0f0")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Main frame
        main_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1400, height=700)

        # Title
        title = tk.Label(main_frame, text="WARD MANAGEMENT",
                         font=("Arial", 24, "bold"), bg="white", fg="#2c3e50")
        title.pack(pady=20)

        # Ward statistics
        stats_frame = tk.Frame(main_frame, bg="white")
        stats_frame.pack(fill=tk.X, padx=20, pady=10)

        # Get ward statistics
        self.cursor.execute("SELECT COUNT(*) FROM patients WHERE room_type='General Ward' AND status='Admitted'")
        general_ward = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM patients WHERE room_type='ICU' AND status='Admitted'")
        icu = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM patients WHERE room_type='Private Room' AND status='Admitted'")
        private_room = self.cursor.fetchone()[0]

        stats_data = [
            ("General Ward", general_ward, "#3498db"),
            ("ICU", icu, "#e74c3c"),
            ("Private Room", private_room, "#2ecc71"),
            ("Total Admitted", general_ward + icu + private_room, "#f39c12")
        ]

        for i, (ward_type, count, color) in enumerate(stats_data):
            card = tk.Frame(stats_frame, bg=color, relief=tk.RAISED, bd=2)
            card.grid(row=0, column=i, padx=10, pady=5, sticky="nsew")

            stats_frame.grid_columnconfigure(i, weight=1)

            tk.Label(card, text=ward_type, font=("Arial", 12, "bold"),
                     bg=color, fg="white").pack(pady=5)
            tk.Label(card, text=str(count), font=("Arial", 16, "bold"),
                     bg=color, fg="white").pack(pady=5)

        # Ward details
        details_frame = tk.Frame(main_frame, bg="white")
        details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Create notebook for different wards
        notebook = ttk.Notebook(details_frame)

        # General Ward tab
        general_frame = tk.Frame(notebook, bg="white")
        self.create_ward_table(general_frame, "General Ward")
        notebook.add(general_frame, text="General Ward")

        # ICU tab
        icu_frame = tk.Frame(notebook, bg="white")
        self.create_ward_table(icu_frame, "ICU")
        notebook.add(icu_frame, text="ICU")

        # Private Room tab
        private_frame = tk.Frame(notebook, bg="white")
        self.create_ward_table(private_frame, "Private Room")
        notebook.add(private_frame, text="Private Rooms")

        notebook.pack(fill=tk.BOTH, expand=True)

    def create_ward_table(self, parent, ward_type):
        """Create ward table"""
        table_frame = tk.Frame(parent, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("Patient ID", "Name", "Admission Date", "Disease", "Doctor", "Status")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        # Load ward patients
        self.cursor.execute('''
            SELECT patient_id, name, admission_date, disease, doctor, status 
            FROM patients 
            WHERE room_type=? AND status='Admitted'
        ''', (ward_type,))

        patients = self.cursor.fetchall()
        for patient in patients:
            tree.insert("", tk.END, values=patient)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def show_reports(self):
        """Show reports"""
        self.clear_right_frame()

        # Background
        try:
            bg_image = Image.open("q6.png")
            bg_image = bg_image.resize((1550, 800), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(self.right_frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            bg_label = tk.Label(self.right_frame, bg="#f9f9f9")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Main frame
        main_frame = tk.Frame(self.right_frame, bg="white", relief=tk.RAISED, bd=3)
        main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1400, height=700)

        # Title
        title = tk.Label(main_frame, text="REPORTS & ANALYTICS",
                         font=("Arial", 24, "bold"), bg="white", fg="#2c3e50")
        title.pack(pady=20)

        # Report buttons
        reports_frame = tk.Frame(main_frame, bg="white")
        reports_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=30)

        reports = [
            ("📊 Patient Reports", self.generate_patient_report, "#3498db"),
            ("💰 Financial Reports", self.generate_financial_report, "#27ae60"),
            ("👨‍⚕️ Doctor Reports", self.generate_doctor_report, "#9b59b6"),
            ("🏥 Ward Reports", self.generate_ward_report, "#e67e22"),
            ("📈 Monthly Reports", self.generate_monthly_report, "#1abc9c"),
            ("🧪 Lab Reports", self.export_lab_reports, "#f39c12"),
            ("💊 Pharmacy Reports", self.export_pharmacy_orders, "#34495e"),
            ("📋 Export All Reports", self.export_all_reports, "#2c3e50"),
        ]

        # Create buttons in 2x4 grid
        for i, (text, command, color) in enumerate(reports):
            row = i // 4
            col = i % 4

            btn = tk.Button(reports_frame, text=text, font=("Arial", 12, "bold"),
                            bg=color, fg="white", width=15, height=2,
                            command=command)
            btn.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

            reports_frame.grid_rowconfigure(row, weight=1)
            reports_frame.grid_columnconfigure(col, weight=1)

    # Lab and Pharmacy methods
    def order_lab_test(self):
        """Order lab test"""
        # Create a simple order form
        order_window = tk.Toplevel(self.root)
        order_window.title("Order Lab Test")
        order_window.geometry("500x400")
        order_window.configure(bg="white")

        tk.Label(order_window, text="Order Lab Test",
                 font=("Arial", 18, "bold"), bg="white", fg="#2c3e50").pack(pady=20)

        # Generate test ID
        test_id = f"LAB{random.randint(1000, 9999)}"

        # Simple form
        form_frame = tk.Frame(order_window, bg="white")
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Test ID:", font=("Arial", 10, "bold"),
                 bg="white").grid(row=0, column=0, sticky="w", pady=5)
        tk.Label(form_frame, text=test_id, font=("Arial", 10),
                 bg="white", fg="#2c3e50").grid(row=0, column=1, sticky="w", pady=5)

        tk.Label(form_frame, text="Patient ID:", font=("Arial", 10, "bold"),
                 bg="white").grid(row=1, column=0, sticky="w", pady=5)
        patient_entry = tk.Entry(form_frame, font=("Arial", 10), width=20)
        patient_entry.grid(row=1, column=1, sticky="w", pady=5)

        tk.Label(form_frame, text="Test Type:", font=("Arial", 10, "bold"),
                 bg="white").grid(row=2, column=0, sticky="w", pady=5)
        test_combo = ttk.Combobox(form_frame, font=("Arial", 10), width=18, state="readonly")
        test_combo['values'] = ['Blood Test', 'Urine Test', 'X-Ray', 'MRI', 'CT Scan']
        test_combo.grid(row=2, column=1, sticky="w", pady=5)
        test_combo.current(0)

        def submit_order():
            if patient_entry.get().strip():
                messagebox.showinfo("Success", f"Lab test ordered!\nTest ID: {test_id}")
                order_window.destroy()
            else:
                messagebox.showerror("Error", "Please enter Patient ID!")

        tk.Button(order_window, text="Submit Order", font=("Arial", 12, "bold"),
                  bg="#1abc9c", fg="white", command=submit_order).pack(pady=20)

    def view_lab_reports(self):
        """View lab reports"""
        messagebox.showinfo("Lab Reports", "This would show lab reports in a real application.")

    def order_medicines(self):
        """Order medicines"""
        order_window = tk.Toplevel(self.root)
        order_window.title("Order Medicines")
        order_window.geometry("600x500")
        order_window.configure(bg="white")

        tk.Label(order_window, text="Order Medicines",
                 font=("Arial", 18, "bold"), bg="white", fg="#2c3e50").pack(pady=20)

        # Generate order ID
        order_id = f"PHARM{random.randint(1000, 9999)}"

        # Simple form
        form_frame = tk.Frame(order_window, bg="white")
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Order ID:", font=("Arial", 10, "bold"),
                 bg="white").grid(row=0, column=0, sticky="w", pady=5)
        tk.Label(form_frame, text=order_id, font=("Arial", 10),
                 bg="white", fg="#2c3e50").grid(row=0, column=1, sticky="w", pady=5)

        tk.Label(form_frame, text="Patient ID:", font=("Arial", 10, "bold"),
                 bg="white").grid(row=1, column=0, sticky="w", pady=5)
        patient_entry = tk.Entry(form_frame, font=("Arial", 10), width=20)
        patient_entry.grid(row=1, column=1, sticky="w", pady=5)

        tk.Label(form_frame, text="Medicines:", font=("Arial", 10, "bold"),
                 bg="white").grid(row=2, column=0, sticky="w", pady=5)

        # Checkboxes for common medicines
        med_frame = tk.Frame(form_frame, bg="white")
        med_frame.grid(row=2, column=1, sticky="w", pady=5)

        medicines = ["Paracetamol", "Amoxicillin", "Cetirizine", "Omeprazole"]
        med_vars = []

        for med in medicines:
            var = tk.BooleanVar()
            med_vars.append((med, var))
            tk.Checkbutton(med_frame, text=med, variable=var,
                           bg="white").pack(anchor="w")

        def submit_order():
            if patient_entry.get().strip():
                selected = [med for med, var in med_vars if var.get()]
                if selected:
                    messagebox.showinfo("Success", f"Medicines ordered!\nOrder ID: {order_id}")
                    order_window.destroy()
                else:
                    messagebox.showerror("Error", "Please select at least one medicine!")
            else:
                messagebox.showerror("Error", "Please enter Patient ID!")

        tk.Button(order_window, text="Submit Order", font=("Arial", 12, "bold"),
                  bg="#27ae60", fg="white", command=submit_order).pack(pady=20)

    def view_pharmacy_orders(self):
        """View pharmacy orders"""
        messagebox.showinfo("Pharmacy Orders", "This would show pharmacy orders in a real application.")

    # Report generation methods
    def generate_patient_report(self):
        try:
            filename = f"patient_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Patient ID", "Name", "Age", "Gender", "Disease", "Doctor", "Status"])

                self.cursor.execute('SELECT patient_id, name, age, gender, disease, doctor, status FROM patients')
                for row in self.cursor.fetchall():
                    writer.writerow(row)

            messagebox.showinfo("Success", f"Patient report generated: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")

    def generate_financial_report(self):
        try:
            filename = f"financial_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Patient ID", "Name", "Total Amount", "Paid Amount", "Balance"])

                self.cursor.execute('SELECT patient_id, name, total_amount, paid_amount, balance FROM patients')
                for row in self.cursor.fetchall():
                    writer.writerow(row)

            messagebox.showinfo("Success", f"Financial report generated: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")

    def generate_doctor_report(self):
        try:
            filename = f"doctor_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Doctor ID", "Name", "Specialization", "Phone", "Email", "Experience", "Availability"])

                self.cursor.execute(
                    'SELECT doctor_id, name, specialization, phone, email, experience, availability FROM doctors')
                for row in self.cursor.fetchall():
                    writer.writerow(row)

            messagebox.showinfo("Success", f"Doctor report generated: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")

    def generate_ward_report(self):
        try:
            filename = f"ward_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Ward Type", "Patient ID", "Name", "Admission Date", "Status"])

                for ward_type in ['General Ward', 'ICU', 'Private Room']:
                    self.cursor.execute('''
                        SELECT patient_id, name, admission_date, status 
                        FROM patients WHERE room_type=?
                    ''', (ward_type,))
                    for row in self.cursor.fetchall():
                        writer.writerow([ward_type] + list(row))

            messagebox.showinfo("Success", f"Ward report generated: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")

    def generate_monthly_report(self):
        try:
            current_month = datetime.datetime.now().strftime("%Y-%m")
            filename = f"monthly_report_{current_month}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Monthly Report for", current_month])
                writer.writerow(["Patient ID", "Name", "Admission Date", "Disease", "Total Amount"])

                self.cursor.execute('''
                    SELECT patient_id, name, admission_date, disease, total_amount 
                    FROM patients WHERE admission_date LIKE ?
                ''', (f"{current_month}%",))

                for row in self.cursor.fetchall():
                    writer.writerow(row)

            messagebox.showinfo("Success", f"Monthly report generated: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")

    def export_lab_reports(self):
        try:
            filename = f"lab_reports_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Test ID", "Patient ID", "Test Type", "Order Date", "Status"])
                messagebox.showinfo("Success", f"Lab reports exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")

    def export_pharmacy_orders(self):
        try:
            filename = f"pharmacy_orders_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Order ID", "Patient ID", "Medicines", "Order Date", "Status"])
                messagebox.showinfo("Success", f"Pharmacy orders exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")

    def export_all_reports(self):
        """Export all reports"""
        try:
            reports = [
                self.generate_patient_report,
                self.generate_financial_report,
                self.generate_doctor_report,
                self.generate_ward_report,
                self.generate_monthly_report
            ]

            for report_func in reports:
                try:
                    report_func()
                except:
                    continue

            messagebox.showinfo("Success", "All reports have been generated!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export all reports: {str(e)}")

    def logout(self):
        """Logout and return to login"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            # Clear the current interface
            for widget in self.root.winfo_children():
                widget.destroy()

            # Recreate login page
            self.conn.close()
            LoginPage(self.root)

    def exit_system(self):
        """Exit the application"""
        if messagebox.askyesno("Exit", "Are you sure you want to exit the system?"):
            self.conn.close()
            self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    login_page = LoginPage(root)
    root.mainloop()