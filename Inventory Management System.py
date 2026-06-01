import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from PIL import Image, ImageTk
import os

# DATABASE 
conn = sqlite3.connect("Inventory.db")
c = conn.cursor()

c.execute("""CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,quantity INTEGER,price REAL,total REAL)""")

conn.commit()

selected_id = None
last_deleted = None


#LOGIN SCREEN
def login_screen():

    login = tk.Tk()
    login.title("LOGIN")
    login.geometry("1000x600")
    login.config(bg="white")

    # LEFT SIDE
    left = tk.Frame(login, bg="#ffb6c1", width=500)
    left.pack(side="left", fill="both")

    tk.Label(left,text="FLOWER's\nINVENTORY\nSYSTEM",font=("Arial", 28, "bold"), bg="#ffb6c1").place(x=100, y=220)

    # RIGHT SIDE
    right = tk.Frame(login, bg="white", width=900)
    right.pack(side="right", fill="both", expand=True)

    tk.Label(right,text="LOGIN",font=("Arial", 35, "bold"),bg="white").place(x=180, y=120)

    tk.Label(right, text="Username", bg="white").place(x=120, y=220)
    username = tk.Entry(right, width=40)
    username.place(x=120, y=250)

    tk.Label(right, text="Password", bg="white").place(x=120, y=290)
    password = tk.Entry(right, show="*", width=40)
    password.place(x=120, y=320)

    # LOGIN FUNCTION
    def login_user():

        if username.get() == "flower_craft" and password.get() == "craft@26":
            login.destroy()
            dashboard_window()

        else:
            messagebox.showerror("ERROR", "Invalid Username or Password")

    tk.Button(right,text="LOGIN",bg="pink",fg="black",width=30,command=login_user).place(x=150, y=400)

    login.mainloop()


# DASHBOARD
def dashboard_window():

    global selected_id, last_deleted

    root = tk.Tk()
    root.title("FLOWER INVENTORY SYSTEM")
    root.geometry("1350x720")
    root.config(bg="white")

    # SIDEBAR 
    sidebar = tk.Frame(root, bg="#ff00d4", width=220)
    sidebar.pack(side="left", fill="y")

    container = tk.Frame(root, bg="white")
    container.pack(side="right", fill="both", expand=True)

    dashboard_page = tk.Frame(container, bg="white")
    products_page = tk.Frame(container, bg="white")
    categories_page = tk.Frame(container, bg="white")
    sales_page = tk.Frame(container, bg="white")

    for p in (dashboard_page, products_page, categories_page, sales_page):
        p.place(relwidth=1, relheight=1)

    def show(page):
        page.tkraise()

    tk.Label(sidebar,text="MENU",bg="#ff00d4",fg="white",font=("Arial", 20, "bold")).pack(pady=20)

    def menu(text, page):

        tk.Button(sidebar,text=text,width=20,bg="#ff69b4",fg="white",command=lambda: show(page)).pack(pady=5)

    menu("DASHBOARD", dashboard_page)
    menu("PRODUCTS", products_page)
    menu("CATEGORIES", categories_page)
    menu("SALES", sales_page)

    tk.Button(sidebar,text="LOG OUT",bg="red",fg="white",width=20,command=root.destroy).pack(pady=20)

    # DASHBOARD PAGE
    tk.Label(dashboard_page,text="DASHBOARD",font=("Arial", 22, "bold"),bg="white").pack(pady=10)

    main = tk.Frame(dashboard_page, bg="white")
    main.pack(fill="both", expand=True)

    left = tk.Frame(main, bg="white")
    left.pack(side="left", fill="both", expand=True)

    right = tk.Frame(main, bg="white", width=320)
    right.pack(side="right", fill="y")

    # GRAPH 
    sales = [10, 20, 15, 30, 25]
    days = ["MON", "TUE", "WED", "THU", "FRI"]

    fig = Figure(figsize=(6, 4))
    ax = fig.add_subplot(111)

    ax.plot(days, sales, marker="o")
    ax.set_title("SALES GRAPH")

    canvas = FigureCanvasTkAgg(fig, master=left)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    #  SEARCH 
    tk.Label(right,text="SEARCH PRODUCT",font=("Arial", 12, "bold"),bg="white").pack(pady=10)

    search_var = tk.StringVar()

    tk.Entry(right,textvariable=search_var,width=28).pack()

    search_list = tk.Listbox(right, width=30, height=6)
    search_list.pack(pady=10)

    def search(*args):

        search_list.delete(0, tk.END)

        c.execute("SELECT name FROM products")

        for row in c.fetchall():

            if search_var.get().lower() in row[0].lower():
                search_list.insert(tk.END, row[0])

    search_var.trace_add("write", search)

    #  INVENTORY 
    inventory_frame = tk.Frame(right, bg="white")
    inventory_frame.pack(pady=10)

    tk.Label(inventory_frame,text="INVENTORY",font=("Arial", 12, "bold"),bg="white").pack()

    inventory_tree = ttk.Treeview(inventory_frame,columns=("NAME", "STOCK"),show="headings",height=5)

    inventory_tree.heading("NAME", text="PRODUCT")
    inventory_tree.heading("STOCK", text="STOCK STATUS")
    inventory_tree.pack()

    def load_inventory():

        inventory_tree.delete(*inventory_tree.get_children())

        c.execute("SELECT name, quantity FROM products")

        for row in c.fetchall():

            name = row[0]
            qty = row[1]

            if qty <= 5:
                stock_status = f"{qty} - LOW STOCK"

            elif qty <= 15:
                stock_status = f"{qty} - MEDIUM STOCK"

            else:
                stock_status = f"{qty} - HIGH STOCK"

            inventory_tree.insert("", "end", values=(name, stock_status))

    # CATEGORIES PAGE
    tk.Label(categories_page,text="CATEGORIES",font=("Arial", 22, "bold"),bg="white").pack(pady=10)

    cat_frame = tk.Frame(categories_page, bg="white")
    cat_frame.pack()

    products_data = [
        ("Money Bouquet", "money bouquet.jpg", 400),
        ("Sunflower Bouquet", "sunflower.png", 350),
        ("Fuzzywire Bouquet", "fuzzywire_bouquet.png", 300),
    ]

    img_refs = []

    for name, img_file, price in products_data:

        box = tk.Frame(cat_frame,bg="#f2f2f2",bd=2,relief="groove")
        box.pack(side="left", padx=15, pady=15)

        path = os.path.join("images", img_file)

        try:

            img = Image.open(path)
            img = img.resize((220, 350))

            photo = ImageTk.PhotoImage(img)

            img_refs.append(photo)

            tk.Label(box,image=photo,bg="#f2f2f2").pack()

        except:

            tk.Label(box,text="No Image",bg="#f2f2f2",width=20,height=15).pack()

        tk.Label(box,text=name,font=("Arial", 15, "bold"),bg="#f2f2f2").pack()

        tk.Label(box,text=f"₱{price}",bg="#f2f2f2").pack()

    # SALES PAGE 
    tk.Label(sales_page,text="SALES REPORT",font=("Arial", 22, "bold"),bg="white").pack(pady=10)

    sales_tree = ttk.Treeview(sales_page,columns=("PRODUCT", "TOTAL SOLD", "REVENUE", "STATUS"),show="headings")
    sales_tree.pack(fill="both", expand=False)

    for col in ("PRODUCT", "TOTAL SOLD", "REVENUE", "STATUS"):
        sales_tree.heading(col, text=col)

    total_sales_label = tk.Label(sales_page,text="TOTAL SALES: ₱0",font=("Arial", 14, "bold"),bg="white")

    total_sales_label.pack(pady=5)

    top_sales_label = tk.Label(sales_page,text="TOP SALES:",font=("Arial", 14, "bold"),bg="white")
    top_sales_label.pack(pady=5)

    def load_sales():

        sales_tree.delete(*sales_tree.get_children())

        c.execute("""SELECT name, quantity, total FROM products""")

        rows = c.fetchall()

        total_all_sales = 0
        top_product = ""
        top_qty = 0

        for row in rows:

            name = row[0]
            qty = row[1]
            revenue = row[2]

            total_all_sales += revenue

            if qty <= 5:
                status = "LOW STOCK"

            elif qty <= 15:
                status = "MEDIUM STOCK"

            else:
                status = "HIGH STOCK"

            if qty > top_qty:
                top_qty = qty
                top_product = name

            sales_tree.insert("","end",values=(name, qty, revenue, status))

        total_sales_label.config(text=f"TOTAL SALES: ₱{total_all_sales}")

        top_sales_label.config(text=f"TOP SALES: {top_product} ({top_qty})")

    # PRODUCTS PAGE 
    tk.Label(products_page,text="PRODUCTS",font=("Arial", 22, "bold"),bg="white").pack(pady=10)

    form = tk.Frame(products_page, bg="white")
    form.pack(pady=10)

    # NAME
    tk.Label(form, text="PRODUCT NAME").grid(row=0, column=0, padx=5, pady=5)

    name_entry = tk.Entry(form)
    name_entry.grid(row=0, column=1)

    # QUANTITY
    tk.Label(form, text="QUANTITY").grid(row=1, column=0, padx=5, pady=5)

    qty_entry = tk.Entry(form)
    qty_entry.grid(row=1, column=1)

    # PRICE
    tk.Label(form, text="PRICE").grid(row=2, column=0, padx=5, pady=5)

    price_entry = tk.Entry(form)
    price_entry.grid(row=2, column=1)

    #  BUTTONS 
    btn_frame = tk.Frame(products_page, bg="white")
    btn_frame.pack(pady=10)

    #  PRODUCT TABLE
    tree = ttk.Treeview(products_page,columns=("ID", "NAME", "QTY", "PRICE", "TOTAL"),show="headings")
    tree.pack(fill="both", expand=False)

    for col in ("ID", "NAME", "QTY", "PRICE", "TOTAL"):
        tree.heading(col, text=col)

    # FUNCTIONS 
    def clear():

        name_entry.delete(0, tk.END)
        qty_entry.delete(0, tk.END)
        price_entry.delete(0, tk.END)

    def load():

        tree.delete(*tree.get_children())

        c.execute("SELECT * FROM products")

        for row in c.fetchall():
            tree.insert("", "end", values=row)

        load_inventory()
        load_sales()

    # ADD PRODUCT
    def add():

        try:

            name = name_entry.get()
            qty = int(qty_entry.get())
            price = float(price_entry.get())

            total = qty * price

            c.execute("""INSERT INTO products(name, quantity, price, total) VALUES(?,?,?,?)""", (name, qty, price, total))
            conn.commit()

            load()
            clear()

            messagebox.showinfo("SUCCESS", "Product Added")

        except:
            messagebox.showerror("ERROR", "Invalid Input")

    #UPDATE PRODUCT (NAME, PRICE, & QUANTITY )
    def update():

        global selected_id

        if selected_id is None:
            messagebox.showwarning("WARNING", "Select Product First")
            return

        try:

            name = name_entry.get()
            qty = int(qty_entry.get())
            price = float(price_entry.get())

            total = qty * price

            c.execute("""UPDATE products SET name=?, quantity=?, price=?, total=? WHERE id=?""", (name, qty, price, total, selected_id))
            conn.commit()

            load()
            clear()

            messagebox.showinfo("SUCCESS", "Product Updated")

        except:
            pass

    # DELETE 
    def delete():

        global last_deleted

        selected = tree.focus()

        if not selected:
            messagebox.showwarning("WARNING", "Select Product")
            return

        values = tree.item(selected, "values")

        last_deleted = values

        c.execute("DELETE FROM products WHERE id=?", (values[0],))

        conn.commit()

        load()

        messagebox.showinfo("SUCCESS", "Product Deleted")

    #  UNDO 
    def undo():

        global last_deleted

        if last_deleted:

            c.execute(""" INSERT INTO products(id, name, quantity, price, total) VALUES(?,?,?,?,?) """, last_deleted)
            conn.commit()

            load()

            messagebox.showinfo("SUCCESS", "Undo Success")

    #BUTTONS 
    tk.Button(btn_frame,text="ADD",bg="green",fg="white",width=12,command=add).pack(side="left", padx=5)

    tk.Button(btn_frame,text="UPDATE",bg="blue",fg="white",width=12,command=update).pack(side="left", padx=5)

    tk.Button(btn_frame,text="DELETE",bg="red",fg="white",width=12,command=delete).pack(side="left", padx=5)

    tk.Button(btn_frame,text="UNDO",bg="purple",fg="white",width=12,command=undo).pack(side="left", padx=5)

    #SELECT PRODUCT 
    def select(event):

        global selected_id

        selected = tree.focus()

        values = tree.item(selected, "values")

        if values:

            selected_id = values[0]

            clear()

            name_entry.insert(0, values[1])
            qty_entry.insert(0, values[2])
            price_entry.insert(0, values[3])

    tree.bind("<ButtonRelease-1>", select)

    load()
    show(dashboard_page)

    root.mainloop()

login_screen()