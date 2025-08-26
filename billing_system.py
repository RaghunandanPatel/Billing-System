import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import showinfo
import datetime
import sqlite3

# Database setup
conn = sqlite3.connect("sales_data.db")
cursor = conn.cursor()

# Create a table for sales data if it doesn't already exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT,
    item_price INTEGER,
    total_bill INTEGER,
    payment_method TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()

# Global variables
bill_total = 0
sales_data_weekly = {day: 0 for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}

# Sample Menu
veg_menu = [
    {"name": "Paneer Butter Masala", "price": 300},
    {"name": "Rajma Chawal", "price": 350},
    {"name": "Chole Bhature", "price": 300},
    {"name": "Veg Biryani", "price": 450},
    {"name": "Aloo Paratha", "price": 150},
]


# Function to add items
def add_to_bill(item_name, item_price):
    global bill_total
    bill_total += item_price
    bill_text.insert(tk.END, f"{item_name} - ₹{item_price}\n")
    total_label.config(text=f"Total: ₹{bill_total}")


# Function for payment
def pay_bill(payment_method):
    global bill_total
    if bill_total == 0:
        showinfo("Error", "No items in the bill")
        return

    # Store weekly sales data
    current_day = datetime.datetime.now().strftime('%A')
    sales_data_weekly[current_day] += bill_total

    # Insert sales data into the database
    for line in bill_text.get("1.0", tk.END).splitlines():
        if " - ₹" in line:
            item_name, item_price = line.split(" - ₹")
            cursor.execute("""
            INSERT INTO sales (item_name, item_price, total_bill, payment_method)
            VALUES (?, ?, ?, ?)
            """, (item_name, int(item_price), bill_total, payment_method))

    conn.commit()

    # Reset the bill
    showinfo("Payment Successful", f"Payment of ₹{bill_total} made via {payment_method}")
    bill_total = 0
    bill_text.delete(1.0, tk.END)
    total_label.config(text="Total: ₹0")


# Function to update date and time
def update_datetime():
    now = datetime.datetime.now()
    current_time = now.strftime("%d-%m-%Y %H:%M:%S")
    datetime_label.config(text=current_time)
    root.after(1000, update_datetime)  # Schedule the function to run every 1 second


# Function to show weekly sales report (no matplotlib)
def show_weekly_sales_report():
    report_window = tk.Toplevel(root)
    report_window.title("Weekly Sales Report")
    report_window.geometry("300x300")

    tk.Label(report_window, text="Weekly Sales (₹)", font=("Courier New", 14, "bold")).pack(pady=10)

    for day, sales in sales_data_weekly.items():
        tk.Label(report_window, text=f"{day}: ₹{sales}", font=("Courier New", 12)).pack(anchor="w", padx=20)


# Main window
root = tk.Tk()
root.title("Food Menu")
root.geometry("400x500")

# Date and time label
datetime_label = tk.Label(root, font=("Courier New", 12, "bold"), anchor="e")
datetime_label.pack(fill=tk.X, pady=5)
update_datetime()  # Start the dynamic update

# Menu section
menu_label = tk.Label(root, text="Menu", font=("Courier New", 16, "bold"))
menu_label.pack(pady=10)

menu_frame = tk.Frame(root)
menu_frame.pack(pady=5)

for item in veg_menu:
    ttk.Button(
        menu_frame,
        text=f"{item['name']} - ₹{item['price']}",
        command=lambda i=item: add_to_bill(i["name"], i["price"])
    ).pack(side=tk.LEFT, padx=5)

# Bill section
tk.Label(root, text="Bill", font=("Courier New", 14, "bold")).pack(pady=5)
bill_text = tk.Text(root, height=10, width=40, font=("Courier New", 12))
bill_text.pack()

# Total and Payment Section
bottom_frame = tk.Frame(root)
bottom_frame.pack(pady=10)

total_label = tk.Label(bottom_frame, text="Total: ₹0", font=("Courier New", 12, "bold"))
total_label.pack(side=tk.LEFT, padx=10)

payment_methods_label = tk.Label(bottom_frame, text="Payment:", font=("Courier New", 12))
payment_methods_label.pack(side=tk.LEFT, padx=5)

for method in ["Cash", "UPI"]:
    ttk.Button(
        bottom_frame,
        text=method,
        command=lambda m=method: pay_bill(m)
    ).pack(side=tk.LEFT, padx=5)

# Button to show sales report
ttk.Button(root, text="Weekly Sales Report", command=show_weekly_sales_report).pack(pady=5)

# Run the application
root.mainloop()

# Close database connection on exit
conn.close()
