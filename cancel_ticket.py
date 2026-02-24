import mysql.connector
from tkinter import messagebox, Tk, Label, Entry, Button, ttk

def fetch_bookings():
    """Fetch all booking records from the database and display them in the Treeview."""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="railway"
        )
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM bookings")
        rows = cursor.fetchall()
        conn.close()

        # Clear existing data in the Treeview
        for row in bookings_table.get_children():
            bookings_table.delete(row)

        # Insert new data into the Treeview
        for row in rows:
            bookings_table.insert("", "end", values=row)
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", str(err))

def cancel_ticket():
    """Cancel a ticket based on Booking ID and User ID."""
    booking_id = booking_id_entry.get()
    user_id = user_id_entry.get()

    if not booking_id or not user_id:
        messagebox.showwarning("Input Error", "Please fill both Booking ID and User ID.")
        return

    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="railway"
        )
        cursor = conn.cursor()

        # Check if the booking exists and belongs to the user
        check_query = """
            SELECT train_no, num_seats, status 
            FROM bookings 
            WHERE booking_id = %s AND user_id = %s
        """
        cursor.execute(check_query, (booking_id, user_id))
        booking_info = cursor.fetchone()

        if not booking_info:
            messagebox.showerror("Error", "No valid booking found for the given details.")
            conn.close()
            return

        train_no, num_seats, status = booking_info

        # Check if the ticket is already canceled or pending payment
        if status == "Cancelled":
            messagebox.showinfo("Info", "This ticket has already been canceled.")
            conn.close()
            return
        elif status == "Pending Payment":
            messagebox.showinfo("Info", "Cannot cancel tickets with pending payments.")
            conn.close()
            return

        # Cancel the booking
        cancel_query = "UPDATE bookings SET status = 'Cancelled' WHERE booking_id = %s"
        cursor.execute(cancel_query, (booking_id,))

        # Increase available seats in the trains table
        update_seat_query = """
            UPDATE trains 
            SET available_seats = available_seats + %s 
            WHERE train_no = %s
        """
        cursor.execute(update_seat_query, (num_seats, train_no))

        conn.commit()
        messagebox.showinfo("Success", "Ticket canceled successfully!")
        
        # Refresh the bookings table to reflect changes
        fetch_bookings()

        conn.close()
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", str(err))

# Tkinter GUI Setup
root = Tk()
root.title("Cancel Ticket")
root.geometry("800x500")

# Input Section
Label(root, text="Booking ID:").grid(row=0, column=0, padx=10, pady=10)
booking_id_entry = Entry(root)
booking_id_entry.grid(row=0, column=1, padx=10, pady=10)

Label(root, text="User ID:").grid(row=0, column=2, padx=10, pady=10)
user_id_entry = Entry(root)
user_id_entry.grid(row=0, column=3, padx=10, pady=10)

cancel_button = Button(root, text="Cancel Ticket", command=cancel_ticket)
cancel_button.grid(row=0, column=4, padx=10, pady=10)

# Bookings Table Section
columns = ("booking_id", "user_id", "train_no", "schedule_id", "num_seats", 
           "seat_preference", "status", "total_amount", "pnr_number", "created_at")
bookings_table = ttk.Treeview(root, columns=columns, show="headings")

# Define column headings
for col in columns:
    bookings_table.heading(col, text=col.replace("_", " ").title())
    bookings_table.column(col, width=100)

bookings_table.grid(row=1, column=0, columnspan=5, padx=10, pady=20)

# Add vertical scrollbar to the table
scrollbar = ttk.Scrollbar(root, orient="vertical", command=bookings_table.yview)
bookings_table.configure(yscrollcommand=scrollbar.set)
scrollbar.grid(row=1, column=5, sticky="ns")

# Fetch initial data for the table
fetch_bookings()

root.mainloop()
