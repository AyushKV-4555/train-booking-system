import mysql.connector
from tkinter import messagebox, Tk, Label, Button, Listbox, Entry, Frame, Scrollbar, ttk

# Database connection function
def fetch_data(query, params=None):
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="rail_reservation"
        )
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        data = cursor.fetchall()
        conn.close()
        return data
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", str(err))
        return []

# Fetch and display train details (now using train_no instead of train_id)
def show_trains():
    train_list.delete(0, "end")
    trains = fetch_data("SELECT train_no, train_name, source, destination, total_seats, available_seats FROM trains")
    for train in trains:
        train_list.insert("end", f"Train No: {train[0]} | Name: {train[1]} | From: {train[2]} | To: {train[3]} | Seats: {train[5]}/{train[4]}")

# Fetch and display schedule details
def show_schedules():
    schedule_list.delete(0, "end")
    schedules = fetch_data("""
        SELECT s.schedule_id, t.train_no, t.train_name, s.travel_date, s.departure_time, s.arrival_time, s.status 
        FROM schedules s
        JOIN trains t ON s.train_no = t.train_no
    """)
    for schedule in schedules:
        schedule_list.insert("end", 
            f"Schedule ID: {schedule[0]} | Train No: {schedule[1]} ({schedule[2]}) | "
            f"Date: {schedule[3]} | Dep: {schedule[4]} | Arr: {schedule[5]} | Status: {schedule[6]}"
        )

# Fetch and display booking details with joined data
def show_bookings():
    booking_list.delete(0, "end")
    bookings = fetch_data("""
        SELECT b.booking_id, u.name, t.train_no, t.train_name, s.schedule_id, b.seat_number, b.status, p.payment_status
        FROM bookings b
        JOIN users u ON b.user_id = u.user_id
        JOIN trains t ON b.train_no = t.train_no
        JOIN schedules s ON b.schedule_id = s.schedule_id
        LEFT JOIN payments p ON b.booking_id = p.booking_id
    """)
    for booking in bookings:
        booking_list.insert("end", 
            f"Booking ID: {booking[0]} | User: {booking[1]} | "
            f"Train: {booking[2]} ({booking[3]}) | Schedule: {booking[4]} | "
            f"Seat: {booking[5]} | Status: {booking[6]} | Payment: {booking[7]}"
        )

# Fetch and display user details
def show_users():
    user_list.delete(0, "end")
    users = fetch_data("SELECT user_id, name, email, phone, user_type FROM users")
    for user in users:
        user_list.insert("end", 
            f"ID: {user[0]} | Name: {user[1]} | Email: {user[2]} | "
            f"Phone: {user[3]} | Type: {user[4]}"
        )

# Fetch and display route details
def show_routes():
    route_list.delete(0, "end")
    routes = fetch_data("""
        SELECT r.route_id, t.train_no, t.train_name, r.station_name, 
               r.arrival_time, r.departure_time, r.stop_number
        FROM routes r
        JOIN trains t ON r.train_no = t.train_no
    """)
    for route in routes:
        route_list.insert("end", 
            f"Route ID: {route[0]} | Train: {route[1]} ({route[2]}) | "
            f"Station: {route[3]} | Arr: {route[4]} | Dep: {route[5]} | Stop#: {route[6]}"
        )

# Delete a train from the database
def delete_train():
    selected = train_list.curselection()
    if not selected:
        messagebox.showerror("Error", "Select a train to delete")
        return

    train_no = train_list.get(selected[0]).split("|")[0].split(":")[1].strip()

    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="rail_reservation"
        )
        cursor = conn.cursor()
        cursor.execute("DELETE FROM trains WHERE train_no = %s", (train_no,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Train deleted successfully!")
        show_trains()
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", str(err))

# Delete a booking
def delete_booking():
    selected = booking_list.curselection()
    if not selected:
        messagebox.showerror("Error", "Select a booking to delete")
        return

    booking_id = booking_list.get(selected[0]).split("|")[0].split(":")[1].strip()

    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="rail_reservation"
        )
        cursor = conn.cursor()
        cursor.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Booking deleted successfully!")
        show_bookings()
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", str(err))

# Update train details (available seats)
def update_train():
    selected = train_list.curselection()
    if not selected:
        messagebox.showerror("Error", "Select a train to update")
        return

    train_no = train_list.get(selected[0]).split("|")[0].split(":")[1].strip()
    new_seats = seats_entry.get()

    if not new_seats.isdigit():
        messagebox.showerror("Error", "Enter a valid number of seats")
        return

    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="rail_reservation"
        )
        cursor = conn.cursor()
        cursor.execute("UPDATE trains SET available_seats = %s WHERE train_no = %s", (new_seats, train_no))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Train updated successfully!")
        show_trains()
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", str(err))

# Tkinter GUI Setup
root = Tk()
root.title("Admin Dashboard - Rail Reservation System")
root.geometry("1200x800")
root.configure(bg="#f2f2f2")

# Create Notebook for tabs
notebook = ttk.Notebook(root)
notebook.pack(pady=10, padx=10, fill="both", expand=True)

# Tab 1: Trains
train_tab = Frame(notebook, bg="white")
notebook.add(train_tab, text="Trains")

Label(train_tab, text="Trains Management", font=("Arial", 14, "bold"), bg="white").pack(pady=10)
train_list = Listbox(train_tab, width=150, height=10)
train_list.pack(pady=5, padx=10)

Button(train_tab, text="Show Trains", command=show_trains, bg="lightblue").pack(pady=5)
Button(train_tab, text="Delete Train", command=delete_train, bg="red").pack(pady=5)

Label(train_tab, text="Update Available Seats:", bg="white").pack()
seats_entry = Entry(train_tab)
seats_entry.pack()

Button(train_tab, text="Update Train", command=update_train, bg="lightgreen").pack(pady=5)

# Tab 2: Schedules
schedule_tab = Frame(notebook, bg="white")
notebook.add(schedule_tab, text="Schedules")

Label(schedule_tab, text="Train Schedules", font=("Arial", 14, "bold"), bg="white").pack(pady=10)
schedule_list = Listbox(schedule_tab, width=150, height=10)
schedule_list.pack(pady=5, padx=10)

Button(schedule_tab, text="Show Schedules", command=show_schedules, bg="lightblue").pack(pady=5)

# Tab 3: Bookings
booking_tab = Frame(notebook, bg="white")
notebook.add(booking_tab, text="Bookings")

Label(booking_tab, text="Bookings Management", font=("Arial", 14, "bold"), bg="white").pack(pady=10)
booking_list = Listbox(booking_tab, width=150, height=10)
booking_list.pack(pady=5, padx=10)

Button(booking_tab, text="Show Bookings", command=show_bookings, bg="lightblue").pack(pady=5)
Button(booking_tab, text="Delete Booking", command=delete_booking, bg="red").pack(pady=5)

# Tab 4: Users
user_tab = Frame(notebook, bg="white")
notebook.add(user_tab, text="Users")

Label(user_tab, text="User Management", font=("Arial", 14, "bold"), bg="white").pack(pady=10)
user_list = Listbox(user_tab, width=150, height=10)
user_list.pack(pady=5, padx=10)

Button(user_tab, text="Show Users", command=show_users, bg="lightblue").pack(pady=5)

# Tab 5: Routes
route_tab = Frame(notebook, bg="white")
notebook.add(route_tab, text="Routes")

Label(route_tab, text="Train Routes", font=("Arial", 14, "bold"), bg="white").pack(pady=10)
route_list = Listbox(route_tab, width=150, height=10)
route_list.pack(pady=5, padx=10)

Button(route_tab, text="Show Routes", command=show_routes, bg="lightblue").pack(pady=5)

root.mainloop()