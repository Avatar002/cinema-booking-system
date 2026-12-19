# ==============================================================================
# Project Author: Avatar
# ==============================================================================
#
#   C I N E M A   B O O K I N G   S Y S T E M   —   P r o f e s s i o n a l
#
#   A single-file Python desktop application that demonstrates:
#     •  Relational Database Design  (5 normalised SQLite tables)
#     •  SQL Triggers                (BEFORE INSERT duplicate prevention)
#     •  Explicit Transactions       (BEGIN / COMMIT / ROLLBACK)
#     •  Advanced SQL Queries        (LEFT JOIN for seat availability)
#     •  Professional tkinter GUI    (zero default Tk aesthetics)
#
#   Runtime Requirements:
#     •  Python 3.10+  (standard library only — sqlite3, tkinter)
#     •  No external packages, no image files, no configuration needed
#
#   To run:
#     python cinema_booking_pro.py
# ==============================================================================


# ==============================================================================
# SECTION 0 — STANDARD LIBRARY IMPORTS
# We rely exclusively on Python's built-in modules so the script is truly
# self-contained and runs on any standard Python 3.10+ installation.
#   • sqlite3   : embedded SQL database engine
#   • tkinter   : cross-platform GUI toolkit
#   • ttk       : themed Tk widgets (Combobox, Scrollbar, etc.)
#   • messagebox: standard dialog pop-ups (showinfo / showerror / showwarning)
# ==============================================================================

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


# ==============================================================================
# SECTION 1 — DESIGN SYSTEM (Single Source of Truth for All Visuals)
#
# Every colour, font, size, and spacing value used anywhere in the application
# is defined here as a named class constant. This approach means:
#   •  Changing the theme requires editing ONE place, not hunting through code
#   •  Naming colours semantically ("GOLD", "TEAL") instead of hex strings
#      makes the code readable and self-documenting
#   •  Designers (or professors) can quickly understand and modify the palette
#
# Palette rationale:
#   Deep charcoal (#1A1A2E) — premium cinema ambience, easy on the eyes
#   Gold   (#F5C518)        — IMDb-inspired, conveys prestige and selection
#   Teal   (#00A896)        — modern interactive accent, distinct from gold
#   Slate greys             — hierarchy of surface elevations (depth illusion)
# ==============================================================================

class DS:
    """
    Design System — all visual constants.
    Instantiate nothing; reference as DS.CONSTANT throughout the codebase.
    """

    # --------------------------------------------------------------------------
    # 1a. COLOUR PALETTE
    # --------------------------------------------------------------------------

    # Background layers — each level is slightly lighter to suggest depth
    BG_BASE      = "#1A1A2E"    # outermost shell (darkest, like a cinema seat)
    BG_SURFACE   = "#16213E"    # main panel surface
    BG_CARD      = "#0F3460"    # raised card / chip element
    BG_INPUT     = "#1E2A45"    # text-entry field backgrounds
    BG_DIVIDER   = "#2A3A5C"    # subtle borders and separators

    # Accent colours — used sparingly for maximum impact
    GOLD         = "#F5C518"    # primary accent: headings, selected seats, CTA
    GOLD_HOVER   = "#D4A900"    # gold on hover (slightly darker)
    GOLD_DIM     = "#7A5C00"    # very dim gold for subtle highlights
    TEAL         = "#00A896"    # secondary accent: interactive elements
    TEAL_HOVER   = "#008F7F"    # teal on hover
    TEAL_DIM     = "#004D45"    # dim teal for seat-available backgrounds

    # Semantic status colours
    SUCCESS      = "#27AE60"    # booking confirmed
    SUCCESS_DIM  = "#145A32"    # dim success (available seat bg)
    DANGER       = "#E74C3C"    # booking error / booked seat marker
    DANGER_DIM   = "#641E16"    # dim danger (booked seat bg)
    WARNING      = "#F39C12"    # caution / informational

    # Text hierarchy — 4 levels of emphasis
    TEXT_PRIMARY = "#E0E0E0"    # main readable text (light grey, not pure white)
    TEXT_SECONDARY = "#A0AEC0"  # supporting labels, metadata
    TEXT_MUTED   = "#607080"    # placeholders, divider labels
    TEXT_ON_GOLD = "#1A1A2E"    # text placed on gold backgrounds (must be dark)
    TEXT_ON_TEAL = "#FFFFFF"    # text placed on teal backgrounds

    # Cinema screen canvas colours
    SCREEN_BG    = "#0A0F1E"    # deep navy behind the screen element
    SCREEN_GLOW  = "#00C8FF"    # bright cyan glow line on the screen
    SCREEN_TEXT  = "#B0E0FF"    # text colour inside the screen bar

    # --------------------------------------------------------------------------
    # 1b. SEAT STATE COLOUR DEFINITIONS
    # Each seat button can be in one of three visual states.
    # Stored as dicts so _refresh_seat_colors() can apply them uniformly.
    # --------------------------------------------------------------------------
    SEAT_AVAILABLE = {
        "bg":     "#0D3B2A",    # dark green background
        "fg":     "#2ECC71",    # bright green label text
        "active": "#1A5C40",    # slightly lighter on hover
    }
    SEAT_BOOKED = {
        "bg":     "#1C1C1C",    # near-black, recedes visually
        "fg":     "#3D3D3D",    # very dim text (unclickable)
        "active": "#1C1C1C",    # no hover effect (disabled)
    }
    SEAT_SELECTED = {
        "bg":     "#5C3A00",    # dark amber background
        "fg":     "#F5C518",    # gold label text
        "active": "#7A4E00",    # slightly lighter amber on hover
    }

    # --------------------------------------------------------------------------
    # 1c. TYPOGRAPHY
    # Using "Segoe UI" (Windows), which degrades gracefully to "Helvetica"
    # on macOS and Linux. We define named font tuples for every text role
    # so font changes cascade correctly from one definition.
    # --------------------------------------------------------------------------
    _FF  = "Segoe UI"          # primary font family
    _FFM = "Consolas"          # monospace font for the log / code-like text

    # Title hierarchy
    F_APP_TITLE  = (_FF, 18, "bold")      # application name in header
    F_SECTION    = (_FF, 10, "bold")      # section heading labels
    F_MOVIE_NAME = (_FF, 13, "bold")      # movie title in chip
    F_SELECTED   = (_FF, 22, "bold")      # large selected-seat readout

    # Body text
    F_BODY       = (_FF, 11)              # general body text
    F_BODY_BOLD  = (_FF, 11, "bold")      # emphasised body
    F_SMALL      = (_FF,  9)              # captions, hints
    F_SMALL_BOLD = (_FF,  9, "bold")      # small but emphasised
    F_BADGE      = (_FF,  8, "bold")      # coloured badge chips

    # Functional
    F_BUTTON     = (_FF, 12, "bold")      # primary action button
    F_SEAT       = (_FF,  8, "bold")      # text inside seat grid buttons
    F_LOG        = (_FFM, 9)              # monospace booking log

    # --------------------------------------------------------------------------
    # 1d. LAYOUT METRICS
    # --------------------------------------------------------------------------
    PAD_LG   = 20      # large padding (section gaps)
    PAD_MD   = 12      # medium padding (inner element spacing)
    PAD_SM   = 6       # small padding (tight inline spacing)
    PAD_XS   = 3       # extra small (within badges / chips)

    SEAT_W   = 54      # seat button width  in pixels
    SEAT_H   = 38      # seat button height in pixels
    SEAT_GAP = 7       # gap between seat buttons in pixels

    ROWS     = 5       # number of seat rows  (A → E)
    COLS     = 8       # number of seat columns (1 → 8)
    ROW_LABELS = list("ABCDE")

    # Window dimensions
    WIN_W    = 1180
    WIN_H    = 760


# ==============================================================================
# SECTION 2 — DATABASE CONNECTION MANAGEMENT
#
# We use a module-level singleton pattern for the SQLite connection.
# A single shared connection is created once and reused for the entire
# application lifetime, which is correct for a single-threaded desktop app.
#
# Using ":memory:" means the database lives only in RAM — it is always
# fresh on launch (perfect for demos) and leaves no files on disk.
# To enable persistence, change DB_PATH to a file path like "cinema.db".
# ==============================================================================

DB_PATH: str = ":memory:"      # change to "cinema.db" for disk persistence
_connection: sqlite3.Connection | None = None


def get_db() -> sqlite3.Connection:
    """
    Lazy singleton accessor for the SQLite connection.

    Returns the existing connection if already open, or creates and
    configures a new one. The row_factory is set to sqlite3.Row so that
    query results support both index-based and column-name-based access
    (e.g., row["seat_id"] instead of row[0]).
    """
    global _connection
    if _connection is None:
        _connection = sqlite3.connect(DB_PATH, check_same_thread=False)
        _connection.row_factory = sqlite3.Row       # named column access
        _connection.execute("PRAGMA foreign_keys = ON;")  # enforce FK integrity
    return _connection


# ==============================================================================
# SECTION 3 — DATABASE SCHEMA (DDL — Data Definition Language)
#
# The five tables model a simplified but realistic cinema domain:
#
#   Movies      — the film catalogue (title, genre, rating, runtime)
#   Showtimes   — a scheduled screening linking a Movie to a date/hall/price
#   Seats       — physical seat inventory (row A-E, columns 1-8)
#   Customers   — registered users who can make bookings
#   Bookings    — the reservation linking Customer + Showtime + Seat
#
# Entity-Relationship summary:
#   Movies  ──< Showtimes >──< Bookings >──< Seats
#                                  │
#                               Customers
#
# All tables use AUTOINCREMENT primary keys. Foreign keys are declared
# inline using REFERENCES syntax and enforced by the PRAGMA above.
# ==============================================================================

def create_schema() -> None:
    """
    Execute all CREATE TABLE statements.
    Using IF NOT EXISTS makes this idempotent — safe to call multiple times
    without raising errors or overwriting existing data.
    """
    get_db().executescript("""

        -- ── TABLE: Movies ────────────────────────────────────────────────────
        -- Stores the film catalogue. One movie can have many showtimes.
        CREATE TABLE IF NOT EXISTS Movies (
            movie_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT    NOT NULL,
            genre       TEXT    NOT NULL,
            rating      TEXT    NOT NULL DEFAULT 'PG-13',   -- e.g. 'G','PG','R'
            duration_m  INTEGER NOT NULL                    -- runtime in minutes
        );

        -- ── TABLE: Showtimes ─────────────────────────────────────────────────
        -- A specific screening: which movie, when, in which hall, at what price.
        -- FK → Movies ensures we cannot schedule a non-existent film.
        CREATE TABLE IF NOT EXISTS Showtimes (
            showtime_id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id    INTEGER NOT NULL REFERENCES Movies(movie_id),
            show_date   TEXT    NOT NULL,           -- stored as 'YYYY-MM-DD'
            show_time   TEXT    NOT NULL,           -- stored as 'HH:MM'
            hall        TEXT    NOT NULL,           -- e.g. 'IMAX Hall 1'
            price_usd   REAL    NOT NULL DEFAULT 12.50
        );

        -- ── TABLE: Seats ─────────────────────────────────────────────────────
        -- Physical seating inventory. Each seat is identified by its
        -- row letter (A-E) and column number (1-8). A UNIQUE constraint
        -- prevents duplicate (row, number) combinations at the DB level.
        CREATE TABLE IF NOT EXISTS Seats (
            seat_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            row_letter  TEXT    NOT NULL,           -- 'A', 'B', 'C', 'D', 'E'
            seat_number INTEGER NOT NULL,           -- 1 through 8
            seat_type   TEXT    NOT NULL DEFAULT 'Standard',  -- 'Standard','Premium'
            UNIQUE(row_letter, seat_number)         -- no duplicate physical seats
        );

        -- ── TABLE: Customers ─────────────────────────────────────────────────
        -- Registered cinema members. Email UNIQUE constraint prevents duplicate
        -- accounts. Phone is optional (nullable).
        CREATE TABLE IF NOT EXISTS Customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name   TEXT    NOT NULL,
            email       TEXT    NOT NULL UNIQUE,
            phone       TEXT                        -- nullable
        );

        -- ── TABLE: Bookings ──────────────────────────────────────────────────
        -- The central reservation table. Each row represents one seat reserved
        -- by one customer for one showtime.
        -- The BEFORE INSERT trigger (see Section 4) enforces that no two
        -- bookings share the same (showtime_id, seat_id) combination.
        CREATE TABLE IF NOT EXISTS Bookings (
            booking_id  INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL REFERENCES Customers(customer_id),
            showtime_id INTEGER NOT NULL REFERENCES Showtimes(showtime_id),
            seat_id     INTEGER NOT NULL REFERENCES Seats(seat_id),
            booked_at   TEXT    DEFAULT (datetime('now', 'localtime'))
        );

    """)
    get_db().commit()
    print("[DB] Schema created (5 tables).")


# ==============================================================================
# SECTION 4 — SQL TRIGGER (Duplicate Booking Prevention)
#
# A TRIGGER is a stored database rule that fires automatically in response
# to a specific SQL event — in this case, BEFORE every INSERT on Bookings.
#
# How it works:
#   1. A user attempts to book seat #5 for showtime #2.
#   2. SQLite prepares the INSERT but fires the trigger FIRST.
#   3. The trigger's WHERE clause checks: does (showtime_id=2, seat_id=5)
#      already exist in Bookings?
#   4. If YES  → RAISE(ABORT, '...') cancels the INSERT immediately.
#               SQLite rolls back any pending changes in the transaction.
#               Python receives the error message as an OperationalError.
#   5. If NO   → trigger exits normally, INSERT proceeds.
#
# Why use a trigger instead of only Python validation?
#   • The trigger works at the DATABASE layer — it protects data integrity
#     even if someone bypasses the GUI and inserts directly via SQL.
#   • It demonstrates a key academic database concept.
#   • It makes the book_ticket() function's ROLLBACK path testable.
# ==============================================================================

def create_trigger() -> None:
    """
    Drop and recreate the BEFORE INSERT trigger on Bookings.
    Dropping first (IF EXISTS) ensures we always have the latest version
    of the trigger logic even if the schema already existed.
    """
    get_db().executescript("""

        -- Remove any stale version of this trigger before recreating
        DROP TRIGGER IF EXISTS trg_prevent_duplicate_booking;

        -- ── TRIGGER: trg_prevent_duplicate_booking ───────────────────────────
        -- Fires BEFORE every INSERT on the Bookings table.
        -- NEW.showtime_id and NEW.seat_id refer to the values being inserted.
        CREATE TRIGGER trg_prevent_duplicate_booking
        BEFORE INSERT ON Bookings
        FOR EACH ROW
        BEGIN
            -- Check if this (showtime, seat) combination is already reserved.
            -- If the sub-select returns ANY row, RAISE aborts the operation.
            SELECT RAISE(
                ABORT,
                'ERR_SEAT_TAKEN: This seat is already reserved for the selected showtime!'
            )
            WHERE EXISTS (
                SELECT 1
                FROM   Bookings
                WHERE  showtime_id = NEW.showtime_id   -- same screening
                  AND  seat_id     = NEW.seat_id        -- same physical seat
            );
        END;

    """)
    get_db().commit()
    print("[DB] Trigger 'trg_prevent_duplicate_booking' created.")


# ==============================================================================
# SECTION 5 — SEED DATA (Realistic Dummy Data for Immediate Testing)
#
# We pre-populate the database with enough data to make the application
# fully demonstrable the instant it launches:
#   •  4 movies across different genres
#   •  8 showtimes (2 per movie, different halls and prices)
#   •  40 physical seats (5 rows × 8 cols)
#   •  5 registered customers
#   •  12 pre-existing bookings on Showtime 1 so the grid looks realistic
#
# The 12 pre-booked seats are scattered deliberately so the grid has
# a natural, human-looking mix of available and taken seats.
# ==============================================================================

def seed_data() -> None:
    """
    Insert all dummy data using parameterised queries (? placeholders).
    Parameterised queries prevent SQL injection and handle escaping
    automatically — always the correct approach for production code.
    """
    cur = get_db().cursor()

    # --------------------------------------------------------------------------
    # 5a. MOVIES — 4 titles representing different genres and runtimes
    # --------------------------------------------------------------------------
    cur.executemany(
        "INSERT INTO Movies (title, genre, rating, duration_m) VALUES (?,?,?,?);",
        [
            ("Dune: Part Two",            "Sci-Fi",   "PG-13", 166),
            ("Oppenheimer",               "Drama",    "R",     180),
            ("Guardians of the Galaxy 3", "Action",   "PG-13", 150),
            ("The Batman",                "Thriller", "PG-13", 176),
        ]
    )

    # --------------------------------------------------------------------------
    # 5b. SHOWTIMES — 2 per movie, mixing IMAX and standard halls
    # --------------------------------------------------------------------------
    cur.executemany(
        "INSERT INTO Showtimes (movie_id, show_date, show_time, hall, price_usd)"
        " VALUES (?,?,?,?,?);",
        [
            (1, "2026-05-10", "14:00", "IMAX Hall 1",  18.00),   # showtime_id = 1
            (1, "2026-05-10", "19:30", "Hall 2",        14.00),   # showtime_id = 2
            (2, "2026-05-11", "15:00", "Hall 3",        14.00),   # showtime_id = 3
            (2, "2026-05-11", "20:00", "Hall 2",        14.00),   # showtime_id = 4
            (3, "2026-05-12", "13:00", "IMAX Hall 1",  18.00),   # showtime_id = 5
            (3, "2026-05-12", "18:00", "Hall 3",        14.00),   # showtime_id = 6
            (4, "2026-05-13", "16:30", "Hall 2",        14.00),   # showtime_id = 7
            (4, "2026-05-13", "21:00", "IMAX Hall 1",  18.00),   # showtime_id = 8
        ]
    )

    # --------------------------------------------------------------------------
    # 5c. SEATS — 5 rows × 8 columns = 40 physical seats
    # Rows A and E are Premium (better position), B/C/D are Standard.
    # seat_id is assigned sequentially: A1=1, A2=2, … A8=8, B1=9, … E8=40
    # --------------------------------------------------------------------------
    row_type_map = {
        "A": "Premium",     # row closest to screen — premium experience
        "B": "Standard",
        "C": "Standard",
        "D": "Standard",
        "E": "Premium",     # back row recliners — premium experience
    }
    seats_to_insert = []
    for row_ltr in DS.ROW_LABELS:
        for col_num in range(1, DS.COLS + 1):
            seats_to_insert.append((row_ltr, col_num, row_type_map[row_ltr]))

    cur.executemany(
        "INSERT INTO Seats (row_letter, seat_number, seat_type) VALUES (?,?,?);",
        seats_to_insert
    )

    # --------------------------------------------------------------------------
    # 5d. CUSTOMERS — 5 registered members
    # --------------------------------------------------------------------------
    cur.executemany(
        "INSERT INTO Customers (full_name, email, phone) VALUES (?,?,?);",
        [
            ("Alice Johnson",  "alice@cinemax.com",  "+1-555-0101"),  # id = 1
            ("Bob Smith",      "bob@cinemax.com",    "+1-555-0102"),  # id = 2
            ("Carol White",    "carol@cinemax.com",  "+1-555-0103"),  # id = 3
            ("David Brown",    "david@cinemax.com",  "+1-555-0104"),  # id = 4
            ("Eva Martinez",   "eva@cinemax.com",    "+1-555-0105"),  # id = 5
        ]
    )

    # --------------------------------------------------------------------------
    # 5e. PRE-EXISTING BOOKINGS — 12 seats booked on Showtime 1
    # This makes the IMAX showing of "Dune: Part Two" look realistically
    # popular. The scattered pattern avoids an obviously artificial layout.
    # Seat IDs map to: A1=1, A2=2, A8=8, B3=11, B4=12, C1=17, C3=19,
    #                  C5=21, D2=26, D6=30, E1=33, E8=40
    # --------------------------------------------------------------------------
    cur.executemany(
        "INSERT INTO Bookings (customer_id, showtime_id, seat_id) VALUES (?,?,?);",
        [
            (1, 1,  1),   # Alice  → A1  (Premium)
            (2, 1,  2),   # Bob    → A2  (Premium)
            (1, 1,  8),   # Alice  → A8  (Premium)
            (3, 1, 11),   # Carol  → B3  (Standard)
            (4, 1, 12),   # David  → B4  (Standard)
            (5, 1, 17),   # Eva    → C1  (Standard)
            (2, 1, 19),   # Bob    → C3  (Standard)
            (1, 1, 21),   # Alice  → C5  (Standard)
            (3, 1, 26),   # Carol  → D2  (Standard)
            (4, 1, 30),   # David  → D6  (Standard)
            (5, 1, 33),   # Eva    → E1  (Premium)
            (2, 1, 40),   # Bob    → E8  (Premium)
        ]
    )

    get_db().commit()
    print("[DB] Seed data inserted (4 movies, 8 showtimes, 40 seats, 5 customers,"
          " 12 pre-bookings).")


def initialise_database() -> None:
    """
    Master bootstrap function called once at application startup.
    Runs schema creation, trigger installation, and data seeding in order.
    """
    print("[DB] Initialising database …")
    create_schema()
    create_trigger()
    seed_data()
    print("[DB] Database ready.\n")


# ==============================================================================
# SECTION 6 — SQL QUERY FUNCTIONS (Data Access Layer)
#
# Each function encapsulates one specific database query. Keeping queries
# in named functions (rather than scattered inline) follows the principle
# of separation of concerns and makes the code easy to test individually.
# ==============================================================================

def query_all_showtimes() -> list:
    """
    Retrieve all showtimes joined with their movie information.
    Used to populate the showtime selector combobox in the GUI.

    Returns a list of sqlite3.Row objects; each row exposes:
      showtime_id, title, rating, show_date, show_time, hall, price_usd, label
    """
    cur = get_db().cursor()
    cur.execute("""
        SELECT
            st.showtime_id,
            m.title,
            m.rating,
            st.show_date,
            st.show_time,
            st.hall,
            st.price_usd,
            -- 'label' is the human-readable string shown in the combobox
            (m.title || '   ·   ' || st.show_date
             || '  ' || st.show_time || '   ·   ' || st.hall) AS label
        FROM  Showtimes st
        JOIN  Movies    m  ON m.movie_id = st.movie_id
        ORDER BY st.show_date, st.show_time;
    """)
    return cur.fetchall()


def query_booked_seat_ids(showtime_id: int) -> set:
    """
    Return the set of seat_ids already booked for a specific showtime.

    This is a simple direct query — fast O(1) lookup per showtime.
    The result is stored in self._booked_ids and used by _refresh_seat_colors()
    to decide the visual state of each seat button.
    """
    cur = get_db().cursor()
    cur.execute(
        "SELECT seat_id FROM Bookings WHERE showtime_id = ?;",
        (showtime_id,)
    )
    return {row["seat_id"] for row in cur.fetchall()}


def query_all_seats_ordered() -> list:
    """
    Return all 40 seats ordered by row then column.
    This query is run ONCE at startup; the seat grid geometry never changes.
    The result list is stored in self._all_seats and iterated to build buttons.
    """
    cur = get_db().cursor()
    cur.execute("""
        SELECT
            seat_id,
            row_letter,
            seat_number,
            seat_type,
            (row_letter || seat_number) AS label    -- e.g. 'A3', 'D7'
        FROM  Seats
        ORDER BY row_letter, seat_number;
    """)
    return cur.fetchall()


def query_available_seats(showtime_id: int) -> list:
    """
    Find all seats NOT yet booked for a specific showtime.

    SQL Pattern — LEFT JOIN with NULL check:
    ─────────────────────────────────────────
    We start with the full Seats table (left side) and LEFT JOIN to the
    subset of Bookings that match this showtime (right side).

    A LEFT JOIN keeps ALL rows from the left table. For seats that have no
    matching booking, the right-side columns are NULL. The WHERE clause
    filters to only those NULL rows — i.e., the available seats.

    This is semantically equivalent to a WHERE NOT IN sub-query, but the
    LEFT JOIN approach is typically more performant on larger datasets and
    is considered the professional standard pattern.

        Seats (left)    LEFT JOIN    Bookings WHERE showtime_id=X (right)
        ─────────────────────────────────────────────────────────────────
        A1  seat_id=1   →  booking found   → b.seat_id = 1   (BOOKED)
        A3  seat_id=3   →  no booking      → b.seat_id = NULL (AVAILABLE ✓)
    """
    cur = get_db().cursor()
    cur.execute("""
        SELECT
            s.seat_id,
            s.row_letter,
            s.seat_number,
            s.seat_type,
            (s.row_letter || s.seat_number) AS label
        FROM  Seats    s
        LEFT JOIN Bookings b
               ON  b.seat_id     = s.seat_id
               AND b.showtime_id = ?           -- restrict to THIS showtime only
        WHERE  b.seat_id IS NULL               -- NULL means no booking found
        ORDER  BY s.row_letter, s.seat_number;
    """, (showtime_id,))
    return cur.fetchall()


def query_recent_bookings(limit: int = 20) -> list:
    """
    Retrieve the most recent bookings across all showtimes for the log panel.
    Uses a multi-table JOIN to flatten the normalised data into readable rows.
    """
    cur = get_db().cursor()
    cur.execute("""
        SELECT
            b.booking_id,
            c.full_name,
            m.title                                AS movie,
            st.show_date || '  ' || st.show_time  AS slot,
            (s.row_letter || s.seat_number)        AS seat,
            s.seat_type,
            b.booked_at
        FROM  Bookings  b
        JOIN  Customers c  ON c.customer_id  = b.customer_id
        JOIN  Showtimes st ON st.showtime_id = b.showtime_id
        JOIN  Movies    m  ON m.movie_id     = st.movie_id
        JOIN  Seats     s  ON s.seat_id      = b.seat_id
        ORDER BY b.booking_id DESC
        LIMIT ?;
    """, (limit,))
    return cur.fetchall()


def query_all_customers() -> list:
    """Return all customers for the quick-pick ID buttons."""
    cur = get_db().cursor()
    cur.execute(
        "SELECT customer_id, full_name FROM Customers ORDER BY customer_id;"
    )
    return cur.fetchall()


# ==============================================================================
# SECTION 7 — BOOKING TRANSACTION (Simulated Stored Procedure)
#
# This function simulates what a database stored procedure achieves —
# a self-contained, transactional unit of work that either fully succeeds
# or leaves the database completely unchanged.
#
# Transaction flow:
# ─────────────────────────────────────────────────────────────────────────────
#
#   [START]
#     │
#     ▼
#   Validate IDs exist (Python-level pre-check)
#     │
#     ├─ fails → return error immediately (no transaction opened)
#     │
#     ▼
#   BEGIN transaction  ──── (locks DB state as a consistent snapshot)
#     │
#     ▼
#   INSERT INTO Bookings ...
#     │
#     ├─ Trigger fires ──── (BEFORE INSERT on Bookings)
#     │     │
#     │     ├─ seat already taken → RAISE(ABORT) ──→ OperationalError
#     │     │                                             │
#     │     │                                           ROLLBACK  → return error
#     │     │
#     │     └─ seat free → trigger exits normally
#     │
#     ▼
#   COMMIT  ──── (makes the INSERT permanent)
#     │
#     ▼
#   return success
# ==============================================================================

def book_ticket(customer_id: int, showtime_id: int, seat_id: int) -> dict:
    """
    Attempt to reserve a seat for a customer at a specific showtime.

    Parameters:
        customer_id  : must exist in Customers table
        showtime_id  : must exist in Showtimes table
        seat_id      : must exist in Seats table

    Returns:
        dict with keys:
            'success'    : bool
            'message'    : str  — human-readable result or error description
            'error_code' : str | None — machine-readable error tag
    """
    conn = get_db()
    cur  = conn.cursor()

    # ── Step 1: Pre-flight validation (Python layer) ──────────────────────────
    # We validate before opening a transaction to avoid holding a lock
    # while doing unnecessary work.

    cur.execute("SELECT 1 FROM Customers WHERE customer_id = ?;", (customer_id,))
    if not cur.fetchone():
        return {
            "success":    False,
            "message":    f"Customer ID {customer_id} does not exist in the system.\n"
                          f"Valid IDs are 1 (Alice), 2 (Bob), 3 (Carol), 4 (David), 5 (Eva).",
            "error_code": "ERR_NO_CUSTOMER",
        }

    cur.execute("SELECT 1 FROM Showtimes WHERE showtime_id = ?;", (showtime_id,))
    if not cur.fetchone():
        return {
            "success":    False,
            "message":    f"Showtime ID {showtime_id} does not exist.",
            "error_code": "ERR_NO_SHOWTIME",
        }

    cur.execute(
        "SELECT row_letter, seat_number, seat_type FROM Seats WHERE seat_id = ?;",
        (seat_id,)
    )
    seat_row = cur.fetchone()
    if not seat_row:
        return {
            "success":    False,
            "message":    f"Seat ID {seat_id} does not exist.",
            "error_code": "ERR_NO_SEAT",
        }

    seat_label = f"{seat_row['row_letter']}{seat_row['seat_number']}"

    # ── Step 2–5: Transactional INSERT ───────────────────────────────────────
    try:
        # Step 2: Begin an explicit transaction.
        # In Python's sqlite3 module, this disables autocommit for the
        # statements that follow, grouping them into one atomic operation.
        conn.execute("BEGIN;")

        # Step 3: Attempt the INSERT.
        # This is where the SQL trigger fires. If the seat is already taken,
        # RAISE(ABORT) throws an OperationalError before the row is written.
        cur.execute(
            "INSERT INTO Bookings (customer_id, showtime_id, seat_id)"
            " VALUES (?, ?, ?);",
            (customer_id, showtime_id, seat_id)
        )

        # Step 4: Commit — makes the new booking permanent in the database.
        conn.execute("COMMIT;")

        # Step 5: Return a rich success payload for the GUI to display.
        return {
            "success":    True,
            "message":    (
                f"Your booking is confirmed!\n\n"
                f"  Seat      :  {seat_label}  ({seat_row['seat_type']})\n"
                f"  Customer  :  ID {customer_id}\n"
                f"  Showtime  :  ID {showtime_id}\n\n"
                f"Enjoy the show!  🎬"
            ),
            "error_code": None,
            "seat_label": seat_label,
        }

    except (sqlite3.OperationalError, sqlite3.IntegrityError) as exc:
        # The trigger or a constraint raised an error.
        # ROLLBACK ensures the database is exactly as it was before BEGIN.
        conn.execute("ROLLBACK;")

        raw_message = str(exc)

        if "ERR_SEAT_TAKEN" in raw_message:
            # This is the trigger's specific error — seat is double-booked.
            return {
                "success":    False,
                "message":    (
                    f"Seat  {seat_label}  is already reserved for this showtime.\n\n"
                    f"The booking was rejected by the database trigger.\n"
                    f"Please choose a different seat."
                ),
                "error_code": "ERR_SEAT_TAKEN",
            }

        # Any other database-level error (constraint, schema mismatch, etc.)
        return {
            "success":    False,
            "message":    f"A database error occurred:\n{raw_message}",
            "error_code": "ERR_DATABASE",
        }

    except Exception as exc:
        # Catch-all safety net — ROLLBACK regardless of error type.
        conn.execute("ROLLBACK;")
        return {
            "success":    False,
            "message":    f"An unexpected error occurred:\n{exc}",
            "error_code": "ERR_UNKNOWN",
        }


# ==============================================================================
# SECTION 8 — REUSABLE GUI WIDGET FACTORY
#
# Rather than repeating widget configuration code (bg, fg, font, relief, etc.)
# throughout the application, we define a small set of factory functions.
# Each factory creates a pre-styled widget that matches the design system.
#
# Benefits:
#   •  Consistency  — all labels of the same "role" look identical
#   •  Maintainability — one place to change the styling for all instances
#   •  Readability — the GUI-building code becomes declarative, not imperative
# ==============================================================================

def make_frame(parent, bg=DS.BG_BASE, **kw) -> tk.Frame:
    """Create a flat, borderless Frame with the design-system background."""
    return tk.Frame(parent, bg=bg, relief="flat", borderwidth=0, **kw)


def make_label(parent, text="", role="body", bg=None, **kw) -> tk.Label:
    """
    Create a Label pre-styled for a given text role.

    role options:
        'title'   — large bold section heading
        'body'    — standard readable text
        'muted'   — secondary / placeholder text
        'gold'    — gold accent text (for headings and selected seat)
        'teal'    — teal accent text
        'small'   — small caption text
        'badge'   — tiny, bold badge text
    """
    role_styles = {
        "title":  {"font": DS.F_SECTION,   "fg": DS.GOLD},
        "body":   {"font": DS.F_BODY,      "fg": DS.TEXT_PRIMARY},
        "muted":  {"font": DS.F_SMALL,     "fg": DS.TEXT_MUTED},
        "gold":   {"font": DS.F_BODY_BOLD, "fg": DS.GOLD},
        "teal":   {"font": DS.F_BODY_BOLD, "fg": DS.TEAL},
        "small":  {"font": DS.F_SMALL,     "fg": DS.TEXT_SECONDARY},
        "badge":  {"font": DS.F_BADGE,     "fg": DS.TEXT_PRIMARY},
    }
    style = role_styles.get(role, role_styles["body"])
    resolved_bg = bg if bg is not None else DS.BG_BASE
    return tk.Label(
        parent, text=text,
        font=style["font"], fg=style["fg"],
        bg=resolved_bg,
        relief="flat", borderwidth=0,
        **kw
    )


def make_divider(parent, bg=DS.BG_BASE) -> tk.Frame:
    """
    A 1-pixel-tall horizontal rule using the divider colour.
    Provides visual separation between sections without using box borders.
    """
    outer = make_frame(parent, bg=bg)
    tk.Frame(outer, bg=DS.BG_DIVIDER, height=1).pack(fill="x", pady=(0, 0))
    return outer


def make_section_header(parent, text: str, bg=DS.BG_BASE) -> tk.Frame:
    """
    Renders a labelled section header:
       ─── SECTION TITLE ───────────────────────────

    The title is rendered in GOLD uppercase. A gold 1px rule runs below it.
    Returns the container frame so the caller can pack it.
    """
    frame = make_frame(parent, bg=bg)

    # Gold label
    tk.Label(
        frame, text=text.upper(),
        font=DS.F_SECTION, fg=DS.GOLD,
        bg=bg, anchor="w"
    ).pack(anchor="w", pady=(0, 4))

    # Gold underline
    tk.Frame(frame, bg=DS.GOLD, height=1).pack(fill="x")

    return frame


def make_badge(parent, text: str, bg: str, fg: str) -> tk.Label:
    """
    A small pill-shaped coloured badge (implemented as a padded Label).
    Used in the movie detail chip for Rating, Hall, and Price.
    """
    return tk.Label(
        parent, text=f"  {text}  ",
        font=DS.F_BADGE, fg=fg, bg=bg,
        padx=DS.PAD_XS, pady=DS.PAD_XS,
        relief="flat", borderwidth=0
    )


# ==============================================================================
# SECTION 9 — MAIN APPLICATION CLASS
#
# CinemaApp is the root Tk window and the single controller for the entire
# application. It owns all state and wires together the database layer
# (Sections 2-7) with the GUI layer (Sections 8-12).
#
# Responsibilities:
#   •  Window configuration and centering
#   •  Delegating to _build_*() methods for layout construction
#   •  Maintaining application state (selected seat, booked IDs, etc.)
#   •  Handling all user interaction events (_on_*() methods)
#   •  Orchestrating database refresh cycles after state changes
# ==============================================================================

class CinemaApp(tk.Tk):
    """
    Root application window.

    Layout Overview (left panel | right panel):
    ╔══════════════════════════════════════════════════════════╗
    ║  HEADER  — logo, title, author tag                      ║
    ╠═══════════════════╦══════════════════════════════════════╣
    ║  LEFT PANEL       ║  RIGHT PANEL                        ║
    ║  • Showtime combo ║  • Cinema screen (Canvas)           ║
    ║  • Movie chip     ║  • Seat grid (5 rows × 8 cols)      ║
    ║  • Selected seat  ║  • Availability counter             ║
    ║  • Customer input ║  • Colour legend                    ║
    ║  • Book button    ║                                     ║
    ║  • Status bar     ║                                     ║
    ║  • Bookings log   ║                                     ║
    ╚═══════════════════╩══════════════════════════════════════╝
    """

    def __init__(self):
        super().__init__()

        # ── Window configuration ──────────────────────────────────────────────
        self.title("CinemaPX  ·  Professional Booking System")
        self.configure(bg=DS.BG_BASE)
        self.resizable(False, False)

        # ── Application state ─────────────────────────────────────────────────
        # All state is stored on self so every method can access it.

        # Full showtime data from DB; populated once in _load_showtime_data()
        self._showtimes:     list = []
        # Maps the combobox label string → sqlite3.Row for that showtime
        self._showtime_map:  dict = {}
        # All 40 physical seats (static — fetched once at startup)
        self._all_seats:     list = []
        # Set of seat_ids booked for the CURRENTLY SELECTED showtime
        self._booked_ids:    set  = set()
        # (seat_id, label) tuple of the seat the user has clicked, or None
        self._selected_seat: tuple | None = None
        # Dict mapping seat_id → tk.Button (built once, recoloured dynamically)
        self._seat_buttons:  dict = {}

        # ── Build the interface ───────────────────────────────────────────────
        self._configure_ttk_styles()
        self._load_showtime_data()
        self._build_header()
        self._build_body()
        self._center_window(DS.WIN_W, DS.WIN_H)

        # ── Load first showtime ───────────────────────────────────────────────
        if self._showtimes:
            self._showtime_var.set(self._showtimes[0]["label"])
            self._on_showtime_changed()

    # ==========================================================================
    # SECTION 10 — TTK STYLE CONFIGURATION
    #
    # Tkinter's ttk (themed Tk) widgets have their own styling engine that
    # is separate from standard tk widget options. We must use ttk.Style
    # to override the default appearance of ttk.Combobox and ttk.Scrollbar.
    #
    # The "clam" theme is the most customisable built-in theme — it exposes
    # the most style elements for overriding.
    # ==========================================================================

    def _configure_ttk_styles(self) -> None:
        """
        Override all ttk widget defaults to match the design system.
        This is the primary mechanism for removing the "90s Tk" look
        from ttk-based widgets like Combobox and Scrollbar.
        """
        style = ttk.Style(self)
        style.theme_use("clam")

        # ── Combobox ──────────────────────────────────────────────────────────
        # The Combobox has multiple sub-elements; we style the field and arrow.
        style.configure(
            "Cinema.TCombobox",
            fieldbackground  = DS.BG_INPUT,
            background       = DS.BG_INPUT,
            foreground       = DS.TEXT_PRIMARY,
            selectbackground = DS.BG_INPUT,        # no highlight in readonly mode
            selectforeground = DS.TEXT_PRIMARY,
            arrowcolor       = DS.TEAL,
            bordercolor      = DS.BG_DIVIDER,
            lightcolor       = DS.BG_INPUT,
            darkcolor        = DS.BG_INPUT,
            insertcolor      = DS.TEAL,
            padding          = (DS.PAD_MD, DS.PAD_SM),
            font             = DS.F_BODY,
        )
        # Map overrides different states (focus, readonly, hover)
        style.map(
            "Cinema.TCombobox",
            fieldbackground  = [("readonly", DS.BG_INPUT),
                                ("focus",    DS.BG_INPUT)],
            selectbackground = [("readonly", DS.BG_INPUT)],
            selectforeground = [("readonly", DS.TEXT_PRIMARY)],
            bordercolor      = [("focus",    DS.TEAL)],
            arrowcolor       = [("hover",    DS.GOLD)],
        )

        # ── Vertical Scrollbar ────────────────────────────────────────────────
        style.configure(
            "Cinema.Vertical.TScrollbar",
            background    = DS.BG_DIVIDER,      # thumb colour
            troughcolor   = DS.BG_SURFACE,      # track colour
            bordercolor   = DS.BG_SURFACE,
            arrowcolor    = DS.TEXT_MUTED,
            gripcount     = 0,                  # no grip dots on thumb
            relief        = "flat",
        )
        style.map(
            "Cinema.Vertical.TScrollbar",
            background = [("active",  DS.TEAL),
                          ("pressed", DS.TEAL_HOVER)],
        )

    # ==========================================================================
    # SECTION 11 — DATA LOADING
    # ==========================================================================

    def _load_showtime_data(self) -> None:
        """
        Fetch all showtimes from the DB and build the label→row lookup map.
        Called once at startup before any widgets are created.
        """
        self._showtimes  = query_all_showtimes()
        self._all_seats  = query_all_seats_ordered()
        self._showtime_map = {row["label"]: row for row in self._showtimes}

    # ==========================================================================
    # SECTION 12 — HEADER CONSTRUCTION
    #
    # The header is a full-width banner at the top of the window.
    # It contains the application logo, name, and the author tag.
    # A gold 2px border line at the bottom gives it a premium feel.
    # ==========================================================================

    def _build_header(self) -> None:
        """Construct and pack the top header banner."""

        # Outer header frame — slightly lighter than the base background
        header = make_frame(self, bg=DS.BG_SURFACE)
        header.pack(fill="x", side="top")

        # Inner padding container
        inner = make_frame(header, bg=DS.BG_SURFACE)
        inner.pack(fill="x", padx=DS.PAD_LG, pady=DS.PAD_MD)

        # ── Left side: logo + app name ─────────────────────────────────────
        left_block = make_frame(inner, bg=DS.BG_SURFACE)
        left_block.pack(side="left")

        # Film reel icon + app name on the same row
        tk.Label(
            left_block, text="🎬",
            font=(DS.F_APP_TITLE[0], 20),
            bg=DS.BG_SURFACE, fg=DS.GOLD
        ).pack(side="left", padx=(0, DS.PAD_SM))

        tk.Label(
            left_block, text="CinemaPX",
            font=DS.F_APP_TITLE,
            bg=DS.BG_SURFACE, fg=DS.TEXT_PRIMARY
        ).pack(side="left")

        # Thin vertical separator
        tk.Frame(left_block, bg=DS.BG_DIVIDER, width=1,
                 height=22).pack(side="left", padx=DS.PAD_MD)

        tk.Label(
            left_block, text="PROFESSIONAL BOOKING SYSTEM",
            font=(DS.F_APP_TITLE[0], 9, "bold"),
            bg=DS.BG_SURFACE, fg=DS.TEXT_MUTED
        ).pack(side="left", pady=(4, 0))

        # ── Right side: author/info tag ────────────────────────────────────
        right_block = make_frame(inner, bg=DS.BG_SURFACE)
        right_block.pack(side="right")

        tk.Label(
            right_block,
            text="Project Author: Avatar   ·   Python sqlite3 + tkinter",
            font=DS.F_SMALL, fg=DS.TEXT_MUTED, bg=DS.BG_SURFACE
        ).pack(anchor="e")

        tk.Label(
            right_block,
            text="Schema  ·  Trigger  ·  Transactions  ·  LEFT JOIN Query",
            font=DS.F_SMALL, fg=DS.TEXT_MUTED, bg=DS.BG_SURFACE
        ).pack(anchor="e")

        # ── Gold accent border at the very bottom of the header ────────────
        tk.Frame(self, bg=DS.GOLD, height=2).pack(fill="x", side="top")

    # ==========================================================================
    # SECTION 13 — BODY LAYOUT (Two-Column Split)
    #
    # The body is divided into two columns with a 1px divider between them:
    #   Left  (fixed 330px wide) — all controls, inputs, booking log
    #   Right (fills remaining)  — visual seat map
    # ==========================================================================

    def _build_body(self) -> None:
        """Create the two-column body container and delegate construction."""
        body = make_frame(self, bg=DS.BG_BASE)
        body.pack(fill="both", expand=True)

        # Left panel — fixed width, uses grid for expandable log section
        left_panel = make_frame(body, bg=DS.BG_BASE, width=340)
        left_panel.pack(side="left", fill="y")
        left_panel.pack_propagate(False)  # enforce fixed width

        # Vertical divider
        tk.Frame(body, bg=DS.BG_DIVIDER, width=1).pack(side="left", fill="y")

        # Right panel — fills all remaining space
        right_panel = make_frame(body, bg=DS.BG_SURFACE)
        right_panel.pack(side="left", fill="both", expand=True)

        self._build_left_panel(left_panel)
        self._build_right_panel(right_panel)

    # ==========================================================================
    # SECTION 14 — LEFT PANEL CONSTRUCTION
    #
    # The left panel uses a two-phase grid layout:
    #   • Rows 0-N : fixed-height sections (showtime, chip, seat, customer, button)
    #   • Row N+1  : expandable bookings log (weight=1 makes it grow/shrink)
    #
    # Using grid (rather than pack) in the left panel is deliberate — it lets
    # us assign row_configure(weight=1) to the log row so it absorbs all
    # remaining vertical space, preventing the clipping bug described in the
    # requirements.
    # ==========================================================================

    def _build_left_panel(self, parent: tk.Frame) -> None:
        """
        Construct the entire left control panel using grid geometry management.
        The log section (last row) is given weight=1 so it expands to fill
        all remaining vertical space — this is the fix for the clipping issue.
        """
        # Configure the parent to use grid and let row 6 (the log) expand
        parent.grid_columnconfigure(0, weight=1)  # single column, full width
        parent.grid_rowconfigure(6, weight=1)      # log row expands vertically

        # ── Row 0: Showtime Selector ──────────────────────────────────────────
        section_0 = make_frame(parent, bg=DS.BG_BASE)
        section_0.grid(row=0, column=0, sticky="ew",
                       padx=DS.PAD_LG, pady=(DS.PAD_LG, DS.PAD_SM))

        make_section_header(section_0, "① Select Showtime",
                            bg=DS.BG_BASE).pack(fill="x", pady=(0, DS.PAD_SM))

        # Showtime variable — bound to the Combobox widget
        self._showtime_var = tk.StringVar()
        showtime_labels    = [row["label"] for row in self._showtimes]

        self._combo = ttk.Combobox(
            section_0,
            textvariable = self._showtime_var,
            values       = showtime_labels,
            state        = "readonly",               # no free-form typing
            style        = "Cinema.TCombobox",
            font         = DS.F_BODY,
        )
        self._combo.pack(fill="x", ipady=4)
        self._combo.bind("<<ComboboxSelected>>",
                         lambda _: self._on_showtime_changed())

        # ── Row 1: Movie Detail Chip ──────────────────────────────────────────
        # A raised card displaying movie metadata (title, rating, hall, price)
        section_1 = make_frame(parent, bg=DS.BG_BASE)
        section_1.grid(row=1, column=0, sticky="ew",
                       padx=DS.PAD_LG, pady=(0, DS.PAD_SM))

        chip = make_frame(section_1, bg=DS.BG_CARD)
        chip.pack(fill="x")

        # Movie title inside the chip
        self._lbl_movie_title = tk.Label(
            chip, text="—",
            font=DS.F_MOVIE_NAME, fg=DS.TEXT_PRIMARY,
            bg=DS.BG_CARD, anchor="w",
            wraplength=280, justify="left"
        )
        self._lbl_movie_title.pack(anchor="w", padx=DS.PAD_MD,
                                   pady=(DS.PAD_MD, DS.PAD_SM))

        # Badge row
        badge_row = make_frame(chip, bg=DS.BG_CARD)
        badge_row.pack(anchor="w", padx=DS.PAD_MD, pady=(0, DS.PAD_MD))

        self._badge_rating = make_badge(badge_row, "PG-13",
                                        DS.WARNING,      DS.TEXT_ON_GOLD)
        self._badge_rating.pack(side="left", padx=(0, DS.PAD_SM))

        self._badge_hall   = make_badge(badge_row, "Hall",
                                        DS.TEAL_DIM,     DS.TEAL)
        self._badge_hall.pack(side="left", padx=(0, DS.PAD_SM))

        self._badge_price  = make_badge(badge_row, "$0.00",
                                        DS.SUCCESS_DIM,  DS.SUCCESS)
        self._badge_price.pack(side="left")

        # ── Row 2: Selected Seat Display ──────────────────────────────────────
        section_2 = make_frame(parent, bg=DS.BG_BASE)
        section_2.grid(row=2, column=0, sticky="ew",
                       padx=DS.PAD_LG, pady=(0, DS.PAD_SM))

        make_section_header(section_2, "② Selected Seat",
                            bg=DS.BG_BASE).pack(fill="x", pady=(0, DS.PAD_SM))

        # Large bold seat label (e.g. "C4") that updates on seat click
        self._lbl_selected_seat = tk.Label(
            section_2, text="—",
            font=DS.F_SELECTED, fg=DS.TEXT_MUTED,
            bg=DS.BG_BASE, anchor="w"
        )
        self._lbl_selected_seat.pack(anchor="w")

        # Subtitle showing seat type and position
        self._lbl_seat_meta = make_label(
            section_2,
            text="Click a green seat on the map  →",
            role="muted", bg=DS.BG_BASE
        )
        self._lbl_seat_meta.pack(anchor="w", pady=(0, DS.PAD_XS))

        # ── Row 3: Customer ID Input ──────────────────────────────────────────
        section_3 = make_frame(parent, bg=DS.BG_BASE)
        section_3.grid(row=3, column=0, sticky="ew",
                       padx=DS.PAD_LG, pady=(0, DS.PAD_SM))

        make_section_header(section_3, "③ Customer ID",
                            bg=DS.BG_BASE).pack(fill="x", pady=(0, DS.PAD_SM))

        input_row = make_frame(section_3, bg=DS.BG_BASE)
        input_row.pack(fill="x")

        # Styled entry field
        entry_container = make_frame(input_row, bg=DS.BG_INPUT)
        entry_container.pack(side="left", ipadx=DS.PAD_SM, ipady=DS.PAD_XS)

        self._cust_var = tk.StringVar()
        tk.Entry(
            entry_container,
            textvariable   = self._cust_var,
            font           = (DS.F_BODY[0], 14, "bold"),
            fg             = DS.TEXT_PRIMARY,
            bg             = DS.BG_INPUT,
            insertbackground = DS.TEAL,
            relief         = "flat",
            borderwidth    = 0,
            width          = 4,
        ).pack(padx=DS.PAD_SM, pady=DS.PAD_XS)

        # Quick-pick ID buttons (1 button per registered customer)
        picks = make_frame(input_row, bg=DS.BG_BASE)
        picks.pack(side="left", padx=(DS.PAD_SM, 0))

        for cust in query_all_customers():
            cid   = cust["customer_id"]
            fname = cust["full_name"].split()[0]    # first name only
            btn = tk.Button(
                picks,
                text    = f"{fname[0]}{cid}",       # e.g. "A1", "B2"
                font    = DS.F_SMALL_BOLD,
                fg      = DS.TEXT_SECONDARY,
                bg      = DS.BG_DIVIDER,
                activebackground = DS.TEAL,
                activeforeground = DS.TEXT_ON_TEAL,
                relief  = "flat", borderwidth=0,
                cursor  = "hand2",
                padx    = DS.PAD_SM, pady=DS.PAD_XS,
                command = lambda c=cid: self._cust_var.set(str(c))
            )
            btn.pack(side="left", padx=2)
            # Hover colour swap
            btn.bind("<Enter>",
                     lambda e, b=btn: b.config(bg=DS.TEAL, fg=DS.TEXT_ON_TEAL))
            btn.bind("<Leave>",
                     lambda e, b=btn: b.config(bg=DS.BG_DIVIDER,
                                               fg=DS.TEXT_SECONDARY))

        make_label(
            section_3,
            text="1=Alice  2=Bob  3=Carol  4=David  5=Eva",
            role="muted", bg=DS.BG_BASE
        ).pack(anchor="w", pady=(DS.PAD_XS, 0))

        # ── Row 4: Confirm Booking Button ─────────────────────────────────────
        section_4 = make_frame(parent, bg=DS.BG_BASE)
        section_4.grid(row=4, column=0, sticky="ew",
                       padx=DS.PAD_LG, pady=(DS.PAD_SM, DS.PAD_SM))

        self._btn_book = tk.Button(
            section_4,
            text    = "   🎟   CONFIRM BOOKING   ",
            font    = DS.F_BUTTON,
            fg      = DS.TEXT_ON_GOLD,
            bg      = DS.GOLD,
            activebackground = DS.GOLD_HOVER,
            activeforeground = DS.TEXT_ON_GOLD,
            relief  = "flat", borderwidth=0,
            cursor  = "hand2",
            pady    = DS.PAD_MD,
            command = self._on_book_clicked,
        )
        self._btn_book.pack(fill="x")
        self._btn_book.bind("<Enter>",
                            lambda _: self._btn_book.config(bg=DS.GOLD_HOVER))
        self._btn_book.bind("<Leave>",
                            lambda _: self._btn_book.config(bg=DS.GOLD))

        # ── Row 5: Status Bar ─────────────────────────────────────────────────
        section_5 = make_frame(parent, bg=DS.BG_BASE)
        section_5.grid(row=5, column=0, sticky="ew",
                       padx=DS.PAD_LG, pady=(0, DS.PAD_SM))

        self._lbl_status = tk.Label(
            section_5, text="Select a showtime to begin.",
            font=DS.F_SMALL, fg=DS.TEXT_MUTED,
            bg=DS.BG_BASE, anchor="w",
            wraplength=300, justify="left"
        )
        self._lbl_status.pack(anchor="w")

        # ── Row 6: Recent Bookings Log (EXPANDABLE — fills remaining space) ───
        # This section is in grid row 6 which has weight=1, so it expands
        # to consume ALL remaining vertical space in the left panel.
        # This is the architectural fix for the clipping bug.
        section_6 = make_frame(parent, bg=DS.BG_BASE)
        section_6.grid(row=6, column=0, sticky="nsew",
                       padx=DS.PAD_LG, pady=(0, DS.PAD_LG))
        section_6.grid_rowconfigure(1, weight=1)     # log text row expands
        section_6.grid_columnconfigure(0, weight=1)

        make_section_header(section_6, "Recent Bookings",
                            bg=DS.BG_BASE).grid(
            row=0, column=0, columnspan=2, sticky="ew", pady=(0, DS.PAD_SM)
        )

        # Scrollable text widget for the booking log
        self._log_text = tk.Text(
            section_6,
            font       = DS.F_LOG,
            fg         = DS.TEXT_SECONDARY,
            bg         = DS.BG_INPUT,
            insertbackground = DS.TEAL,
            relief     = "flat", borderwidth=0,
            state      = "disabled",       # read-only; we enable briefly to insert
            wrap       = "word",
            padx       = DS.PAD_SM,
            pady       = DS.PAD_SM,
        )
        self._log_text.grid(row=1, column=0, sticky="nsew")

        # Scrollbar wired to the text widget
        log_scroll = ttk.Scrollbar(
            section_6,
            style   = "Cinema.Vertical.TScrollbar",
            command = self._log_text.yview,
        )
        log_scroll.grid(row=1, column=1, sticky="ns")
        self._log_text.configure(yscrollcommand=log_scroll.set)

    # ==========================================================================
    # SECTION 15 — RIGHT PANEL CONSTRUCTION (Visual Seat Map)
    #
    # The right panel contains three visual elements, stacked vertically:
    #   1. Cinema Screen  — Canvas-drawn perspective screen element
    #   2. Seat Grid      — 5×8 grid of interactive tk.Button widgets
    #   3. Legend         — colour-coded state key for the seat buttons
    # ==========================================================================

    def _build_right_panel(self, parent: tk.Frame) -> None:
        """Construct the visual seat map panel."""

        # Vertically and horizontally centre all content in the right panel
        inner = make_frame(parent, bg=DS.BG_SURFACE)
        inner.place(relx=0.5, rely=0.5, anchor="center")

        self._build_screen_canvas(inner)
        self._build_seat_grid(inner)
        self._build_availability_counter(inner)
        self._build_legend(inner)

    def _build_screen_canvas(self, parent: tk.Frame) -> None:
        """
        Draw the cinema screen using tk.Canvas.

        Visual composition (top to bottom):
          ┌─────────────────────────────────────────────────────┐
          │   (outer glow rectangle, darkest)                  │
          │  ┌───────────────────────────────────────────────┐  │
          │  │  (inner glow, lighter)                        │  │
          │  │ ┌─────────────────────────────────────────┐   │  │
          │  │ │  ◀  S C R E E N  ▶  (cyan text bar)    │   │  │
          │  │ └─────────────────────────────────────────┘   │  │
          │  └───────────────────────────────────────────────┘  │
          │   ▲  YOUR VIEW FROM HERE  ▲  (perspective label)    │
          └─────────────────────────────────────────────────────┘
        """
        CW, CH = 720, 96   # canvas width and height in pixels

        canvas = tk.Canvas(
            parent, width=CW, height=CH,
            bg=DS.BG_SURFACE,
            highlightthickness=0    # remove the default Canvas border
        )
        canvas.pack(pady=(0, DS.PAD_MD))

        # ── Layered glow rectangles (outermost → innermost) ───────────────────
        # Each layer is slightly narrower and a touch lighter, creating a
        # glowing halo effect around the screen bar without external images.
        glow_layers = [
            ("#0A1520", 50),    # outermost / darkest
            ("#0D1E32", 38),
            ("#102845", 28),
            ("#133256", 20),    # innermost / lightest
        ]
        for colour, margin in glow_layers:
            canvas.create_rectangle(
                margin, 12, CW - margin, 72,
                fill=colour, outline="", width=0
            )

        # ── Main screen bar (the bright rectangle) ────────────────────────────
        canvas.create_rectangle(
            24, 16, CW - 24, 68,
            fill=DS.SCREEN_BG, outline=DS.SCREEN_GLOW, width=2
        )

        # ── Screen label ──────────────────────────────────────────────────────
        canvas.create_text(
            CW // 2, 42,
            text="◀   S C R E E N   ▶",
            font=(DS._FF, 12, "bold"),
            fill=DS.SCREEN_TEXT
        )

        # ── Perspective guide lines (vanishing-point effect) ──────────────────
        # Lines run from the bottom corners of the screen down to the
        # viewer position, suggesting the seating perspective.
        canvas.create_line(24,  68,  80, 92, fill=DS.BG_DIVIDER, width=1)
        canvas.create_line(CW - 24, 68, CW - 80, 92, fill=DS.BG_DIVIDER, width=1)

        # ── "Your view" label ─────────────────────────────────────────────────
        canvas.create_text(
            CW // 2, 86,
            text="▲   YOUR VIEW FROM HERE   ▲",
            font=(DS._FF, 8),
            fill=DS.TEXT_MUTED
        )

    def _build_seat_grid(self, parent: tk.Frame) -> None:
        """
        Build the 5-row × 8-column grid of seat buttons.

        Architecture:
        •  One tk.Frame per row, packed vertically.
        •  One tk.Button per seat within each row.
        •  Each button stores its associated seat data via a closure.
        •  All buttons are registered in self._seat_buttons keyed by seat_id.
        •  Visual state is managed separately by _refresh_seat_colors().

        The grid also includes:
        •  Row letter labels on the left (A, B, C, D, E)
        •  Column number labels in a header row
        •  An aisle gap between columns 4 and 5
        """
        grid_container = make_frame(parent, bg=DS.BG_SURFACE)
        grid_container.pack(pady=(0, DS.PAD_SM))

        # One shared grid keeps every number exactly above its seat.
        # Grid columns: 0 = row letter, 1-4 = seats, 5 = aisle, 6-9 = seats.
        def grid_column(col_num: int) -> int:
            return col_num if col_num <= 4 else col_num + 1

        grid_container.columnconfigure(5, minsize=20)    # aisle gap

        # ── Column number header ──────────────────────────────────────────────
        for col_num in range(1, DS.COLS + 1):
            tk.Label(
                grid_container, text=str(col_num),
                font=DS.F_SMALL, fg=DS.TEXT_MUTED, bg=DS.BG_SURFACE,
            ).grid(row=0, column=grid_column(col_num))

        # ── Seat rows ─────────────────────────────────────────────────────────
        for row_index, row_ltr in enumerate(DS.ROW_LABELS, start=1):
            # Row letter label
            tk.Label(
                grid_container, text=row_ltr,
                font=DS.F_SMALL_BOLD, fg=DS.TEXT_MUTED,
                bg=DS.BG_SURFACE, width=3, anchor="e"
            ).grid(row=row_index, column=0)

            # Seat buttons for this row
            col_count = 0
            for seat in self._all_seats:
                if seat["row_letter"] != row_ltr:
                    continue

                col_count += 1

                # Create the seat button.
                # Initial appearance is irrelevant — _refresh_seat_colors()
                # will paint it correctly immediately after all buttons exist.
                btn = tk.Button(
                    grid_container,
                    text    = seat["label"],
                    font    = DS.F_SEAT,
                    width   = 5,
                    height  = 2,
                    relief  = "flat",
                    borderwidth = 0,
                    cursor  = "hand2",
                    # Click handler: closure captures `seat` correctly via default arg
                    command = lambda s=seat: self._on_seat_clicked(s),
                )
                btn.grid(row=row_index, column=grid_column(col_count),
                         padx=DS.SEAT_GAP // 2, pady=DS.SEAT_GAP // 2)

                # Register in the dict for fast O(1) lookup during repaints
                self._seat_buttons[seat["seat_id"]] = btn

    def _build_availability_counter(self, parent: tk.Frame) -> None:
        """A single label below the grid showing free/booked/total counts."""
        self._lbl_avail = tk.Label(
            parent, text="",
            font=DS.F_SMALL, fg=DS.TEXT_MUTED,
            bg=DS.BG_SURFACE
        )
        self._lbl_avail.pack(pady=(DS.PAD_SM, 0))

    def _build_legend(self, parent: tk.Frame) -> None:
        """
        Render the three-item colour legend below the seat grid.
        Each item is a small coloured square (a tk.Frame) next to a label.
        """
        legend_frame = make_frame(parent, bg=DS.BG_SURFACE)
        legend_frame.pack(pady=(DS.PAD_SM, 0))

        legend_items = [
            ("Available",  DS.SEAT_AVAILABLE["bg"], DS.SEAT_AVAILABLE["fg"], "✓"),
            ("Booked",     DS.SEAT_BOOKED["bg"],    DS.SEAT_BOOKED["fg"],    "✗"),
            ("Selected",   DS.SEAT_SELECTED["bg"],  DS.SEAT_SELECTED["fg"],  "●"),
        ]

        for label_text, bg, fg, symbol in legend_items:
            item = make_frame(legend_frame, bg=DS.BG_SURFACE)
            item.pack(side="left", padx=DS.PAD_LG)

            # Colour swatch — a small square frame with a symbol label inside
            swatch_outer = tk.Frame(
                item, bg=fg,            # thin coloured border
                padx=1, pady=1
            )
            swatch_outer.pack(side="left")

            swatch_inner = tk.Frame(swatch_outer, bg=bg, width=22, height=22)
            swatch_inner.pack()
            swatch_inner.pack_propagate(False)

            tk.Label(
                swatch_inner, text=symbol,
                font=(DS._FF, 9, "bold"), fg=fg, bg=bg
            ).pack(expand=True)

            # Text label next to the swatch
            tk.Label(
                item, text=f"  {label_text}",
                font=DS.F_SMALL, fg=DS.TEXT_SECONDARY,
                bg=DS.BG_SURFACE
            ).pack(side="left")

    # ==========================================================================
    # SECTION 16 — SEAT GRID COLOUR MANAGEMENT
    #
    # _refresh_seat_colors() is the single function responsible for making
    # the seat grid match the current application state. It is called:
    #   •  After every showtime change
    #   •  After every successful booking
    #   •  After any seat click (to update the selected seat's colour)
    #
    # The logic is simple:
    #   1. Walk every seat in self._all_seats (40 items)
    #   2. Determine its state: booked, selected, or available
    #   3. Fetch the colour dict for that state from DS
    #   4. Apply bg, fg, activebackground, and tk state to the button
    # ==========================================================================

    def _refresh_seat_colors(self) -> None:
        """
        Repaint every seat button to reflect the current state:
            •  Booked   → dark grey, disabled, "✗" symbol
            •  Selected → gold/amber, enabled, seat label
            •  Available → dark green, enabled, seat label
        Also updates the availability counter label.
        """
        selected_id = self._selected_seat[0] if self._selected_seat else None

        for seat in self._all_seats:
            sid = seat["seat_id"]
            btn = self._seat_buttons[sid]

            # Determine state
            if sid in self._booked_ids:
                state_key = "booked"
            elif sid == selected_id:
                state_key = "selected"
            else:
                state_key = "available"

            # Fetch colour config
            if state_key == "booked":
                colors = DS.SEAT_BOOKED
                label  = "✗"
                state  = "disabled"
            elif state_key == "selected":
                colors = DS.SEAT_SELECTED
                label  = seat["label"]
                state  = "normal"
            else:
                colors = DS.SEAT_AVAILABLE
                label  = seat["label"]
                state  = "normal"

            btn.config(
                bg              = colors["bg"],
                fg              = colors["fg"],
                activebackground = colors["active"],
                activeforeground = colors["fg"],
                disabledforeground = colors["fg"],
                text  = label,
                state = state,
            )

        # Update availability counter
        total  = len(self._all_seats)
        booked = len(self._booked_ids)
        free   = total - booked

        counter_fg = DS.SUCCESS if free > 10 else DS.WARNING if free > 0 else DS.DANGER
        self._lbl_avail.config(
            text = f"{free} available   ·   {booked} booked   ·   {total} total seats",
            fg   = counter_fg
        )

    # ==========================================================================
    # SECTION 17 — EVENT HANDLERS
    #
    # All user-interaction logic is isolated in _on_*() methods.
    # Each handler reads UI state, calls database functions, and then
    # updates the UI to reflect the new state — a clean MVC-style cycle:
    #
    #   User Action  →  Event Handler  →  DB Query / Procedure  →  UI Refresh
    # ==========================================================================

    def _on_showtime_changed(self) -> None:
        """
        Triggered when the user selects a different showtime from the Combobox.

        Actions:
          1. Identify the new showtime from the combobox label
          2. Query the DB for booked seat IDs for this showtime
          3. Clear any current seat selection
          4. Update the movie detail chip badges
          5. Repaint the entire seat grid
          6. Refresh the booking log
        """
        label = self._showtime_var.get()
        if not label or label not in self._showtime_map:
            return

        row = self._showtime_map[label]
        showtime_id = row["showtime_id"]

        # ── Step 2: Fresh DB query for this showtime ──────────────────────────
        self._booked_ids    = query_booked_seat_ids(showtime_id)

        # ── Step 3: Clear selection ───────────────────────────────────────────
        self._selected_seat = None
        self._lbl_selected_seat.config(text="—", fg=DS.TEXT_MUTED)
        self._lbl_seat_meta.config(
            text="Click a green seat on the map  →", fg=DS.TEXT_MUTED
        )

        # ── Step 4: Update movie chip ─────────────────────────────────────────
        self._lbl_movie_title.config(text=row["title"])
        self._badge_rating.config(text=f"  {row['rating']}  ")
        self._badge_hall.config(text=f"  {row['hall']}  ")
        self._badge_price.config(text=f"  ${row['price_usd']:.2f}  ")

        # ── Step 5: Repaint grid ──────────────────────────────────────────────
        self._refresh_seat_colors()
        self._set_status(
            f"Loaded: {row['title']}  ·  {row['show_date']} {row['show_time']}"
            f"  ·  {row['hall']}",
            DS.TEXT_SECONDARY
        )

        # ── Step 6: Refresh log ───────────────────────────────────────────────
        self._refresh_log()

    def _on_seat_clicked(self, seat: sqlite3.Row) -> None:
        """
        Triggered when the user clicks an available seat button.

        If the seat was already selected → deselect it (toggle behaviour).
        If a different seat was selected → select the new one.
        Updates the selected-seat display label and repaints the grid.
        """
        sid = seat["seat_id"]

        # Safety guard — booked buttons should be disabled, but belt-and-braces
        if sid in self._booked_ids:
            return

        if self._selected_seat and self._selected_seat[0] == sid:
            # Clicking the same seat again → deselect
            self._selected_seat = None
            self._lbl_selected_seat.config(text="—", fg=DS.TEXT_MUTED)
            self._lbl_seat_meta.config(
                text="Click a green seat on the map  →", fg=DS.TEXT_MUTED
            )
        else:
            # Select the clicked seat
            self._selected_seat = (sid, seat["label"])
            self._lbl_selected_seat.config(text=seat["label"], fg=DS.GOLD)
            self._lbl_seat_meta.config(
                text=(
                    f"Row {seat['row_letter']}  ·  "
                    f"Seat {seat['seat_number']}  ·  "
                    f"{seat['seat_type']}"
                ),
                fg=DS.TEXT_SECONDARY
            )

        # Repaint so the newly selected / deselected seat changes colour
        self._refresh_seat_colors()

    def _on_book_clicked(self) -> None:
        """
        Triggered when the user presses "CONFIRM BOOKING".

        Validation flow:
          1. Ensure a showtime is selected
          2. Ensure a seat has been clicked
          3. Ensure Customer ID is present and is a valid integer
          4. Call book_ticket() transaction function
          5. Show success or error messagebox
          6. Refresh seat grid and booking log
        """
        # ── Validation ────────────────────────────────────────────────────────

        label = self._showtime_var.get()
        if not label or label not in self._showtime_map:
            messagebox.showwarning(
                "No Showtime Selected",
                "Please select a showtime from the dropdown first."
            )
            return

        if not self._selected_seat:
            messagebox.showwarning(
                "No Seat Selected",
                "Please click on an available (green) seat on the map."
            )
            return

        cust_raw = self._cust_var.get().strip()
        if not cust_raw:
            messagebox.showwarning(
                "No Customer ID",
                "Please enter your Customer ID (1 – 5)."
            )
            return

        try:
            customer_id = int(cust_raw)
        except ValueError:
            messagebox.showerror(
                "Invalid Customer ID",
                f"'{cust_raw}' is not a valid integer. Please enter a number (1–5)."
            )
            return

        seat_id     = self._selected_seat[0]
        showtime_id = self._showtime_map[label]["showtime_id"]

        # ── Call the booking procedure ────────────────────────────────────────
        self._set_status("Processing booking …", DS.TEXT_MUTED)
        self.update_idletasks()     # force GUI repaint before the DB call

        result = book_ticket(customer_id, showtime_id, seat_id)

        # ── Handle result ─────────────────────────────────────────────────────
        if result["success"]:
            # Clear selection state
            self._selected_seat = None
            self._lbl_selected_seat.config(text="—", fg=DS.TEXT_MUTED)
            self._lbl_seat_meta.config(
                text="Click a green seat on the map  →", fg=DS.TEXT_MUTED
            )

            # Refresh booked IDs from DB and repaint grid
            self._booked_ids = query_booked_seat_ids(showtime_id)
            self._refresh_seat_colors()
            self._refresh_log()
            self._set_status("Booking confirmed successfully!", DS.SUCCESS)

            # Success pop-up — standard tkinter messagebox
            messagebox.showinfo("Booking Confirmed ✅", result["message"])

        else:
            # Error handling — distinguish trigger error from other errors
            if result.get("error_code") == "ERR_SEAT_TAKEN":
                # The SQL trigger fired — refresh grid (seat may now show booked)
                self._booked_ids    = query_booked_seat_ids(showtime_id)
                self._selected_seat = None
                self._refresh_seat_colors()
                self._lbl_selected_seat.config(text="—", fg=DS.TEXT_MUTED)

            self._set_status(result["message"][:80], DS.DANGER)
            messagebox.showerror("Booking Failed 🚫", result["message"])

    # ==========================================================================
    # SECTION 18 — BOOKING LOG REFRESH
    #
    # The booking log is a read-only tk.Text widget that shows the 20 most
    # recent bookings in the database. It refreshes after every showtime
    # change or successful booking.
    #
    # We briefly set state="normal" to allow inserting text, then immediately
    # set it back to "disabled" to prevent user editing.
    # ==========================================================================

    def _refresh_log(self) -> None:
        """
        Fetch the 20 most recent bookings and display them in the log widget.
        Each line shows: booking ID, customer name, movie title, seat.
        """
        bookings = query_recent_bookings(limit=20)

        # Enable editing temporarily
        self._log_text.config(state="normal")
        self._log_text.delete("1.0", "end")

        if not bookings:
            self._log_text.insert("end", "  No bookings recorded yet.\n")
        else:
            # Column header
            header = f"  {'#':<4} {'Customer':<12} {'Movie':<24} {'Seat':<5} {'Type'}\n"
            self._log_text.insert("end", header)
            self._log_text.insert("end", "  " + "─" * 58 + "\n")

            for b in bookings:
                first_name  = b["full_name"].split()[0][:11]   # truncate long names
                movie_short = b["movie"][:22]                   # truncate long titles
                line = (
                    f"  {b['booking_id']:<4} "
                    f"{first_name:<12} "
                    f"{movie_short:<24} "
                    f"{b['seat']:<5} "
                    f"{b['seat_type'][:8]}\n"
                )
                self._log_text.insert("end", line)

        # Re-disable to make widget read-only, scroll to top (newest entry)
        self._log_text.config(state="disabled")
        self._log_text.see("1.0")

    # ==========================================================================
    # SECTION 19 — UTILITY METHODS
    # ==========================================================================

    def _set_status(self, message: str, colour: str = DS.TEXT_MUTED) -> None:
        """
        Update the status bar label below the booking button.
        Provides non-intrusive, in-line feedback without a pop-up.
        """
        self._lbl_status.config(text=message, fg=colour)

    def _center_window(self, width: int, height: int) -> None:
        """
        Position the window in the exact centre of the primary monitor.
        Must be called AFTER all widgets are built so update_idletasks()
        correctly resolves the final window dimensions.
        """
        self.update_idletasks()                 # flush pending geometry requests
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - width)  // 2
        y = (screen_h - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")


# ==============================================================================
# SECTION 20 — APPLICATION ENTRY POINT
#
# The if __name__ == "__main__" guard ensures this block runs only when
# the script is executed directly, not when imported as a module.
#
# Startup sequence:
#   1. initialise_database() — create schema, install trigger, seed data
#   2. CinemaApp()           — construct and display the GUI window
#   3. mainloop()            — hand control to Tk's event loop (blocks here
#                              until the user closes the window)
# ==============================================================================

if __name__ == "__main__":

    # ── Step 1: Database Bootstrap ────────────────────────────────────────────
    # Must happen before CinemaApp.__init__() because the constructor
    # immediately queries the DB to populate the showtime combobox.
    initialise_database()

    # ── Step 2 & 3: Launch GUI ────────────────────────────────────────────────
    app = CinemaApp()
    app.mainloop()
