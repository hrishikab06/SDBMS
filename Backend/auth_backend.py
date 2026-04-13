import sqlite3
import hashlib

# Authentication database functions
def init_auth_db():
    """Initialize the authentication database"""
    con = sqlite3.connect("users.db")
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username text UNIQUE, password text, access_level text DEFAULT 'pune')")
    
    # Add new columns if they don't exist (for existing databases)
    try:
        cur.execute("ALTER TABLE users ADD COLUMN access_level text DEFAULT 'pune'")
    except:
        pass
    
    con.commit()

    # Ensure an admin account exists
    admin_username = "admin"
    admin_password = hash_password("admin1234")
    cur.execute("SELECT id FROM users WHERE username=?", (admin_username,))
    if cur.fetchone() is None:
        cur.execute("INSERT INTO users(username, password, access_level) VALUES(?, ?, ?)", (admin_username, admin_password, 'admin'))
        con.commit()

    con.close()

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    """Register a new user"""
    try:
        con = sqlite3.connect("users.db")
        cur = con.cursor()
        hashed_password = hash_password(password)
        cur.execute("INSERT INTO users(username, password) VALUES(?, ?)", (username, hashed_password))
        con.commit()
        con.close()
        return True, "User registered successfully!"
    except sqlite3.IntegrityError:
        return False, "Username already exists!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def authenticate_user(username, password):
    """Authenticate user login and return access level"""
    try:
        con = sqlite3.connect("users.db")
        cur = con.cursor()
        hashed_password = hash_password(password)
        cur.execute("SELECT id, access_level FROM users WHERE username=? AND password=?", (username, hashed_password))
        result = cur.fetchone()
        con.close()
        if result:
            access_level = result[1] if result[1] else 'pune'
            return True, "Login successful!", access_level
        else:
            return False, "Invalid username or password!", None
    except Exception as e:
        return False, f"Error: {str(e)}", None

def user_exists(username):
    """Check if user exists"""
    try:
        con = sqlite3.connect("users.db")
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE username=?", (username,))
        result = cur.fetchone()
        con.close()
        return result is not None
    except Exception as e:
        return False

def get_access_level(username):
    """Get the access level for a user"""
    try:
        con = sqlite3.connect("users.db")
        cur = con.cursor()
        cur.execute("SELECT access_level FROM users WHERE username=?", (username,))
        result = cur.fetchone()
        con.close()
        if result:
            return result[0]
        return None
    except Exception as e:
        return None

def set_access_level(username, access_level):
    """Set the access level for a user"""
    if access_level not in ['admin', 'teachers', 'pune']:
        return False, "Invalid access level. Must be 'admin', 'teachers', or 'pune'"
    try:
        con = sqlite3.connect("users.db")
        cur = con.cursor()
        cur.execute("UPDATE users SET access_level=? WHERE username=?", (access_level, username))
        con.commit()
        con.close()
        return True, f"Access level for {username} updated to {access_level}"
    except Exception as e:
        return False, f"Error: {str(e)}"

def can_access_field(access_level, field_name):
    """Check if user with given access level can access a specific field"""
    restricted_fields = {
        'pune': ['Mobile', 'DoB', 'Address'],  # pune users cannot access these
        'teachers': [],  # teachers can access all
        'admin': []  # admin can access all
    }
    
    if access_level not in restricted_fields:
        return False
    
    return field_name not in restricted_fields.get(access_level, [])
