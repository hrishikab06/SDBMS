import sqlite3
import os

# Set database path to the same directory as this file
db_path = os.path.join(os.path.dirname(__file__), "student.db")

#backend
def studentData():
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS student(id INTEGER PRIMARY KEY, StdID text, Firstname text, Surname text, DoB text, Age text, Gender text, Address text, Mobile text, Branch text, div text, year text, email text)"
    )
    # Add new columns if they don't exist (for existing databases)
    try:
        cur.execute("ALTER TABLE student ADD COLUMN Branch text")
    except:
        pass
    try:
        cur.execute("ALTER TABLE student ADD COLUMN div text")
    except:
        pass
    try:
        cur.execute("ALTER TABLE student ADD COLUMN year text")
    except:
        pass
    try:        cur.execute("ALTER TABLE student ADD COLUMN email text")
    except:        pass
    con.commit()
    con.close()


def addStdRec(StdID, Firstname, Surname, DoB, Age, Gender, Address, Mobile, Branch="", div="", year="", email=""):
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute(
        "INSERT INTO student VALUES (NULL,?,?,?,?,?,?,?,?,?,?,?,?)",
        (StdID, Firstname, Surname, DoB, Age, Gender, Address, Mobile, Branch, div, year,email)
    )
    con.commit()
    con.close()


def viewData():
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("SELECT * FROM student")
    rows = cur.fetchall()
    con.close()
    return rows


def deleteRec(id):
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("DELETE FROM student WHERE id=?", (id,))
    con.commit()
    con.close()


def searchData(StdID="", Name=""):
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    StdID = StdID.strip()
    Name = Name.strip()

    # Build query conditions
    conditions = []
    params = []

    # Add StdID condition if provided
    if StdID:
        conditions.append("LOWER(StdID) LIKE ?")
        params.append(f"%{StdID.lower()}%")

    # Add Name conditions if provided
    if Name:
        name_parts = Name.split()
        if len(name_parts) == 1:
            # Single name - search firstname or surname
            conditions.append("(LOWER(Firstname) LIKE ? OR LOWER(Surname) LIKE ?)")
            params.append(f"%{Name.lower()}%")
            params.append(f"%{Name.lower()}%")
        else:
            # Multiple parts - search for first and last name
            first_name = name_parts[0].lower()
            last_name = name_parts[-1].lower()
            conditions.append("((LOWER(Firstname) LIKE ? OR LOWER(Surname) LIKE ?) OR (LOWER(Firstname) LIKE ? AND LOWER(Surname) LIKE ?))")
            params.append(f"%{first_name}%")
            params.append(f"%{first_name}%")
            params.append(f"%{first_name}%")
            params.append(f"%{last_name}%")

    # Build final query
    if conditions:
        # Join multiple conditions with AND when both StdID and Name are provided
        where_clause = " AND ".join(conditions) if (StdID and Name) else " OR ".join(conditions)
        query = f"SELECT * FROM student WHERE {where_clause}"
    else:
        # No conditions - return all
        query = "SELECT * FROM student"

    cur.execute(query, params)
    rows = cur.fetchall()
    con.close()
    return rows


def dataUpdate(id, StdID="", Firstname="", Surname="", DoB="", Age="", Gender="", Address="", Mobile="", Branch="", div="", year="",email=""):
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute(
        "UPDATE student SET StdID=?, Firstname=?, Surname=?, DoB=?, Age=?, Gender=?, Address=?, Mobile=?, Branch=?, div=?, year=?, email=? WHERE id=?",
        (StdID, Firstname, Surname, DoB, Age, Gender, Address, Mobile, Branch, div, year, email, id)
    )
    con.commit()
    con.close()

studentData()
