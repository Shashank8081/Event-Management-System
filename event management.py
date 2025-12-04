# Full Professional Event Management System with Attendees, Budget, Marketing modules
# "Classic 3D" look simulated using reliefs, borders, and shadow-like frames

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from tkcalendar import DateEntry
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import csv
import random
import os

# --------------------- Database Setup ---------------------
DB_FILE = "event_full_system.db"
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# NOTE: If you previously ran the code without the 'name TEXT' column in campaigns, 
# you MUST delete the old 'event_full_system.db' file before running this corrected code 
# to create the tables with the proper structure.

cursor.execute("""CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    date TEXT,
    location TEXT,
    budget REAL DEFAULT 0,
    is_virtual INTEGER DEFAULT 0,
    link TEXT,
    host TEXT,
    speaker TEXT
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS attendees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER,
    name TEXT,
    email TEXT,
    ticket_type TEXT,
    check_in_status INTEGER DEFAULT 0,
    points INTEGER DEFAULT 0,
    FOREIGN KEY(event_id) REFERENCES events(id)
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER,
    ticket_type TEXT,
    price REAL,
    sold INTEGER DEFAULT 0,
    FOREIGN KEY(event_id) REFERENCES events(id)
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS budget (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER,
    category TEXT,
    amount REAL,
    spent REAL DEFAULT 0,
    FOREIGN KEY(event_id) REFERENCES events(id)
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS campaigns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER,
    type TEXT,
    sent_to INTEGER DEFAULT 0,
    clicks INTEGER DEFAULT 0,
    opens INTEGER DEFAULT 0,
    name TEXT, 
    FOREIGN KEY(event_id) REFERENCES events(id)
)""")
conn.commit()

# --------------------- Utilities ---------------------

def execute(query, params=()):
    cursor.execute(query, params)
    conn.commit()

def fetch(query, params=()):
    cursor.execute(query, params)
    return cursor.fetchall()


def days_left(date_str):
    try:
        return (datetime.strptime(date_str, "%Y-%m-%d") - datetime.now()).days
    except Exception:
        return "-"

# --------------------- App Styling (Classic 3D) ---------------------

def make_3d(frame):
    # Apply a faux 3D border by stacking frames
    outer = tk.Frame(frame, bg="#bfbfbf", bd=2, relief="raised")
    inner = tk.Frame(outer, bg=frame.cget('bg'))
    inner.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
    return outer, inner

BUTTON_STYLE = {
    'bg': '#d9d9d9',
    'relief': 'raised',
    'bd': 3,
    'activebackground': '#cfcfcf'
}

# --------------------- GUI Setup ---------------------
root = tk.Tk()
root.title("🌟 Professional Event Management System")
root.geometry("1400x800")
root.configure(bg="#e6e6e6")

sidebar = tk.Frame(root, width=260, bg="#2f3b45")
sidebar.pack(side=tk.LEFT, fill=tk.Y)

main_frame = tk.Frame(root, bg="#f2f2f2")
main_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

header = tk.Frame(main_frame, bg="#f2f2f2")
header.pack(fill=tk.X)

logo_outer, logo_inner = make_3d(header)
logo_outer.pack(side=tk.LEFT, padx=12, pady=12)
logo_label = tk.Label(logo_inner, text="EventPro 3D", font=("Helvetica", 16, "bold"), bg=logo_inner.cget('bg'))
logo_label.pack(padx=12, pady=8)

# --------------------- Dashboard ---------------------

def show_dashboard():
    for w in main_frame.winfo_children():
        if w is not header:
            w.destroy()
    body = tk.Frame(main_frame, bg="#f2f2f2")
    body.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

    title_outer, title_inner = make_3d(body)
    title_outer.pack(fill=tk.X, pady=8)
    tk.Label(title_inner, text="📊 Dashboard", font=("Helvetica", 22, "bold"), bg=title_inner.cget('bg')).pack(pady=8)

    events = fetch("SELECT * FROM events")
    attendees = fetch("SELECT * FROM attendees")

    total_events = len(events)
    total_attendees = len(attendees)
    total_virtual = len([e for e in events if e[5]==1])

    stats_frame = tk.Frame(body, bg=body.cget('bg'))
    stats_frame.pack(fill=tk.X, pady=6)

    def stat_card(parent, text, value):
        o, i = make_3d(parent)
        o.pack(side=tk.LEFT, padx=8, pady=6, expand=True, fill=tk.BOTH)
        tk.Label(i, text=text, font=("Helvetica", 12), bg=i.cget('bg')).pack()
        tk.Label(i, text=str(value), font=("Helvetica", 18, "bold"), bg=i.cget('bg')).pack(pady=6)

    stat_card(stats_frame, "Total Events", total_events)
    stat_card(stats_frame, "Total Attendees", total_attendees)
    stat_card(stats_frame, "Virtual Events", total_virtual)

    # Ticket sales chart
    if events:
        chart_outer, chart_inner = make_3d(body)
        chart_outer.pack(fill=tk.BOTH, expand=True, pady=10)
        fig, ax = plt.subplots(figsize=(8,3))
        event_names = [e[1] for e in events]
        ticket_counts = []
        for e in events:
            tickets = fetch("SELECT * FROM tickets WHERE event_id=?", (e[0],))
            sold_sum = sum([t[4] for t in tickets]) if tickets else 0
            ticket_counts.append(sold_sum)
        ax.bar(event_names, ticket_counts)
        ax.set_title("Tickets Sold per Event")
        ax.set_ylabel("Tickets Sold")
        
        # FIX: Explicitly set ticks to prevent UserWarning
        ax.set_xticks(range(len(event_names)))
        
        ax.set_xticklabels(event_names, rotation=30, ha='right')
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=chart_inner)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# --------------------- Events Module (slightly updated) ---------------------

def show_events():
    for w in main_frame.winfo_children():
        if w is not header:
            w.destroy()
    body = tk.Frame(main_frame, bg="#f2f2f2")
    body.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

    title_outer, title_inner = make_3d(body)
    title_outer.pack(fill=tk.X, pady=6)
    tk.Label(title_inner, text="📅 Events Management", font=("Helvetica", 20, "bold"), bg=title_inner.cget('bg')).pack(pady=8)

    columns = ("ID","Name","Date","Location","Budget","Virtual","Host","Speaker","Days Left")
    tree = ttk.Treeview(body, columns=columns, show='headings', selectmode="extended")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120 if col not in ["Location","Host","Speaker"] else 180)
    tree.pack(fill=tk.BOTH, expand=True, pady=10, padx=6)

    events = fetch("SELECT * FROM events ORDER BY date ASC")
    for e in events:
        tree.insert("", "end", values=(e[0], e[1], e[2], e[3], e[4], "Yes" if e[5] else "No", e[7], e[8], days_left(e[2])))

    btn_frame = tk.Frame(body, bg=body.cget('bg'))
    btn_frame.pack(pady=8)
    add_btn = tk.Button(btn_frame, text="Add Event", command=lambda:add_event_popup(tree), **BUTTON_STYLE)
    add_btn.grid(row=0,column=0,padx=6)
    upd_btn = tk.Button(btn_frame, text="Update Event", command=lambda:update_event_popup(tree), **BUTTON_STYLE)
    upd_btn.grid(row=0,column=1,padx=6)
    del_btn = tk.Button(btn_frame, text="Delete Event(s)", command=lambda:delete_event(tree), **BUTTON_STYLE)
    del_btn.grid(row=0,column=2,padx=6)
    exp_btn = tk.Button(btn_frame, text="Export CSV", command=lambda:export_csv(tree, 'events_export.csv'), **BUTTON_STYLE)
    exp_btn.grid(row=0,column=3,padx=6)

# --------------------- Event Popups ---------------------

def add_event_popup(tree):
    top = tk.Toplevel(root)
    top.title("Add Event")
    top.geometry("460x560")
    top.configure(bg="#f2f2f2")

    tk.Label(top,text="Event Name:", bg=top.cget('bg')).pack(pady=6)
    name=tk.Entry(top,width=45); name.pack(pady=4)
    tk.Label(top,text="Date:", bg=top.cget('bg')).pack(pady=6)
    date=DateEntry(top,date_pattern='yyyy-mm-dd'); date.pack(pady=4)
    tk.Label(top,text="Location:", bg=top.cget('bg')).pack(pady=6)
    location=tk.Entry(top,width=45); location.pack(pady=4)
    tk.Label(top,text="Budget:", bg=top.cget('bg')).pack(pady=6)
    budget=tk.Entry(top,width=45); budget.pack(pady=4)
    tk.Label(top,text="Virtual (1=Yes/0=No):", bg=top.cget('bg')).pack(pady=6)
    is_virtual=tk.Entry(top,width=45); is_virtual.insert(0,"0"); is_virtual.pack(pady=4)
    tk.Label(top,text="Link:", bg=top.cget('bg')).pack(pady=6)
    link=tk.Entry(top,width=45); link.pack(pady=4)
    tk.Label(top,text="Host:", bg=top.cget('bg')).pack(pady=6)
    host=tk.Entry(top,width=45); host.pack(pady=4)
    tk.Label(top,text="Speaker:", bg=top.cget('bg')).pack(pady=6)
    speaker=tk.Entry(top,width=45); speaker.pack(pady=4)

    def save():
        try:
            b = float(budget.get()) if budget.get().strip() else 0.0
        except:
            b = 0.0
        try:
            v = int(is_virtual.get()) if is_virtual.get().strip() else 0
        except:
            v = 0
        execute(
            "INSERT INTO events (name,date,location,budget,is_virtual,link,host,speaker) VALUES (?,?,?,?,?,?,?,?)",
            (name.get().strip(), date.get_date().strftime("%Y-%m-%d"), location.get().strip(), b, v, link.get().strip(), host.get().strip(), speaker.get().strip())
        )
        messagebox.showinfo("Success","Event Added")
        top.destroy()
        show_events()
    tk.Button(top,text="Save",command=save, **BUTTON_STYLE).pack(pady=12)


def update_event_popup(tree):
    sel = tree.selection()
    if not sel:
        messagebox.showwarning("Warning","Select event")
        return
    eid = tree.item(sel[0])['values'][0]
    e = fetch("SELECT * FROM events WHERE id=?",(eid,))
    if not e:
        messagebox.showerror("Error","Event not found")
        return
    e = e[0]
    top=tk.Toplevel(root); top.title("Update Event"); top.geometry("460x560")
    tk.Label(top,text="Event Name:").pack(pady=6)
    name=tk.Entry(top,width=45); name.insert(0,e[1]); name.pack(pady=4)
    tk.Label(top,text="Date:").pack(pady=6)
    date=DateEntry(top,date_pattern='yyyy-mm-dd'); 
    try:
        date.set_date(datetime.strptime(e[2],"%Y-%m-%d"))
    except:
        pass
    date.pack(pady=4)
    tk.Label(top,text="Location:").pack(pady=6)
    location=tk.Entry(top,width=45); location.insert(0,e[3]); location.pack(pady=4)
    tk.Label(top,text="Budget:").pack(pady=6)
    budget=tk.Entry(top,width=45); budget.insert(0,str(e[4])); budget.pack(pady=4)
    tk.Label(top,text="Virtual (1=Yes/0=No):").pack(pady=6)
    is_virtual=tk.Entry(top,width=45); is_virtual.insert(0,str(e[5])); is_virtual.pack(pady=4)
    tk.Label(top,text="Link:").pack(pady=6)
    link=tk.Entry(top,width=45); link.insert(0,e[6] if e[6] else ""); link.pack(pady=4)
    tk.Label(top,text="Host:").pack(pady=6)
    host=tk.Entry(top,width=45); host.insert(0,e[7] if e[7] else ""); host.pack(pady=4)
    tk.Label(top,text="Speaker:").pack(pady=6)
    speaker=tk.Entry(top,width=45); speaker.insert(0,e[8] if e[8] else ""); speaker.pack(pady=4)

    def save():
        try:
            b = float(budget.get()) if budget.get().strip() else 0.0
        except:
            b = 0.0
        try:
            v = int(is_virtual.get()) if is_virtual.get().strip() else 0
        except:
            v = 0
        execute("""UPDATE events SET name=?,date=?,location=?,budget=?,is_virtual=?,link=?,host=?,speaker=? WHERE id=?""",
                (name.get().strip(), date.get_date().strftime("%Y-%m-%d"), location.get().strip(), b, v, link.get().strip(), host.get().strip(), speaker.get().strip(), eid))
        messagebox.showinfo("Updated","Event Updated")
        top.destroy()
        show_events()
    tk.Button(top,text="Save",command=save, **BUTTON_STYLE).pack(pady=12)


def delete_event(tree):
    sel = tree.selection()
    if not sel:
        messagebox.showwarning("Warning","Select event(s)")
        return
    if not messagebox.askyesno("Confirm","Delete selected event(s)?"):
        return
    for s in sel:
        eid=tree.item(s)['values'][0]
        execute("DELETE FROM events WHERE id=?",(eid,))
        execute("DELETE FROM attendees WHERE event_id=?", (eid,))
        execute("DELETE FROM tickets WHERE event_id=?", (eid,))
        execute("DELETE FROM budget WHERE event_id=?", (eid,))
        execute("DELETE FROM campaigns WHERE event_id=?", (eid,))
    messagebox.showinfo("Deleted","Event(s) deleted")
    show_events()

def export_csv(tree,filename):
    rows=[tree.item(child)['values'] for child in tree.get_children()]
    with open(filename,'w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f)
        writer.writerow(["ID","Name","Date","Location","Budget","Virtual","Host","Speaker","Days Left"])
        writer.writerows(rows)
    messagebox.showinfo("Exported",f"Exported to {os.path.abspath(filename)}")

# --------------------- Attendees Module ---------------------

def show_attendees():
    for w in main_frame.winfo_children():
        if w is not header:
            w.destroy()
    body = tk.Frame(main_frame, bg="#f2f2f2")
    body.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

    title_outer, title_inner = make_3d(body)
    title_outer.pack(fill=tk.X, pady=6)
    tk.Label(title_inner, text="🧑 Attendees Management", font=("Helvetica", 20, "bold"), bg=title_inner.cget('bg')).pack(pady=8)

    top_frame = tk.Frame(body, bg=body.cget('bg'))
    top_frame.pack(fill=tk.X)

    tk.Label(top_frame, text="Select Event:", bg=top_frame.cget('bg')).pack(side=tk.LEFT, padx=6)
    event_combo = ttk.Combobox(top_frame, state='readonly')
    events = fetch("SELECT id, name FROM events ORDER BY date ASC")
    event_map = {str(e[0]): e[1] for e in events}
    event_combo['values'] = [f"{e[0]} - {e[1]}" for e in events]
    if events:
        event_combo.current(0)
    event_combo.pack(side=tk.LEFT, padx=6)

    def load_attendees():
        for child in tree.get_children():
            tree.delete(child)
        sel = event_combo.get()
        if not sel:
            return
        eid = int(sel.split(' - ')[0])
        rows = fetch("SELECT * FROM attendees WHERE event_id=? ORDER BY id ASC", (eid,))
        for r in rows:
            tree.insert('', 'end', values=(r[0], r[2], r[3], r[4], 'Yes' if r[5] else 'No', r[6]))

    load_btn = tk.Button(top_frame, text="Load", command=load_attendees, **BUTTON_STYLE)
    load_btn.pack(side=tk.LEFT, padx=6)

    columns = ("ID","Name","Email","Ticket","Checked-In","Points")
    tree = ttk.Treeview(body, columns=columns, show='headings', selectmode='extended')
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=140)
    tree.pack(fill=tk.BOTH, expand=True, pady=10, padx=6)

    btn_frame = tk.Frame(body, bg=body.cget('bg'))
    btn_frame.pack(pady=6)
    tk.Button(btn_frame, text="Add Attendee", command=lambda:add_attendee_popup(event_combo, tree), **BUTTON_STYLE).grid(row=0,column=0,padx=6)
    tk.Button(btn_frame, text="Toggle Check-In", command=lambda:toggle_checkin(tree, event_combo), **BUTTON_STYLE).grid(row=0,column=1,padx=6)
    tk.Button(btn_frame, text="Award Points", command=lambda:award_points(tree), **BUTTON_STYLE).grid(row=0,column=2,padx=6)
    tk.Button(btn_frame, text="Export CSV", command=lambda:export_attendees(tree), **BUTTON_STYLE).grid(row=0,column=3,padx=6)

# Attendee popups and actions

def add_attendee_popup(event_combo, tree):
    sel = event_combo.get()
    if not sel:
        messagebox.showwarning("Warning","Select event first")
        return
    eid = int(sel.split(' - ')[0])
    top = tk.Toplevel(root)
    top.title("Add Attendee")
    top.geometry("380x300")
    tk.Label(top, text="Name:").pack(pady=6)
    name = tk.Entry(top, width=40); name.pack(pady=4)
    tk.Label(top, text="Email:").pack(pady=6)
    email = tk.Entry(top, width=40); email.pack(pady=4)
    tk.Label(top, text="Ticket Type:").pack(pady=6)
    ticket = tk.Entry(top, width=40); ticket.insert(0,'General'); ticket.pack(pady=4)

    def save():
        execute("INSERT INTO attendees (event_id,name,email,ticket_type) VALUES (?,?,?,?)", (eid, name.get().strip(), email.get().strip(), ticket.get().strip()))
        messagebox.showinfo("Added","Attendee added")
        top.destroy()
        # reload
        for child in tree.get_children():
            tree.delete(child)
        rows = fetch("SELECT * FROM attendees WHERE event_id=? ORDER BY id ASC", (eid,))
        for r in rows:
            tree.insert('', 'end', values=(r[0], r[2], r[3], r[4], 'Yes' if r[5] else 'No', r[6]))

    tk.Button(top, text="Save", command=save, **BUTTON_STYLE).pack(pady=12)


def toggle_checkin(tree, event_combo):
    sel = tree.selection()
    if not sel:
        messagebox.showwarning("Warning","Select attendee(s)")
        return
    for s in sel:
        aid = tree.item(s)['values'][0]
        row = fetch("SELECT check_in_status FROM attendees WHERE id=?", (aid,))
        if not row:
            continue
        new = 0 if row[0][0]==1 else 1
        execute("UPDATE attendees SET check_in_status=? WHERE id=?", (new, aid))
    # reload view
    show_attendees()


def award_points(tree):
    sel = tree.selection()
    if not sel:
        messagebox.showwarning("Warning","Select attendee(s)")
        return
    amount = simpledialog.askinteger("Points","Points to award:", minvalue=1, initialvalue=10)
    if amount is None:
        return
    for s in sel:
        aid = tree.item(s)['values'][0]
        execute("UPDATE attendees SET points = points + ? WHERE id=?", (amount, aid))
    messagebox.showinfo("Done","Points awarded")
    show_attendees()


def export_attendees(tree):
    rows=[tree.item(child)['values'] for child in tree.get_children()]
    fn = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV','*.csv')])
    if not fn:
        return
    with open(fn,'w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f)
        writer.writerow(["ID","Name","Email","Ticket","Checked-In","Points"])
        writer.writerows(rows)
    messagebox.showinfo("Exported",f"Exported to {os.path.abspath(fn)}")

# --------------------- Budget Module ---------------------

def show_budget():
    for w in main_frame.winfo_children():
        if w is not header:
            w.destroy()
    body = tk.Frame(main_frame, bg="#f2f2f2")
    body.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

    title_outer, title_inner = make_3d(body)
    title_outer.pack(fill=tk.X, pady=6)
    tk.Label(title_inner, text="💰 Budget Management", font=("Helvetica", 20, "bold"), bg=title_inner.cget('bg')).pack(pady=8)

    top_frame = tk.Frame(body, bg=body.cget('bg'))
    top_frame.pack(fill=tk.X)
    tk.Label(top_frame, text="Select Event:", bg=top_frame.cget('bg')).pack(side=tk.LEFT, padx=6)
    event_combo = ttk.Combobox(top_frame, state='readonly')
    events = fetch("SELECT id, name FROM events ORDER BY date ASC")
    event_combo['values'] = [f"{e[0]} - {e[1]}" for e in events]
    if events:
        event_combo.current(0)
    event_combo.pack(side=tk.LEFT, padx=6)

    def load_budget():
        for child in tree.get_children():
            tree.delete(child)
        sel = event_combo.get()
        if not sel:
            return
        eid = int(sel.split(' - ')[0])
        rows = fetch("SELECT * FROM budget WHERE event_id=? ORDER BY id ASC", (eid,))
        for r in rows:
            tree.insert('', 'end', values=(r[0], r[2], r[3], r[4]))
        # update summary chart
        update_budget_chart(eid)

    load_btn = tk.Button(top_frame, text="Load", command=load_budget, **BUTTON_STYLE)
    load_btn.pack(side=tk.LEFT, padx=6)

    columns = ("ID","Category","Amount","Spent")
    tree = ttk.Treeview(body, columns=columns, show='headings', selectmode='extended')
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=150)
    tree.pack(fill=tk.BOTH, expand=True, pady=10, padx=6)

    btn_frame = tk.Frame(body, bg=body.cget('bg'))
    btn_frame.pack(pady=6)
    tk.Button(btn_frame, text="Add Item", command=lambda:add_budget_item(event_combo, tree), **BUTTON_STYLE).grid(row=0,column=0,padx=6)
    tk.Button(btn_frame, text="Edit Item", command=lambda:edit_budget_item(tree, event_combo), **BUTTON_STYLE).grid(row=0,column=1,padx=6)
    tk.Button(btn_frame, text="Delete Item", command=lambda:delete_budget_item(tree, event_combo), **BUTTON_STYLE).grid(row=0,column=2,padx=6)
    tk.Button(btn_frame, text="Export CSV", command=lambda:export_budget(tree), **BUTTON_STYLE).grid(row=0,column=3,padx=6)

    # Chart area
    chart_outer, chart_inner = make_3d(body)
    chart_outer.pack(fill=tk.BOTH, expand=True, pady=10)

    def update_budget_chart(eid):
        for child in chart_inner.winfo_children():
            child.destroy()
        rows = fetch("SELECT category, amount, spent FROM budget WHERE event_id=?", (eid,))
        if not rows:
            tk.Label(chart_inner, text="No budget items", bg=chart_inner.cget('bg')).pack(pady=12)
            return
        categories = [r[0] for r in rows]
        amounts = [r[1] for r in rows]
        spent = [r[2] for r in rows]
        fig, ax = plt.subplots(figsize=(6,3))
        ax.pie(amounts, labels=categories, autopct='%1.1f%%')
        ax.set_title('Budget Allocation')
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=chart_inner)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# Budget CRUD

def add_budget_item(event_combo, tree):
    sel = event_combo.get()
    if not sel:
        messagebox.showwarning("Warning","Select event first")
        return
    eid = int(sel.split(' - ')[0])
    top = tk.Toplevel(root); top.title('Add Budget Item'); top.geometry('380x260')
    tk.Label(top, text='Category:').pack(pady=6)
    cat = tk.Entry(top, width=40); cat.pack(pady=4)
    tk.Label(top, text='Amount:').pack(pady=6)
    amt = tk.Entry(top, width=40); amt.pack(pady=4)
    tk.Label(top, text='Spent (optional):').pack(pady=6)
    spent = tk.Entry(top, width=40); spent.pack(pady=4)

    def save():
        try:
            a = float(amt.get())
        except:
            a = 0.0
        try:
            s = float(spent.get()) if spent.get().strip() else 0.0
        except:
            s = 0.0
        execute('INSERT INTO budget (event_id, category, amount, spent) VALUES (?,?,?,?)', (eid, cat.get().strip(), a, s))
        messagebox.showinfo('Added','Budget item added')
        top.destroy()
        show_budget()
    tk.Button(top, text='Save', command=save, **BUTTON_STYLE).pack(pady=10)


def edit_budget_item(tree, event_combo):
    sel = tree.selection()
    if not sel:
        messagebox.showwarning('Warning','Select item')
        return
    item = tree.item(sel[0])['values']
    bid = item[0]
    top = tk.Toplevel(root); top.title('Edit Budget Item'); top.geometry('380x260')
    tk.Label(top, text='Category:').pack(pady=6)
    cat = tk.Entry(top, width=40); cat.insert(0, item[1]); cat.pack(pady=4)
    tk.Label(top, text='Amount:').pack(pady=6)
    amt = tk.Entry(top, width=40); amt.insert(0, str(item[2])); amt.pack(pady=4)
    tk.Label(top, text='Spent:').pack(pady=6)
    spent = tk.Entry(top, width=40); spent.insert(0, str(item[3])); spent.pack(pady=4)

    def save():
        try:
            a = float(amt.get())
        except:
            a = 0.0
        try:
            s = float(spent.get())
        except:
            s = 0.0
        execute('UPDATE budget SET category=?, amount=?, spent=? WHERE id=?', (cat.get().strip(), a, s, bid))
        messagebox.showinfo('Updated','Budget item updated')
        top.destroy()
        show_budget()
    tk.Button(top, text='Save', command=save, **BUTTON_STYLE).pack(pady=10)


def delete_budget_item(tree, event_combo):
    sel = tree.selection()
    if not sel:
        messagebox.showwarning('Warning','Select item')
        return
    if not messagebox.askyesno('Confirm','Delete selected budget item(s)?'):
        return
    for s in sel:
        bid = tree.item(s)['values'][0]
        execute('DELETE FROM budget WHERE id=?', (bid,))
    messagebox.showinfo('Deleted','Item(s) deleted')
    show_budget()


def export_budget(tree):
    rows=[tree.item(child)['values'] for child in tree.get_children()]
    fn = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV','*.csv')])
    if not fn:
        return
    with open(fn,'w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f)
        writer.writerow(['ID','Category','Amount','Spent'])
        writer.writerows(rows)
    messagebox.showinfo('Exported', f'Exported to {os.path.abspath(fn)}')

# --------------------- Marketing Module ---------------------

def show_marketing():
    for w in main_frame.winfo_children():
        if w is not header:
            w.destroy()
    body = tk.Frame(main_frame, bg="#f2f2f2")
    body.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

    title_outer, title_inner = make_3d(body)
    title_outer.pack(fill=tk.X, pady=6)
    tk.Label(title_inner, text="📧 Marketing Campaigns", font=("Helvetica", 20, "bold"), bg=title_inner.cget('bg')).pack(pady=8)

    top_frame = tk.Frame(body, bg=body.cget('bg'))
    top_frame.pack(fill=tk.X)
    tk.Label(top_frame, text="Select Event:", bg=top_frame.cget('bg')).pack(side=tk.LEFT, padx=6)
    event_combo = ttk.Combobox(top_frame, state='readonly')
    events = fetch("SELECT id, name FROM events ORDER BY date ASC")
    event_combo['values'] = [f"{e[0]} - {e[1]}" for e in events]
    if events:
        event_combo.current(0)
    event_combo.pack(side=tk.LEFT, padx=6)

    columns = ("ID","Name","Type","Sent To","Opens","Clicks")
    tree = ttk.Treeview(body, columns=columns, show='headings', selectmode='extended')
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=140)
    tree.pack(fill=tk.BOTH, expand=True, pady=10, padx=6)

    btn_frame = tk.Frame(body, bg=body.cget('bg'))
    btn_frame.pack(pady=6)
    tk.Button(btn_frame, text="Create Campaign", command=lambda:create_campaign_popup(event_combo, tree), **BUTTON_STYLE).grid(row=0,column=0,padx=6)
    tk.Button(btn_frame, text="Simulate Send", command=lambda:simulate_send(event_combo, tree), **BUTTON_STYLE).grid(row=0,column=1,padx=6)
    tk.Button(btn_frame, text="Refresh", command=lambda:load_campaigns(event_combo, tree), **BUTTON_STYLE).grid(row=0,column=2,padx=6)
    tk.Button(btn_frame, text="Export CSV", command=lambda:export_campaigns(tree), **BUTTON_STYLE).grid(row=0,column=3,padx=6)

    load_campaigns(event_combo, tree)


def create_campaign_popup(event_combo, tree):
    sel = event_combo.get()
    if not sel:
        messagebox.showwarning('Warning','Select event first')
        return
    eid = int(sel.split(' - ')[0])
    top = tk.Toplevel(root); top.title('Create Campaign'); top.geometry('420x340')
    tk.Label(top, text='Campaign Name:').pack(pady=6)
    name = tk.Entry(top, width=50); name.pack(pady=4)
    tk.Label(top, text='Type (Email/SMS):').pack(pady=6)
    ctype = ttk.Combobox(top, values=['Email','SMS','WhatsApp'], state='readonly'); ctype.current(0); ctype.pack(pady=4)
    tk.Label(top, text='Recipients (comma-separated emails or phone numbers):').pack(pady=6)
    recp = tk.Text(top, height=6, width=50); recp.pack(pady=4)

    def save():
        recipients = recp.get('1.0', 'end').strip()
        # Calculate sent_to count based on comma separation
        sent_count = len([r.strip() for r in recipients.split(',') if r.strip()])
        
        if not name.get().strip():
             messagebox.showerror('Error', 'Campaign Name cannot be empty.')
             return
             
        execute('INSERT INTO campaigns (event_id, type, sent_to, clicks, opens, name) VALUES (?,?,?,?,?,?)', (eid, ctype.get(), sent_count, 0, 0, name.get().strip()))
        messagebox.showinfo('Created','Campaign created (not actually sent)')
        top.destroy()
        load_campaigns(event_combo, tree)
    tk.Button(top, text='Save', command=save, **BUTTON_STYLE).pack(pady=8)


def load_campaigns(event_combo, tree):
    for child in tree.get_children():
        tree.delete(child)
    sel = event_combo.get()
    if not sel:
        return
    eid = int(sel.split(' - ')[0])
    # The fix ensures 'name' is in the SELECT statement, but the table creation must be correct.
    rows = fetch('SELECT id, name, type, sent_to, opens, clicks FROM campaigns WHERE event_id=? ORDER BY id DESC', (eid,))
    for r in rows:
        tree.insert('', 'end', values=(r[0], r[1], r[2], r[3], r[4], r[5]))


def simulate_send(event_combo, tree):
    sel = event_combo.get()
    if not sel:
        messagebox.showwarning('Warning','Select event first')
        return
    eid = int(sel.split(' - ')[0])
    campaigns = fetch('SELECT id, sent_to FROM campaigns WHERE event_id=?', (eid,))
    if not campaigns:
        messagebox.showinfo('None','No campaigns to send')
        return
    # simulate opens and clicks randomly based on sent_to
    for c in campaigns:
        cid = c[0]
        sent = c[1]
        opens = int(sent * random.uniform(0.05, 0.4))
        clicks = int(opens * random.uniform(0.05, 0.5))
        execute('UPDATE campaigns SET opens=?, clicks=? WHERE id=?', (opens, clicks, cid))
    messagebox.showinfo('Sent','Simulation: campaigns updated with opens/clicks')
    load_campaigns(event_combo, tree)


def export_campaigns(tree):
    rows=[tree.item(child)['values'] for child in tree.get_children()]
    fn = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV','*.csv')])
    if not fn:
        return
    with open(fn,'w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f)
        writer.writerow(['ID','Name','Type','Sent To','Opens','Clicks'])
        writer.writerows(rows)
    messagebox.showinfo('Exported', f'Exported to {os.path.abspath(fn)}')

# --------------------- Sidebar ---------------------

# Sidebar buttons
# Button style configuration (3D classic look)
btn_kwargs = {
    "bg": "#d9d9d9",
    "fg": "black",
    "font": ("Arial", 11, "bold"),
    "relief": "raised",
    "bd": 3,
    "padx": 5,
    "pady": 5,
    "activebackground": "#bfbfbf"
}

btn_events = tk.Button(sidebar, text='📅 Events', command=show_events, **btn_kwargs)
btn_events.pack(pady=6, fill='x', padx=10)
btn_att = tk.Button(sidebar, text='🧑 Attendees', command=show_attendees, **btn_kwargs)
btn_att.pack(pady=6, fill='x', padx=10)
btn_budget = tk.Button(sidebar, text='💰 Budget', command=show_budget, **btn_kwargs)
btn_budget.pack(pady=6, fill='x', padx=10)
btn_mark = tk.Button(sidebar, text='📧 Marketing', command=show_marketing, **btn_kwargs)
btn_mark.pack(pady=6, fill='x', padx=10)

# --------------------- App exit handler ---------------------

def on_closing():
    if messagebox.askokcancel("Quit", "Do you want to quit?"):
        try:
            conn.commit()
            conn.close()
        except:
            pass
        root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)

# --------------------- Start ---------------------
show_dashboard()
root.mainloop()