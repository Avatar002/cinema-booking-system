import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


#  DESIGN SYSTEM 


class DS:
    BG_BASE      = "#121212"    # Main background (Deep Dark)
    BG_SIDE      = "#1E1E1E"    # Sidebar background
    ACCENT_GOLD  = "#F5C518"    # IMDb Gold
    ACCENT_TEAL  = "#00ADB5"    # Interactive Teal
    TXT_PRIMARY  = "#EEEEEE"    # Light gray text
    TXT_MUTED    = "#757575"    # Dim text
    
    # Fonts
    F_TITLE      = ("Segoe UI", 18, "bold")
    F_HEADER     = ("Segoe UI", 11, "bold")
    F_BODY       = ("Segoe UI", 10)
    F_SMALL      = ("Segoe UI", 9)
    F_SEAT       = ("Consolas", 9, "bold")


#  DATABASE ARCHITECTURE ---


_db_conn = None

def get_db():
    global _db_conn
    if not _db_conn:
        _db_conn = sqlite3.connect(":memory:", check_same_thread=False)
        _db_conn.row_factory = sqlite3.Row
        _db_conn.execute("PRAGMA foreign_keys = ON;")
    return _db_conn

def setup_database():
    """ Initializes the 5 tables, the required Trigger, and seed data. """
    conn = get_db()
    conn.executescript("""
        CREATE TABLE Movies (
            movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, rating TEXT, duration INTEGER
        );
        CREATE TABLE Showtimes (
            show_id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id INTEGER REFERENCES Movies(movie_id),
            s_date TEXT, s_time TEXT, hall TEXT, price REAL
        );
        CREATE TABLE Seats (
            seat_id INTEGER PRIMARY KEY AUTOINCREMENT,
            row_ltr TEXT, s_num INTEGER, s_type TEXT,
            UNIQUE(row_ltr, s_num)
        );
        CREATE TABLE Customers (
            cust_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, email TEXT UNIQUE
        );
        CREATE TABLE Bookings (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            cust_id INTEGER REFERENCES Customers(cust_id),
            show_id INTEGER REFERENCES Showtimes(show_id),
            seat_id INTEGER REFERENCES Seats(seat_id)
        );

        -- REQUIREMENT: Trigger to prevent double booking of the same seat
        CREATE TRIGGER trg_check_seat BEFORE INSERT ON Bookings
        BEGIN
            SELECT RAISE(ABORT, 'ERR_TAKEN') 
            WHERE EXISTS (SELECT 1 FROM Bookings WHERE show_id=NEW.show_id AND seat_id=NEW.seat_id);
        END;
    """)
    
    # Inserting Sample Data
    cur = conn.cursor()
    cur.executemany("INSERT INTO Movies (title, rating, duration) VALUES (?,?,?)", 
                    [("The Dark Knight", "PG-13", 152), ("Inception", "PG-13", 148), ("Interstellar", "PG-13", 169)])
    cur.executemany("INSERT INTO Showtimes (movie_id, s_date, s_time, hall, price) VALUES (?,?,?,?,?)",
                    [(1, "2026-05-10", "18:00", "Hall A", 15.0), (2, "2026-05-10", "21:00", "Hall B", 12.0), (3, "2026-05-11", "17:00", "IMAX", 20.0)])
    
    # Create 40 seats (5 rows x 8 columns)
    seats = [(r, c, "Premium" if r in "AE" else "Standard") for r in "ABCDE" for c in range(1, 9)]
    cur.executemany("INSERT INTO Seats (row_ltr, s_num, s_type) VALUES (?,?,?)", seats)
    
    # Create 10 dummy customers
    customers = [(f"Customer {i}", f"cust{i}@cinema.com") for i in range(1, 11)]
    cur.executemany("INSERT INTO Customers (name, email) VALUES (?,?)", customers)
    
    conn.commit()


# --Queries 


def get_all_showtimes():
    return get_db().execute("""
        SELECT st.show_id, m.title, st.s_date, st.s_time, st.hall, st.price,
               (m.title || ' | ' || st.s_date || ' ' || st.s_time) as label
        FROM Showtimes st JOIN Movies m ON m.movie_id = st.movie_id
    """).fetchall()

def get_booked_ids(show_id):
    return {r["seat_id"] for r in get_db().execute("SELECT seat_id FROM Bookings WHERE show_id=?", (show_id,))}

def get_available_seats_sql(show_id):
    """ REQUIREMENT: Complex SQL Query using LEFT JOIN to find availability """
    return get_db().execute("""
        SELECT s.seat_id, (s.row_ltr || s.s_num) as label, s.s_type
        FROM Seats s
        LEFT JOIN Bookings b ON b.seat_id = s.seat_id AND b.show_id = ?
        WHERE b.seat_id IS NULL
    """, (show_id,)).fetchall()

def get_seat_inventory():
    return get_db().execute("SELECT * FROM Seats ORDER BY row_ltr, s_num").fetchall()

def get_booking_logs():
    return get_db().execute("""
        SELECT b.book_id, c.name, m.title, (s.row_ltr || s.s_num) as seat_label
        FROM Bookings b
        JOIN Customers c ON c.cust_id = b.cust_id
        JOIN Showtimes st ON st.show_id = b.show_id
        JOIN Movies m ON m.movie_id = st.movie_id
        JOIN Seats s ON s.seat_id = b.seat_id
        ORDER BY b.book_id DESC LIMIT 10
    """).fetchall()

def execute_booking_procedure(c_id, s_id, seat_id):
    """ REQUIREMENT: Simulated Procedure using atomic Transactions (BEGIN/COMMIT/ROLLBACK) """
    conn = get_db()
    try:
        conn.execute("BEGIN;") # Start Transaction
        conn.execute("INSERT INTO Bookings (cust_id, show_id, seat_id) VALUES (?,?,?)", (c_id, s_id, seat_id))
        conn.commit() # Success
        return {"ok": True, "msg": "Booking confirmed! Enjoy your movie."}
    except sqlite3.OperationalError as e:
        conn.rollback() # Cancel on error
        if "ERR_TAKEN" in str(e): return {"ok": False, "msg": "Transaction Failed: Seat already taken!"}
        return {"ok": False, "msg": str(e)}
    except Exception as e:
        conn.rollback()
        return {"ok": False, "msg": f"System Error: {e}"}


# --- Tkinter Desktop Application


class CinemaPro(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cinema Booking Pro — Advanced Edition")
        self.configure(bg=DS.BG_BASE)
        self.state('zoomed') # Fullscreen for better visibility
        
        self.data_showtimes = get_all_showtimes()
        self.data_seats = get_seat_inventory()
        self.state_booked_ids = set()
        self.state_selected_seat = None # (id, label)
        self.btns_cache = {}
        
        self.draw_ui()
        if self.data_showtimes:
            self.combo_var.set(self.data_showtimes[0]["label"])
            self.refresh_showtime_context()

    def draw_ui(self):
        """ Master layout construction using nested frames and grid/pack """
        # --- HEADER ---
        header = tk.Frame(self, bg=DS.BG_SIDE, height=70)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        tk.Label(header, text="  🎥  CINEMA BOOKING SYSTEM PRO", font=DS.F_TITLE, fg=DS.ACCENT_GOLD, bg=DS.BG_SIDE).pack(side="left", padx=20)
        

        # --- BODY ---
        container = tk.Frame(self, bg=DS.BG_BASE)
        container.pack(fill="both", expand=True)

        # 1. Left Sidebar (Controls)
        sidebar = tk.Frame(container, bg=DS.BG_SIDE, width=380)
        sidebar.pack(side="left", fill="y", padx=(0,1))
        sidebar.pack_propagate(False)
        
        self.render_sidebar_content(sidebar)

        # 2. Main Area (Visual Seat Map)
        main_area = tk.Frame(container, bg=DS.BG_BASE)
        main_area.pack(side="left", fill="both", expand=True)
        
        self.render_main_display(main_area)

    def render_sidebar_content(self, parent):
        """ Sidebar widgets for showtime, customer, and logs """
        inner = tk.Frame(parent, bg=DS.BG_SIDE, padx=25, pady=30)
        inner.pack(fill="both", expand=True)

        # Showtime Selection
        self.create_sec_header(inner, "1. SELECT SHOWTIME")
        self.combo_var = tk.StringVar()
        combo = ttk.Combobox(inner, textvariable=self.combo_var, values=[s["label"] for s in self.data_showtimes], state="readonly", font=DS.F_BODY)
        combo.pack(fill="x", pady=(0, 25))
        combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_showtime_context())

        # Customer ID Input ( from 1-3 to 1-10)
        self.create_sec_header(inner, "2. CUSTOMER ID (1-10)")
        self.cust_var = tk.StringVar(value="1")
        tk.Entry(inner, textvariable=self.cust_var, font=DS.F_BODY, bg="#2A2A2A", fg="white", bd=0, insertbackground="white").pack(fill="x", ipady=8, pady=(0, 25))

        # Selection Status
        self.create_sec_header(inner, "3. CURRENT SELECTION")
        self.lbl_selected = tk.Label(inner, text="NONE SELECTED", font=DS.F_TITLE, fg=DS.TXT_MUTED, bg=DS.BG_SIDE)
        self.lbl_selected.pack(anchor="w", pady=(0, 25))

        # Booking Action
        btn_book = tk.Button(inner, text="CONFIRM BOOKING", font=DS.F_HEADER, bg=DS.ACCENT_GOLD, fg="black", bd=0, cursor="hand2", command=self.handle_booking_action)
        btn_book.pack(fill="x", ipady=12, pady=(0, 30))

        # Live Logs
        self.create_sec_header(inner, "RECENT BOOKING LOGS")
        self.log_box = tk.Text(inner, font=("Consolas", 9), bg="#181818", fg=DS.TXT_PRIMARY, bd=0, height=12, state="disabled", padx=10, pady=10)
        self.log_box.pack(fill="x")

    def render_main_display(self, parent):
        """ Visual cinema components: Screen and Seat Map """
        content = tk.Frame(parent, bg=DS.BG_BASE)
        content.place(relx=0.5, rely=0.45, anchor="center")

        # Visual Screen
        cv = tk.Canvas(content, width=650, height=60, bg=DS.BG_BASE, highlightthickness=0)
        cv.pack(pady=(0, 40))
        cv.create_rectangle(20, 10, 630, 45, fill="#0F3460", outline=DS.ACCENT_TEAL, width=2)
        cv.create_text(325, 27, text="◀   S  C  R  E  E  N   ▶", font=DS.F_HEADER, fill="white")

        # Seat Grid
        grid_f = tk.Frame(content, bg=DS.BG_BASE)
        grid_f.pack()

        for seat in self.data_seats:
            row_idx = "ABCDE".index(seat["row_ltr"])
            col_idx = seat["s_num"]
            
            btn = tk.Button(grid_f, text=seat["row_ltr"]+str(col_idx), font=DS.F_SEAT, width=6, height=2, bd=0, cursor="hand2", 
                            command=lambda s=seat: self.on_seat_selected(s))
            btn.grid(row=row_idx, column=col_idx, padx=4, pady=4)
            
            # Aisle Gap between 4 and 5
            if col_idx == 4: grid_f.grid_columnconfigure(col_idx, pad=25)
            
            self.btns_cache[seat["seat_id"]] = btn

        # Legend
        leg_f = tk.Frame(content, bg=DS.BG_BASE, pady=30)
        leg_f.pack()
        self.draw_legend_item(leg_f, "AVAILABLE", "#1B3A2A")
        self.draw_legend_item(leg_f, "BOOKED", "#2D2D2D")
        self.draw_legend_item(leg_f, "SELECTED", DS.ACCENT_GOLD)

    #  UI  
    def create_sec_header(self, parent, text):
        f = tk.Frame(parent, bg=DS.BG_SIDE)
        f.pack(fill="x", pady=(0, 10))
        tk.Label(f, text=text, font=DS.F_SMALL, fg=DS.ACCENT_GOLD, bg=DS.BG_SIDE).pack(side="left")
        tk.Frame(f, bg="#333", height=1).pack(side="left", fill="x", expand=True, padx=(10, 0))

    def draw_legend_item(self, parent, text, color):
        f = tk.Frame(parent, bg=DS.BG_BASE)
        f.pack(side="left", padx=15)
        tk.Frame(f, bg=color, width=15, height=15).pack(side="left", padx=5)
        tk.Label(f, text=text, font=DS.F_SMALL, fg=DS.TXT_MUTED, bg=DS.BG_BASE).pack(side="left")

    # --- CONTROLLER LOGIC ---
    def refresh_showtime_context(self):
        """ Reloads seat states when showtime changes or booking happens """
        current_label = self.combo_var.get()
        show = next(s for s in self.data_showtimes if s["label"] == current_label)
        
        # REQUIRED SQL CHECK: Get available seats via Left Join
        avail_count = len(get_available_seats_sql(show["show_id"]))
        print(f"[DB LOG] Query executed. Available seats via LEFT JOIN: {avail_count}")

        self.state_booked_ids = get_booked_ids(show["show_id"])
        self.state_selected_seat = None
        self.lbl_selected.config(text="NONE SELECTED", fg=DS.TXT_MUTED)
        self.repaint_seats()
        self.refresh_logs_ui()

    def repaint_seats(self):
        """ Updates button colors based on DB state """
        for s_id, btn in self.btns_cache.items():
            if s_id in self.state_booked_ids:
                btn.config(bg="#2D2D2D", fg="#555", text="X", state="disabled")
            elif self.state_selected_seat and self.state_selected_seat[0] == s_id:
                btn.config(bg=DS.ACCENT_GOLD, fg="black", text=self.state_selected_seat[1], state="normal")
            else:
                btn.config(bg="#1B3A2A", fg=DS.ACCENT_TEAL, text=btn.cget("text"), state="normal")

    def on_seat_selected(self, seat_row):
        """ Handles the clicking of a seat on the map """
        self.state_selected_seat = (seat_row["seat_id"], seat_row["row_ltr"] + str(seat_row["s_num"]))
        self.lbl_selected.config(text=self.state_selected_seat[1], fg=DS.ACCENT_GOLD)
        self.repaint_seats()

    def handle_booking_action(self):
        """ Validates and executes the booking procedure """
        if not self.state_selected_seat:
            return messagebox.showwarning("Incomplete", "Please select a seat from the map.")
        
        try:
            cid = int(self.cust_var.get())
            if cid < 1 or cid > 10:
                return messagebox.showwarning("Invalid ID", "Please enter a Customer ID between 1 and 10.")
                
            sid = next(s["show_id"] for s in self.data_showtimes if s["label"] == self.combo_var.get())
            
            # Execute Transactional Procedure
            result = execute_booking_procedure(cid, sid, self.state_selected_seat[0])
            
            if result["ok"]:
                messagebox.showinfo("Success", result["msg"])
                self.refresh_showtime_context()
            else:
                messagebox.showerror("Failed", result["msg"])
        except ValueError:
            messagebox.showerror("Error", "Customer ID must be a number.")

    def refresh_logs_ui(self):
        """ Updates the sidebar booking log box """
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        logs = get_booking_logs()
        for l in logs:
            self.log_box.insert("end", f"#{l['book_id']} | {l['name'][:9]:<9} | {l['title'][:12]:<12} | Seat {l['seat_label']}\n")
        self.log_box.config(state="disabled")

# --- MAIN EXECUTION ---

if __name__ == "__main__":
    setup_database()
    app = CinemaPro()
    app.mainloop()