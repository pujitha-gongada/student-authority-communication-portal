import sqlite3

DB_NAME = "student_authority.db"


# ================= CONNECTION =================
def get_connection():
    return sqlite3.connect(DB_NAME)


# ================= INIT DB =================
def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # USERS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT,
            roll TEXT UNIQUE,
            email TEXT UNIQUE,
            year TEXT,
            department TEXT,
            password TEXT
        )
    """)

    # ISSUES TABLE (FINAL STRUCTURE)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            description TEXT,
            department TEXT,
            status TEXT,
            raised_by TEXT,
            assigned_email TEXT,
            forwarded_to TEXT,
            attachment BLOB,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


# ================= ADD ISSUE =================
def add_issue(category, description, department, raised_by, attachment=None):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO issues
        (category, description, department, status,
         raised_by, assigned_email, forwarded_to, attachment, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
    """, (
        category,
        description,
        department,
        "Pending",
        raised_by,
        None,
        None,
        attachment
    ))

    conn.commit()
    conn.close()


# ================= ADD STUDENT =================
def add_student(roll, email, year, dept, password):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            INSERT INTO users
            (role, roll, email, year, department, password)
            VALUES (?, ?, ?, ?, ?, ?)
        """, ("student", roll, email, year, dept, password))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# ================= LOGIN =================
def get_user(email, password):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT role, roll, email, department, id
        FROM users
        WHERE email=? AND password=?
    """, (email, password))

    user = cur.fetchone()
    conn.close()
    return user


# ================= FORWARD ISSUE =================
def forward_issue(issue_id, email, forward_type):
    conn = get_connection()
    cur = conn.cursor()

    if forward_type == "faculty":
        cur.execute("""
            UPDATE issues
            SET assigned_email=?
            WHERE id=?
        """, (email, issue_id))
    elif forward_type == "principal":
        cur.execute("""
            UPDATE issues
            SET forwarded_to=?
            WHERE id=?
        """, ("principal", issue_id))

    conn.commit()
    conn.close()


# ================= GET ISSUES =================
def get_issues(role, email=None, department=None):
    conn = get_connection()
    cur = conn.cursor()

    # 🕒 1. Perform Auto-Escalation Check (4 days)
    # If an issue is assigned to faculty but still pending for > 4 days,
    # reset assigned_email to None so HOD sees it as a primary task again.
    cur.execute("""
        UPDATE issues
        SET assigned_email = NULL,
            forwarded_to = NULL
        WHERE status = 'Pending' 
        AND assigned_email IS NOT NULL
        AND (julianday('now') - julianday(created_at)) >= 4
    """)
    conn.commit()

    if role == "student":
        cur.execute("""
            SELECT id, category, description, status,
                   attachment, created_at
            FROM issues
            WHERE raised_by=?
            ORDER BY created_at DESC
        """, (email,))

    elif role == "hod":
        cur.execute("""
            SELECT i.id, i.category, i.description, i.status,
                   u.id as student_id, i.attachment, i.created_at,
                   i.assigned_email, i.forwarded_to
            FROM issues i
            JOIN users u ON i.raised_by = u.email
            WHERE i.department=?
            ORDER BY i.created_at DESC
        """, (department,))

    elif role == "faculty":
        cur.execute("""
            SELECT i.id, i.category, i.description, i.status,
                   u.id as student_id, i.attachment, i.created_at
            FROM issues i
            JOIN users u ON i.raised_by = u.email
            WHERE i.assigned_email=? 
            ORDER BY i.created_at DESC
        """, (email,))

    elif role == "principal":
        cur.execute("""
            SELECT i.id, i.department, i.category,
                   i.description, i.status,
                   u.id as student_id, i.attachment, i.created_at
            FROM issues i
            JOIN users u ON i.raised_by = u.email
            WHERE i.forwarded_to = 'principal'
            ORDER BY i.created_at DESC
        """)

    rows = cur.fetchall()
    conn.close()
    return rows


# ================= MARK RESOLVED =================
def mark_issue_resolved(issue_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE issues
        SET status='Resolved'
        WHERE id=?
    """, (issue_id,))

    conn.commit()
    conn.close()