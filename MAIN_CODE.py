import mysql.connector
from tkinter import *
from tkinter import messagebox, ttk
import random
from PIL import Image, ImageTk
import requests
from io import BytesIO
from tkinter.font import Font

# Database Configuration
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="railway"
    )

# ==================== Payment Gateway ====================
def load_image_from_url(url, size=(50, 30)):
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()  # Raise HTTPError for bad responses (4xx or 5xx)
        img = Image.open(BytesIO(response.content))
        img = img.resize(size, Image.LANCZOS)
        return ImageTk.PhotoImage(img)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching image: {e}")
        img = Image.new('RGB', size, color='#e6f2ff')
        return ImageTk.PhotoImage(img)
    except Exception as e:
        print(f"Error processing image: {e}")
        img = Image.new('RGB', size, color='#e6f2ff')
        return ImageTk.PhotoImage(img)

def open_payment_window(booking_id, user_id, amount,pnr_number):
    payment_window = Toplevel()
    payment_window.title("Railway Reservation Payment")
    payment_window.geometry("700x650")
    payment_window.configure(bg="#f0f8ff")

    # Custom fonts
    title_font = Font(family="Helvetica", size=16, weight="bold")
    label_font = Font(family="Arial", size=12)
    button_font = Font(family="Arial", size=12, weight="bold")

    # Custom fonts
    title_font = Font(family="Helvetica", size=16, weight="bold")
    label_font = Font(family="Arial", size=12)
    button_font = Font(family="Arial", size=12, weight="bold")

    # Header
    Label(payment_window, text="Railway Reservation System", font=title_font,
          bg="#f0f8ff", fg="#0066cc").pack(pady=20)
    Label(payment_window, text="Secure Payment Gateway",
          font=("Arial", 14), bg="#f0f8ff", fg="#333").pack(pady=5)

    # Booking Summary Frame
    summary_frame = Frame(payment_window, bg="#e6f2ff", padx=15, pady=15, relief="groove", bd=2)
    summary_frame.pack(pady=10, padx=20, fill="x")

    Label(summary_frame, text="Booking Summary", font=("Arial", 12, "bold"),
          bg="#e6f2ff").pack(anchor="w", pady=5)

    # Payment Details Frame
    details_frame = Frame(payment_window, bg="#e6f2ff", padx=20, pady=20)
    details_frame.pack(pady=10, fill="x", padx=20)

    Label(details_frame, text="Booking ID:", font=label_font, bg="#e6f2ff").grid(row=0, column=0, sticky="w", pady=5)
    booking_id_entry = Entry(details_frame, font=label_font, width=30)
    booking_id_entry.insert(0, booking_id)
    booking_id_entry.config(state='readonly')
    booking_id_entry.grid(row=0, column=1, pady=5, padx=10)

    Label(details_frame, text="User ID:", font=label_font, bg="#e6f2ff").grid(row=1, column=0, sticky="w", pady=5)
    user_id_entry = Entry(details_frame, font=label_font, width=30)
    user_id_entry.insert(0, user_id)
    user_id_entry.config(state='readonly')
    user_id_entry.grid(row=1, column=1, pady=5, padx=10)

    Label(details_frame, text="Amount:", font=label_font, bg="#e6f2ff").grid(row=2, column=0, sticky="w", pady=5)
    amount_entry = Entry(details_frame, font=label_font, width=30)
    amount_entry.insert(0, f"₹{amount:.2f}")
    amount_entry.config(state='readonly')
    amount_entry.grid(row=2, column=1, pady=5, padx=10)

    # Payment Methods Frame
    methods_frame = Frame(payment_window, bg="#e6f2ff", padx=20, pady=20)
    methods_frame.pack(pady=10, fill="x", padx=20)

    Label(methods_frame, text="Select Payment Method:", font=label_font, bg="#e6f2ff").pack(anchor="w")

    payment_method_var = StringVar(value="UPI")

    payment_methods = [
        ("UPI", "UPI", "https://cdn.iconscout.com/icon/free/png-512/free-upi-logo-icon-download-in-svg-png-gif-file-formats--unified-payments-interface-payment-money-transfer-logos-icons-1747946.png"),
        ("Credit Card", "Credit Card", "https://cdn-icons-png.flaticon.com/512/6963/6963703.png"),
        ("Debit Card", "Debit Card", "https://cdn-icons-png.flaticon.com/512/196/196578.png"),
        ("Net Banking", "Net Banking", "https://cdn-icons-png.flaticon.com/512/3050/3050159.png")
    ]

    for text, method, logo_url in payment_methods:
        method_frame = Frame(methods_frame, bg="#e6f2ff")
        method_frame.pack(anchor="w", pady=8, fill="x")

        logo_img = load_image_from_url(logo_url)
        logo_label = Label(method_frame, image=logo_img, bg="#e6f2ff")
        logo_label.image = logo_img
        logo_label.pack(side="left", padx=8)

        Radiobutton(method_frame, text=text, variable=payment_method_var,
                    value=method, font=label_font, bg="#e6f2ff", selectcolor="#cce6ff",
                    padx=10).pack(side="left")

    def process_payment():
        payment_method = payment_method_var.get()
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()

                # Start transaction
                conn.start_transaction()
                try:
                    # Update payment table
                    payment_query = """
                        INSERT INTO payments (booking_id, user_id, amount, payment_method, payment_status,pnr_number)
                        VALUES (%s, %s, %s, %s, 'Success',%s)
                    """
                    cursor.execute(payment_query, (booking_id, user_id, amount, payment_method,pnr_number))

                    # Update booking status
                    update_booking_query = """
                        UPDATE bookings SET status = 'Confirmed' WHERE booking_id = %s
                    """
                    cursor.execute(update_booking_query, (booking_id,))

                     # Create ticket record
                    issue_date = travel_date_entry.get()  # Assuming the travel date is the issue date
                    create_ticket_query = """
                        INSERT INTO tickets (booking_id, pnr_number, user_id, issue_date)
                        VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(create_ticket_query, (booking_id, pnr_number, user_id, issue_date))

                    conn.commit()

                    messagebox.showinfo("Success", f"Payment of ₹{amount:.2f} successful via {payment_method}!")
                    conn.close()
                    payment_window.destroy()
                except mysql.connector.Error as err:
                    conn.rollback()
                    messagebox.showerror("Database Error", str(err))
                finally:
                    conn.close()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))

    # Payment Button
    pay_button = Button(payment_window, text="Make Payment", command=process_payment,
                       font=button_font, bg="#4CAF50", fg="white", padx=20, pady=10)
    pay_button.pack(pady=20)

    # Footer
    Label(payment_window, text="Your payment is secure and encrypted",
          font=("Arial", 10), bg="#f0f8ff", fg="#666").pack(side="bottom", pady=10)
    Label(payment_window, text="© 2025 Railway Reservation System",
          font=("Arial", 8), bg="#f0f8ff", fg="#666").pack(side="bottom", pady=5)

# ==================== Train Booking System ====================
def register_user():
    name = entry_name.get()
    email = entry_email.get()
    password = entry_password.get()
    phone = entry_phone.get()

    if not name or not email or not password or not phone:
        messagebox.showerror("Error", "All fields are required!")
        return

    try:
        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
            if cursor.fetchone():
                messagebox.showerror("Error", "Email already exists!")
                return

            cursor.execute("INSERT INTO users (name, email, password, phone, user_type) VALUES (%s, %s, %s, %s, 'passenger')",
                           (name, email, password, phone))
            conn.commit()
            messagebox.showinfo("Success", "Registration Successful!")
            conn.close()
            # After successful registration, go back to login window
            open_login_window()

    except mysql.connector.Error as err:
        messagebox.showerror("Error", f"Database error: {err}")

# Function to login
def login():
    email = email_entry.get()
    password = password_entry.get()

    conn = connect_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            messagebox.showinfo("Success", "Login Successful!")
            open_train_booking_interface(user[0])  # Pass user ID to booking interface
        else:
            messagebox.showerror("Error", "Invalid Credentials!")

def search_trains():
    source = source_entry.get()
    destination = destination_entry.get()
    travel_date = travel_date_entry.get()

    if not all([source, destination, travel_date]):
        messagebox.showwarning("Input Error", "Please fill all search fields")
        return

    try:
        conn = connect_db()
        if conn:
            cursor = conn.cursor()

            query = """
                SELECT t.train_no, t.train_name, s.travel_date, s.departure_time, s.arrival_time, t.available_seats, s.schedule_id
                FROM trains t
                JOIN schedules s ON t.train_no = s.train_no
                WHERE t.source=%s AND t.destination=%s AND s.travel_date=%s
            """
            cursor.execute(query, (source, destination, travel_date))
            trains = cursor.fetchall()

            for row in train_table.get_children():
                train_table.delete(row)
                #replace.int("main code for login @")
                

            if trains:
                for train in trains:
                    # Add alternating row colors
                    tag = 'evenrow' if len(train_table.get_children()) % 2 == 0 else 'oddrow'
                    train_table.insert("", "end", values=train, tags=(tag,))
            else:
                messagebox.showinfo("No Results", "No trains found for the given details.")

            conn.close()
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", str(err))

def book_ticket():
    global current_user_id
    user_id = current_user_id
    train_no = train_no_entry.get()
    schedule_id = schedule_id_entry.get()
    num_seats = num_seats_entry.get()
    seat_preference = seat_pref_var.get()

    if not all([user_id, train_no, schedule_id, num_seats]):
        messagebox.showwarning("Input Error", "Please fill all booking fields")
        return

    try:
        num_seats = int(num_seats)
        schedule_id = int(schedule_id)  # Convert schedule_id to integer
        if num_seats <= 0:
            messagebox.showwarning("Input Error", "Number of seats must be positive")
            return

        conn = connect_db()
        if conn:
            cursor = conn.cursor()

            # Start transaction
            conn.start_transaction()

            try:
                # 1. Check available seats and get train details
                cursor.execute("""
                    SELECT t.available_seats, t.train_name, t.source, t.destination,
                           s.departure_time, s.arrival_time, s.travel_date
                    FROM trains t
                    JOIN schedules s ON t.train_no = s.train_no
                    WHERE t.train_no=%s AND s.schedule_id=%s
                    FOR UPDATE
                """, (train_no, schedule_id))
                result = cursor.fetchone()

                if not result:
                    messagebox.showerror("Error", "Invalid train or schedule")
                    conn.rollback()
                    conn.close()
                    return

                available_seats = result[0]
                train_name = result[1]
                source = result[2]
                destination = result[3]
                departure_time = result[4]
                arrival_time = result[5]
                travel_date = result[6]

                if available_seats < num_seats:
                    messagebox.showerror("Error",
                        f"Not enough available seats. Only {available_seats} seat(s) left.")
                    conn.rollback()
                    conn.close()
                    return

                # 2. Calculate ticket price (example: ₹100 per seat)
                base_price = 100
                # Add premium for seat preference
                seat_premium = {
                    'LB': 50,  # Lower Berth
                    'UB': 30,  # Upper Berth
                    'MB': 20,  # Middle Berth
                    'SL': 40,  # Side Lower
                    'SU': 25   # Side Upper
                }.get(seat_preference, 0)

                ticket_price = num_seats * (base_price + seat_premium)

                # 3. Create booking record
                cursor.execute("""
                    INSERT INTO bookings
                    (user_id, train_no, schedule_id, num_seats, seat_preference, status, total_amount)
                    VALUES (%s, %s, %s, %s, %s, 'Pending Payment', %s)
                """, (user_id, train_no, schedule_id, num_seats, seat_preference, ticket_price))
                booking_id = cursor.lastrowid


                # 4. Update available seats
                cursor.execute("""
                    UPDATE trains
                    SET available_seats = available_seats - %s
                    WHERE train_no = %s
                """, (num_seats, train_no))

                # 5. Generate PNR number (example format: YYYYMMDD + booking_id)
                pnr_number = f"{travel_date.strftime('%Y%m%d')}{booking_id:06d}"
                cursor.execute("""
                    UPDATE bookings
                    SET pnr_number = %s
                    WHERE booking_id = %s
                """, (pnr_number, booking_id))

                # Commit transaction
                conn.commit()

                # 6. Show booking summary before payment
                booking_summary = f"""
                Booking Summary:
                ----------------------------
                PNR Number: {pnr_number}
                Train: {train_name} ({train_no})
                Route: {source} to {destination}
                Date: {travel_date}
                Departure: {departure_time}
                Arrival: {arrival_time}
                Seats: {num_seats} ({seat_preference})
                Total Amount: ₹{ticket_price:.2f}
                ----------------------------
                """
                messagebox.showinfo("Booking Created", booking_summary)

                # 7. Open payment window
                open_payment_window(booking_id, user_id, ticket_price,pnr_number)

                # 8. Refresh train list
                search_trains()

            except mysql.connector.Error as err:
                conn.rollback()
                messagebox.showerror("Database Error", str(err))

            finally:
                conn.close()

    except ValueError:
        messagebox.showerror("Input Error", "Number of seats must be a valid number")
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", str(err))

# ==================== GUI Setup ====================

# --- Main Window ---
root = Tk()
root.title("Railway Reservation System")
root.geometry("900x600")
root.configure(bg="#e0f2f1")  # Light Teal Background

# --- Fonts and Styles ---
title_font = ("Helvetica", 20, "bold")
label_font = ("Arial", 12)
entry_font = ("Verdana", 10)
button_font = ("Arial", 12, "bold")


# Add this at the beginning of your code (with other imports)
from tkinter import PhotoImage

# Add this function to load the header image
def load_header_image():
    try:
        # Using a generic train image URL
        response = requests.get("https://cbx-prod.b-cdn.net/COLOURBOX34251114.jpg?width=1200&height=1200&quality=70")
        img = Image.open(BytesIO(response.content))
        img = img.resize((1500, 200), Image.LANCZOS)  # Adjust size as needed
        return ImageTk.PhotoImage(img)
    except:
        # Fallback if image can't be loaded
        img = Image.new('RGB', (1000, 500), color='#e0f2f1')
        return ImageTk.PhotoImage(img)

# Then modify each window creation function to include the image:

# 1. Main Window (add this after root configuration)
header_img = load_header_image()
header_label = Label(root, image=header_img, bg="#e0f2f1")
header_label.image = header_img  # Keep a reference
header_label.pack(pady=10)



# --- Registration Window ---
def open_registration_window():
    registration_window = Toplevel(root)
    registration_window.title("User Registration")
    registration_window.geometry("400x400")
    registration_window.configure(bg="#f0f8ff")

    # --- Labels and Entry Fields ---
    Label(registration_window, text="User Registration", font=title_font, bg="#f0f8ff", fg="#2e86c1").pack(pady=20)

    frame = Frame(registration_window, bg="#f0f8ff")
    frame.pack(pady=10)

    Label(frame, text="Name:", font=label_font, bg="#f0f8ff").grid(row=0, column=0, padx=10, pady=5, sticky=W)
    global entry_name
    entry_name = Entry(frame, font=entry_font, width=30)
    entry_name.grid(row=0, column=1, padx=10, pady=5)

    Label(frame, text="Email:", font=label_font, bg="#f0f8ff").grid(row=1, column=0, padx=10, pady=5, sticky=W)
    global entry_email
    entry_email = Entry(frame, font=entry_font, width=30)
    entry_email.grid(row=1, column=1, padx=10, pady=5)

    Label(frame, text="Password:", font=label_font, bg="#f0f8ff").grid(row=2, column=0, padx=10, pady=5, sticky=W)
    global entry_password
    entry_password = Entry(frame, font=entry_font, width=30, show="*")
    entry_password.grid(row=2, column=1, padx=10, pady=5)

    Label(frame, text="Phone:", font=label_font, bg="#f0f8ff").grid(row=3, column=0, padx=10, pady=5, sticky=W)
    global entry_phone
    entry_phone = Entry(frame, font=entry_font, width=30)
    entry_phone.grid(row=3, column=1, padx=10, pady=5)

    # --- Register Button ---
    register_button = Button(registration_window, text="Register", command=register_user, font=button_font, bg="#4CAF50", fg="white", width=15)
    register_button.pack(pady=20)

# --- Login Window ---
def open_login_window():
    login_window = Toplevel(root)
    login_window.title("User Login")
    login_window.geometry("350x300")
    login_window.configure(bg="#f0f8ff")

    # --- Labels and Entry Fields ---
    Label(login_window, text="User Login", font=title_font, bg="#f0f8ff", fg="#2e86c1").pack(pady=20)

    frame = Frame(login_window, bg="#f0f8ff")
    frame.pack(pady=10)

    Label(frame, text="Email:", font=label_font, bg="#f0f8ff").grid(row=0, column=0, padx=10, pady=5, sticky=W)
    global email_entry
    email_entry = Entry(frame, font=entry_font, width=25)
    email_entry.grid(row=0, column=1, padx=10, pady=5)

    Label(frame, text="Password:", font=label_font, bg="#f0f8ff").grid(row=1, column=0, padx=10, pady=5, sticky=W)
    global password_entry
    password_entry = Entry(frame, font=entry_font, width=25, show="*")
    password_entry.grid(row=1, column=1, padx=10, pady=5)

    # --- Login Button ---
    login_button = Button(login_window, text="Login", command=login, font=button_font, bg="#4CAF50", fg="white", width=15)
    login_button.pack(pady=20)

# --- Initial Buttons on Main Window ---
register_btn = Button(root, text="Register", command=open_registration_window, font=button_font, bg="#2e86c1", fg="white", width=15)
register_btn.pack(pady=20)

login_btn = Button(root, text="Login", command=open_login_window, font=button_font, bg="#3498db", fg="white", width=15)
login_btn.pack(pady=10)

# --- Train Booking Interface ---
# 4. Booking Interface (modify open_train_booking_interface)
def open_train_booking_interface(user_id):
    global current_user_id
    current_user_id = user_id
    booking_interface = Toplevel(root)
    booking_interface.title("Train Booking")
    booking_interface.geometry("1100x750")  # Increased height for image
    booking_interface.configure(bg="#e0f2f1")

    # Add header image
    header_img = load_header_image()
    header_label = Label(booking_interface, image=header_img, bg="#e0f2f1")
    header_label.image = header_img
    header_label.pack(pady=10)

    # --- Search Section ---
    search_frame = Frame(booking_interface, bg="#cceeff", padx=20, pady=20)
    search_frame.pack(pady=10, fill=X)

    Label(search_frame, text="Source:", font=label_font, bg="#cceeff").grid(row=0, column=0, padx=5, pady=5, sticky=W)
    global source_entry
    source_entry = Entry(search_frame, font=entry_font, width=20)
    source_entry.grid(row=0, column=1, padx=5, pady=5)

    Label(search_frame, text="Destination:", font=label_font, bg="#cceeff").grid(row=0, column=2, padx=5, pady=5, sticky=W)
    global destination_entry
    destination_entry = Entry(search_frame, font=entry_font, width=20)
    destination_entry.grid(row=0, column=3, padx=5, pady=5)

    Label(search_frame, text="Travel Date (YYYY-MM-DD):", font=label_font, bg="#cceeff").grid(row=0, column=4, padx=5, pady=5, sticky=W)
    global travel_date_entry
    travel_date_entry = Entry(search_frame, font=entry_font, width=15)
    travel_date_entry.grid(row=0, column=5, padx=5, pady=5)

    search_button = Button(search_frame, text="Search Trains", command=search_trains, font=button_font, bg="#3498db", fg="white")
    search_button.grid(row=0, column=6, padx=10, pady=5)

    # --- Train Table Display ---
    table_frame = Frame(booking_interface, bg="#ffffff")
    table_frame.pack(pady=10, padx=20, fill=BOTH, expand=True)

    columns = ("Train No", "Train Name", "Travel Date", "Departure Time", "Arrival Time", "Available Seats","Schedule ID")
    global train_table
    train_table = ttk.Treeview(table_frame, columns=columns, show="headings")
    for col in columns:
        train_table.heading(col, text=col)
        train_table.column(col, width=120, anchor="center")  # Adjust column width

    # Alternating row colors
    train_table.tag_configure('oddrow', background="#f0f0f0")
    train_table.tag_configure('evenrow', background="#e0e0e0")

    train_table.pack(fill=BOTH, expand=True)

    # --- Booking Section ---
    booking_frame = Frame(booking_interface, bg="#cceeff", padx=20, pady=20)
    booking_frame.pack(pady=10, fill=X)

    Label(booking_frame, text="Train No:", font=label_font, bg="#cceeff").grid(row=0, column=0, padx=5, pady=5, sticky=W)
    global train_no_entry
    train_no_entry = Entry(booking_frame, font=entry_font, width=10)
    train_no_entry.grid(row=0, column=1, padx=5, pady=5)

    Label(booking_frame, text="Schedule ID:", font=label_font, bg="#cceeff").grid(row=0, column=2, padx=5, pady=5, sticky=W)
    global schedule_id_entry
    schedule_id_entry = Entry(booking_frame, font=entry_font, width=10)
    schedule_id_entry.grid(row=0, column=3, padx=5, pady=5)

    Label(booking_frame, text="Number of Seats:", font=label_font, bg="#cceeff").grid(row=0, column=4, padx=5, pady=5, sticky=W)
    global num_seats_entry
    num_seats_entry = Entry(booking_frame, font=entry_font, width=5)
    num_seats_entry.grid(row=0, column=5, padx=5, pady=5)

    Label(booking_frame, text="Seat Preference:", font=label_font, bg="#cceeff").grid(row=0, column=6, padx=5, pady=5, sticky=W)
    global seat_pref_var
    seat_pref_var = StringVar(value='SL')
    seat_pref_menu = OptionMenu(booking_frame, seat_pref_var, "SL", "LB", "UB", "MB", "SU")
    seat_pref_menu.grid(row=0, column=7, padx=5, pady=5)

    book_button = Button(booking_frame, text="Book Ticket", command=book_ticket, font=button_font, bg="#27ae60", fg="white")
    book_button.grid(row=0, column=8, padx=10, pady=5)

root.mainloop()
