import tkinter as tk
from tkinter import ttk, messagebox
import requests
import threading

EXCHANGE_RATE_IDR_PER_SGD = 13500.0

def fetch_exchange_rate() -> None:
    global EXCHANGE_RATE_IDR_PER_SGD
    try:
        response = requests.get("https://api.exchangerate-api.com/v4/latest/SGD", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if "rates" in data and "IDR" in data["rates"]:
                EXCHANGE_RATE_IDR_PER_SGD = data["rates"]["IDR"]
                rate_label.config(text=f"1 SGD = {format_number(EXCHANGE_RATE_IDR_PER_SGD, 'IDR')} (Live)")
            else:
                rate_label.config(text="Currency unsupported")
        else:
            rate_label.config(text="Currency unsupported")
    except Exception as e:
        rate_label.config(text="Error: not connected to internet")
        print(f"Error fetching exchange rate: {e}")

def fetch_rate_async() -> None:
    rate_label.config(text="Fetching currency...")
    thread = threading.Thread(target=fetch_exchange_rate, daemon=True)
    thread.start()

def schedule_periodic_update() -> None:
    fetch_rate_async()
    root.after(5000, schedule_periodic_update)

def format_number(value: float, currency: str) -> str:
    if currency == "IDR":
        return f"Rp {value:,.0f}".replace(",", ".")
    return f"SGD {value:,.2f}".replace(",", ".")

def convert_currency() -> None:
    try:
        amount = float(amount_var.get().replace(",", "."))
    except ValueError:
        messagebox.showerror("input not valid", "Enter a correct number.")
        return
    
    from_currency = from_currency_var.get()
    to_currency = to_currency_var.get()

    if from_currency == to_currency:
        result = amount
    elif from_currency == "IDR" and to_currency == "SGD":
        result = amount / EXCHANGE_RATE_IDR_PER_SGD
    elif from_currency == "SGD" and to_currency == "IDR":
        result = amount * EXCHANGE_RATE_IDR_PER_SGD
    else:
        messagebox.showerror("Exchange rate not supported", "Enter a supported exchange rate.")
        return
    
    result_label.config(text=format_number(result, to_currency))


root = tk.Tk()
root.title("Converter IDR <—> SGD")
root.resizable(False, False)
root.geometry("360x220")

main_frame = ttk.Frame(root, padding=16)
main_frame.grid(row=0, column=0, sticky="NSEW")
amount_var = tk.StringVar(value="10000")
from_currency_var = tk.StringVar(value="IDR")
to_currency_var = tk.StringVar(value="SGD")
tk.Label(main_frame, text="Total:").grid(row=0, column=0, sticky="W", pady=(0, 8))

amount_entry = ttk.Entry(main_frame, textvariable=amount_var, width=24)
amount_entry.grid(row=0, column=1, columnspan=2, pady=(0, 8), sticky="EW")

ttk.Label(main_frame, text="From:").grid(row=1, column=0, sticky="W", pady=(0, 8))

from_combo = ttk.Combobox(main_frame, textvariable=from_currency_var, values=["IDR", "SGD"], state="readonly", width=10)
from_combo.grid(row=1, column=1, pady=(0, 8), sticky="W")

ttk.Label(main_frame, text="To:").grid(row=2, column=0, sticky="W", pady=(0, 8))

to_combo = ttk.Combobox(main_frame, textvariable=to_currency_var, values=["IDR", "SGD"], state="readonly", width=10)
to_combo.grid(row=2, column=1, pady=(0, 8), sticky="W")

convert_button = ttk.Button(main_frame, text="Convert", command=convert_currency)
convert_button.grid(row=3, column=0, columnspan=3, pady=(8, 12), sticky="EW")

result_label = ttk.Label(main_frame, text="", font=("Arial", 14, "bold"))
result_label.grid(row=4, column=0, columnspan=3, pady=(8, 0))

rate_label = ttk.Label(main_frame, text=f"1 SGD = {format_number(EXCHANGE_RATE_IDR_PER_SGD, 'IDR')}")
rate_label.grid(row=5, column=0, columnspan=3, pady=(8, 0))

schedule_periodic_update()

root.mainloop()