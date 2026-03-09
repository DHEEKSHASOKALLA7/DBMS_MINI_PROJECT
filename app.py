import importlib.util
import pkgutil

# Some Python versions may remove pkgutil.get_loader; Flask (and older libs)
# expect pkgutil.get_loader to exist. If it's missing (e.g. on very new
# Python builds) provide a small compatibility shim that returns a module loader
# using importlib.util.find_spec. This avoids the "pkgutil has no attribute
# get_loader" error when creating the Flask app.
if not hasattr(pkgutil, 'get_loader'):
    def _compat_get_loader(name):
        # importlib.util.find_spec may raise ValueError in some runtime states
        # (for example when __main__.__spec__ is None). Catch and return None
        # to emulate the original pkgutil.get_loader behavior.
        try:
            spec = importlib.util.find_spec(name)
        except ValueError:
            return None
        return None if spec is None else spec.loader
    pkgutil.get_loader = _compat_get_loader

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import mysql.connector
import hashlib
import binascii
import os

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'change_this_in_production')

# Database configuration (same as your tkinter app)
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': 'root',
    'password': '',
    'database': 'DisasterResponseDB'
}


ALLOWED_ROLES = ['Admin', 'Coordinator', 'Field_Worker', 'Student']

# Password helpers
def _hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return f"{binascii.hexlify(salt).decode()}${binascii.hexlify(dk).decode()}"


def _verify_password(stored: str, provided_password: str) -> bool:
    try:
        salt_hex, hash_hex = stored.split('$')
        salt = binascii.unhexlify(salt_hex)
        dk = hashlib.pbkdf2_hmac('sha256', provided_password.encode('utf-8'), salt, 100000)
        return binascii.hexlify(dk).decode() == hash_hex
    except Exception:
        return False


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            # Try to fetch ROLE and PASSWORD. If PASSWORD column doesn't exist, catch and fallback.
            try:
                cur.execute("SELECT USER_ID, ROLE, PASSWORD FROM USER WHERE USERNAME=%s", (username,))
                row = cur.fetchone()
                if not row:
                    flash('Invalid username or password', 'danger')
                    return redirect(url_for('login'))
                user_id, role, stored = row[0], row[1], row[2]
                # If password is NULL in DB, allow login without password check
                if stored is None:
                    session['user_id'] = user_id
                    session['username'] = username
                    session['role'] = role
                    flash('Warning: This account has no password set. Please update it.', 'warning')
                    return redirect(url_for('dashboard'))
                elif _verify_password(stored, password):
                    session['user_id'] = user_id
                    session['username'] = username
                    session['role'] = role
                    return redirect(url_for('dashboard'))
                else:
                    flash('Invalid username or password', 'danger')
                    return redirect(url_for('login'))
            except mysql.connector.Error:
                # Fallback: DB has no PASSWORD column — authenticate by username only
                cur.execute("SELECT USER_ID, ROLE FROM USER WHERE USERNAME=%s", (username,))
                row = cur.fetchone()
                if row:
                    session['user_id'] = row[0]
                    session['username'] = username
                    session['role'] = row[1]
                    flash('Warning: password checks are not enabled in the database', 'warning')
                    return redirect(url_for('dashboard'))
                else:
                    flash('Invalid username', 'danger')
                    return redirect(url_for('login'))
        except Exception as e:
            flash(str(e), 'danger')
            return redirect(url_for('login'))
        finally:
            cur.close(); conn.close()
    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        role = request.form.get('role')
        password = request.form.get('password')
        password2 = request.form.get('password2')
        if not username or not role or not password:
            flash('Fill all fields', 'warning')
            return redirect(url_for('signup'))
        if password != password2:
            flash('Passwords do not match', 'warning')
            return redirect(url_for('signup'))
        if role not in ALLOWED_ROLES:
            flash('Invalid role', 'warning')
            return redirect(url_for('signup'))
        hashed = _hash_password(password)
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            try:
                cur.execute("INSERT INTO USER (USERNAME, ROLE, PASSWORD) VALUES (%s, %s, %s)", (username, role, hashed))
                conn.commit()
                flash('Account created. Please login.', 'success')
                return redirect(url_for('login'))
            except mysql.connector.Error:
                # Fallback for DB without PASSWORD column
                cur.execute("INSERT INTO USER (USERNAME, ROLE) VALUES (%s, %s)", (username, role))
                conn.commit()
                flash('Account created but password could not be stored because the database is not configured for passwords. Run ALTER TABLE USER ADD COLUMN PASSWORD VARCHAR(255);', 'warning')
                return redirect(url_for('login'))
        except Exception as e:
            flash(str(e), 'danger')
            return redirect(url_for('signup'))
        finally:
            cur.close(); conn.close()
    return render_template('signup.html', roles=ALLOWED_ROLES)


@app.route('/forgot', methods=['GET', 'POST'])
def forgot():
    if request.method == 'POST':
        username = request.form.get('username')
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT USER_ID FROM USER WHERE USERNAME=%s", (username,))
            row = cur.fetchone()
            if not row:
                flash('Username not found', 'warning')
                return redirect(url_for('forgot'))
            # create reset token in real app; here we allow immediate reset
            new_pwd = request.form.get('new_password')
            new_pwd2 = request.form.get('confirm_password')
            if not new_pwd or new_pwd != new_pwd2:
                flash('Password missing or mismatch', 'warning')
                return redirect(url_for('forgot'))
            hashed = _hash_password(new_pwd)
            try:
                cur.execute("UPDATE USER SET PASSWORD=%s WHERE USERNAME=%s", (hashed, username))
                conn.commit()
                flash('Password updated. Please login.', 'success')
                return redirect(url_for('login'))
            except mysql.connector.Error:
                flash('Password storage is not enabled in the database. Ask admin to run: ALTER TABLE USER ADD COLUMN PASSWORD VARCHAR(255);', 'danger')
                return redirect(url_for('forgot'))
        except Exception as e:
            flash(str(e), 'danger')
            return redirect(url_for('forgot'))
        finally:
            cur.close(); conn.close()
    return render_template('forgot.html')


@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', user=session.get('username'), role=session.get('role'))


# ------ JSON API endpoints for AJAX calls ------

def api_response(success: bool, message: str = None, data: dict = None, status: int = 200):
    payload = {'success': success}
    if message:
        payload['message'] = message
    if data:
        payload['data'] = data
    return jsonify(payload), status


@app.route('/api/login', methods=['POST'])
def api_login():
    req = request.get_json() or {}
    username = req.get('username')
    password = req.get('password')
    if not username:
        return api_response(False, 'username required', status=400)
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        try:
            cur.execute("SELECT ROLE, PASSWORD FROM USER WHERE USERNAME=%s", (username,))
            row = cur.fetchone()
            if not row:
                return api_response(False, 'Invalid username or password', status=401)
            role, stored = row[0], row[1]
            if stored and _verify_password(stored, password):
                session['username'] = username
                session['role'] = role
                return api_response(True, 'Login successful', data={'username': username, 'role': role})
            else:
                return api_response(False, 'Invalid username or password', status=401)
        except mysql.connector.Error:
            # fallback to username only
            cur.execute("SELECT ROLE FROM USER WHERE USERNAME=%s", (username,))
            row = cur.fetchone()
            if row:
                session['username'] = username
                session['role'] = row[0]
                return api_response(True, 'Logged in without password (DB not configured)', data={'username': username, 'role': row[0]})
            return api_response(False, 'Invalid username', status=401)
    finally:
        cur.close(); conn.close()


@app.route('/api/signup', methods=['POST'])
def api_signup():
    req = request.get_json() or {}
    username = req.get('username')
    role = req.get('role')
    password = req.get('password')
    if not username or not role or not password:
        return api_response(False, 'missing fields', status=400)
    if role not in ALLOWED_ROLES:
        return api_response(False, 'invalid role', status=400)
    hashed = _hash_password(password)
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        try:
            cur.execute("INSERT INTO USER (USERNAME, ROLE, PASSWORD) VALUES (%s, %s, %s)", (username, role, hashed))
            conn.commit()
            return api_response(True, 'Account created')
        except mysql.connector.Error:
            # fallback
            cur.execute("INSERT INTO USER (USERNAME, ROLE) VALUES (%s, %s)", (username, role))
            conn.commit()
            return api_response(False, 'Account created but password not stored; migrate DB', status=201)
    except Exception as e:
        return api_response(False, str(e), status=500)
    finally:
        cur.close(); conn.close()


@app.route('/api/forgot', methods=['POST'])
def api_forgot():
    req = request.get_json() or {}
    username = req.get('username')
    new_password = req.get('new_password')
    if not username or not new_password:
        return api_response(False, 'missing fields', status=400)
    hashed = _hash_password(new_password)
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        try:
            cur.execute("UPDATE USER SET PASSWORD=%s WHERE USERNAME=%s", (hashed, username))
            conn.commit()
            if cur.rowcount:
                return api_response(True, 'Password updated')
            else:
                return api_response(False, 'username not found', status=404)
        except mysql.connector.Error:
            return api_response(False, 'Password storage not available; migrate DB', status=500)
    finally:
        cur.close(); conn.close()


@app.route('/api/me', methods=['GET'])
def api_me():
    if 'username' not in session:
        return api_response(False, 'not authenticated', status=401)
    return api_response(True, data={'username': session.get('username'), 'role': session.get('role')})


@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.pop('username', None)
    session.pop('role', None)
    return api_response(True, 'logged out')


@app.route('/api/data', methods=['GET'])
def api_data():
    """Return sample rows for the dashboard. Uses the USER table and returns username+role.

    If you prefer a DB view, replace the SELECT below with the view name (e.g. SELECT * FROM USER_VIEW).
    """
    if 'username' not in session:
        return api_response(False, 'not authenticated', status=401)
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        try:
            cur.execute("SELECT USERNAME, ROLE FROM USER LIMIT 200")
            rows = cur.fetchall()
            data = [{'username': r[0], 'role': r[1]} for r in rows]
            return api_response(True, data={'rows': data})
        except mysql.connector.Error as e:
            return api_response(False, f'Database error: {e}', status=500)
    finally:
        cur.close(); conn.close()


@app.route('/api/stats', methods=['GET'])
def api_stats():
    """Return dashboard statistics similar to the desktop app's stat cards."""
    if 'username' not in session:
        return api_response(False, 'not authenticated', status=401)
    queries = [
        ("SELECT COUNT(*) FROM EMERGENCY_EVENT", 'emergency_events'),
        ("SELECT COUNT(*) FROM AFFECTED_AREA", 'affected_areas'),
        ("SELECT COUNT(*) FROM AFFECTED_INDIVIDUAL", 'individuals'),
        ("SELECT COUNT(*) FROM TEAM", 'teams'),
        ("SELECT COALESCE(SUM(AMOUNT), 0) FROM DONATION", 'total_donations')
    ]
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        results = {}
        for q, key in queries:
            try:
                cur.execute(q)
                v = cur.fetchone()[0]
            except Exception:
                v = None
            results[key] = v
        return api_response(True, data={'stats': results})
    finally:
        cur.close(); conn.close()


ALLOWED_VIEWS = {
    'event_dashboard': 'vw_event_dashboard',
    'critical_areas': 'vw_critical_areas',
    'team_resources': 'vw_team_resources',
    'users': 'USER'
}


@app.route('/api/view/<view_name>', methods=['GET'])
def api_view(view_name):
    """Return rows for a named, whitelisted view."""
    if 'username' not in session:
        return api_response(False, 'not authenticated', status=401)
    if view_name not in ALLOWED_VIEWS:
        return api_response(False, 'view not allowed', status=403)
    sql = f"SELECT * FROM {ALLOWED_VIEWS[view_name]}"
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        try:
            cur.execute(sql)
            cols = [d[0] for d in cur.description] if cur.description else []
            rows = cur.fetchall()
            data = [dict(zip(cols, r)) for r in rows]
            return api_response(True, data={'columns': cols, 'rows': data})
        except Exception as e:
            return api_response(False, f'database error: {e}', status=500)
    finally:
        cur.close(); conn.close()


ALLOWED_PROCS = set([
    'GetTeamsByEvent', 'GenerateEventReport', 'CheckResources', 'GetIndividualsBySeverity'
])


@app.route('/api/proc/<proc_name>', methods=['POST'])
def api_proc(proc_name):
    """Call a stored procedure (whitelisted) with JSON array `params`."""
    if 'username' not in session:
        return api_response(False, 'not authenticated', status=401)
    if proc_name not in ALLOWED_PROCS:
        return api_response(False, 'procedure not allowed', status=403)
    payload = request.get_json() or {}
    params = payload.get('params', [])
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        try:
            cur.callproc(proc_name, params)
            # collect result sets
            results = []
            for result in cur.stored_results():
                cols = [d[0] for d in result.description] if result.description else []
                rows = result.fetchall()
                results.append({'columns': cols, 'rows': [list(r) for r in rows]})
            return api_response(True, data={'results': results})
        except Exception as e:
            return api_response(False, f'proc error: {e}', status=500)
    finally:
        cur.close(); conn.close()


# ============== FULL-STACK UI: DOCS & MANAGE PAGES ============== #

# Whitelisted tables for CRUD operations
ALLOWED_TABLES = [
    'EMERGENCY_EVENT', 'AFFECTED_AREA', 'AFFECTED_INDIVIDUAL', 'TASK', 'TEAM',
    'EVACUATION', 'RESOURCES', 'DONATION', 'USER', 'EVENT_RESPONSE'
]

def require_auth():
    """Check if user is authenticated."""
    if 'username' not in session:
        return api_response(False, 'not authenticated', status=401)
    return None

def require_admin():
    """Check if user has Admin role."""
    if session.get('role') != 'Admin':
        return api_response(False, 'admin only', status=403)
    return None

@app.route('/docs')
def docs_page():
    """Documentation page with ER diagram, schema, normalization."""
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('docs.html')

@app.route('/manage')
def manage_page():
    """CRUD management interface for all tables."""
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('manage.html', tables=ALLOWED_TABLES, is_admin=session.get('role')=='Admin')

@app.route('/api/table/<table>/columns', methods=['GET'])
def api_table_columns(table):
    """Get column metadata for a table (DESCRIBE)."""
    if table not in ALLOWED_TABLES:
        return api_response(False, 'table not allowed', status=403)
    if (resp := require_auth()) is not None:
        return resp
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(f"DESCRIBE {table}")
        cols = cur.fetchall()
        data = [
            {
                'Field': c[0], 'Type': c[1], 'Null': c[2], 
                'Key': c[3], 'Default': c[4], 'Extra': c[5]
            } for c in cols
        ]
        return api_response(True, data={'columns': data})
    except Exception as e:
        return api_response(False, f'database error: {e}', status=500)
    finally:
        cur.close()
        conn.close()

@app.route('/api/table/<table>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def api_table_crud(table):
    """Generic CRUD API for whitelisted tables."""
    if table not in ALLOWED_TABLES:
        return api_response(False, 'table not allowed', status=403)
    if (resp := require_auth()) is not None:
        return resp
    
    method = request.method
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Get table metadata
        cur.execute(f"DESCRIBE {table}")
        cols_meta = cur.fetchall()
        columns = [c[0] for c in cols_meta]
        pk = next((c[0] for c in cols_meta if c[3] == 'PRI'), columns[0])
        
        if method == 'GET':
            # READ operation
            limit = request.args.get('limit', default=200, type=int)
            cur.execute(f"SELECT * FROM {table} LIMIT %s", (limit,))
            rows = cur.fetchall()
            return api_response(True, data={'columns': columns, 'rows': [list(r) for r in rows], 'pk': pk})
        
        # Write operations require Admin role
        if (resp := require_admin()) is not None:
            return resp
        
        payload = request.get_json() or {}
        
        if method == 'POST':
            # CREATE operation
            insertable = [c[0] for c in cols_meta if 'auto_increment' not in (c[5] or '').lower()]
            fields = [f for f in insertable if f in payload]
            if not fields:
                return api_response(False, 'no fields to insert', status=400)
            placeholders = ','.join(['%s'] * len(fields))
            sql = f"INSERT INTO {table} ({','.join(fields)}) VALUES ({placeholders})"
            values = [payload[f] for f in fields]
            cur.execute(sql, values)
            conn.commit()
            return api_response(True, 'inserted')
        
        if method == 'PUT':
            # UPDATE operation
            if pk not in payload:
                return api_response(False, f'missing primary key {pk}', status=400)
            pk_val = payload.pop(pk)
            fields = [f for f in payload.keys() if f in columns and f != pk]
            if not fields:
                return api_response(False, 'no fields to update', status=400)
            
            # Set MySQL session variable with current user_id for audit triggers
            user_id = session.get('user_id')
            print(f"DEBUG: Setting @current_user_id to {user_id} for user {session.get('username')}")
            if user_id:
                cur.execute("SET @current_user_id = %s", (user_id,))
            else:
                cur.execute("SET @current_user_id = NULL")
            
            set_clause = ','.join([f"{f}=%s" for f in fields])
            sql = f"UPDATE {table} SET {set_clause} WHERE {pk}=%s"
            values = [payload[f] for f in fields] + [pk_val]
            cur.execute(sql, values)
            conn.commit()
            return api_response(True, 'updated', data={'affected': cur.rowcount})
        
        if method == 'DELETE':
            # DELETE operation
            body = payload if payload else (request.args or {})
            pk_val = body.get(pk)
            if pk_val is None:
                return api_response(False, f'missing primary key {pk}', status=400)
            cur.execute(f"DELETE FROM {table} WHERE {pk}=%s", (pk_val,))
            conn.commit()
            return api_response(True, 'deleted', data={'affected': cur.rowcount})
        
        return api_response(False, 'method not allowed', status=405)
        
    except Exception as e:
        return api_response(False, f'database error: {e}', status=500)
    finally:
        cur.close()
        conn.close()

# ============== COMPLEX QUERY APIs (for Rubric Requirements) ============== #

@app.route('/api/query/disaster_stats')
def api_query_disaster_stats():
    """Nested + Join + Aggregate Query: Disaster statistics by type."""
    if (resp := require_auth()) is not None:
        return resp
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT 
                ee.DISASTER_TYPE,
                COUNT(DISTINCT aa.AREA_ID) AS affected_areas,
                SUM(aa.POPULATION) AS total_population,
                COUNT(DISTINCT ai.INDIVIDUAL_ID) AS reported_individuals,
                COALESCE(SUM(d.AMOUNT), 0) AS total_donations
            FROM EMERGENCY_EVENT ee
            LEFT JOIN AFFECTED_AREA aa ON ee.EMG_ID = aa.EMG_ID
            LEFT JOIN AFFECTED_INDIVIDUAL ai ON aa.AREA_ID = ai.AREA_ID
            LEFT JOIN DONATION d ON aa.AREA_ID = d.AREA_ID
            GROUP BY ee.DISASTER_TYPE
            ORDER BY total_population DESC
        """)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        return api_response(True, data={'columns': cols, 'rows': [list(r) for r in rows]})
    except Exception as e:
        return api_response(False, f'database error: {e}', status=500)
    finally:
        cur.close()
        conn.close()

@app.route('/api/query/affected_teams')
def api_query_affected_teams():
    """Nested Query: Teams in most affected disaster."""
    if (resp := require_auth()) is not None:
        return resp
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT t.TEAM_NAME, t.TEAM_LEADER, ta.TASK_NAME, t.PERSONNEL
            FROM TEAM t
            JOIN TASK ta ON t.TASK_ID = ta.TASK_ID
            JOIN EVENT_RESPONSE er ON ta.TASK_ID = er.TASK_ID
            WHERE er.EMG_ID = (
                SELECT ee.EMG_ID
                FROM EMERGENCY_EVENT ee
                JOIN AFFECTED_AREA aa ON ee.EMG_ID = aa.EMG_ID
                GROUP BY ee.EMG_ID
                ORDER BY SUM(aa.POPULATION) DESC
                LIMIT 1
            )
        """)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        return api_response(True, data={'columns': cols, 'rows': [list(r) for r in rows]})
    except Exception as e:
        return api_response(False, f'database error: {e}', status=500)
    finally:
        cur.close()
        conn.close()

@app.route('/api/query/below_avg_donations')
def api_query_below_avg_donations():
    """Aggregate with Subquery: Areas with below-average donations."""
    if (resp := require_auth()) is not None:
        return resp
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT aa.AREA_ID, aa.LOCATION, COALESCE(SUM(d.AMOUNT),0) AS donations
            FROM AFFECTED_AREA aa
            LEFT JOIN DONATION d ON aa.AREA_ID = d.AREA_ID
            GROUP BY aa.AREA_ID
            HAVING donations < (
                SELECT AVG(s.total_amount)
                FROM (
                    SELECT COALESCE(SUM(d2.AMOUNT),0) AS total_amount
                    FROM AFFECTED_AREA aa2
                    LEFT JOIN DONATION d2 ON aa2.AREA_ID = d2.AREA_ID
                    GROUP BY aa2.AREA_ID
                ) s
            )
            ORDER BY donations ASC
        """)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        return api_response(True, data={'columns': cols, 'rows': [list(r) for r in rows]})
    except Exception as e:
        return api_response(False, f'database error: {e}', status=500)
    finally:
        cur.close()
        conn.close()

# ==================== TRIGGER TESTING ENDPOINTS ====================

@app.route('/api/trigger/test/<trigger_type>', methods=['POST'])
def test_trigger(trigger_type):
    """Test various triggers by performing operations that should activate them."""
    if (resp := require_auth()) is not None:
        return resp
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        if trigger_type == 'donation':
            # Test trg_high_donation: Insert a donation > 50000
            # This should automatically log to DONATION_LOG
            test_donation_id = 9999
            cur.execute("DELETE FROM DONATION WHERE DONATION_ID = %s", (test_donation_id,))
            cur.execute("""
                INSERT INTO DONATION (DONATION_ID, NAME, TYPE, AMOUNT, AREA_ID)
                VALUES (%s, 'Test Foundation', 'Money', 100000.00, 1)
            """, (test_donation_id,))
            conn.commit()
            
            # Check if trigger fired by querying DONATION_LOG
            cur.execute("SELECT * FROM DONATION_LOG WHERE DONATION_ID = %s", (test_donation_id,))
            log = cur.fetchone()
            
            if log:
                return api_response(True, 'Trigger fired! High donation logged successfully', 
                                  data={'log': {'LOG_ID': log[0], 'DONATION_ID': log[1], 
                                               'NAME': log[2], 'AMOUNT': float(log[3])}})
            else:
                return api_response(False, 'Trigger did not fire (amount might not exceed threshold)')
        
        elif trigger_type == 'resource':
            # Test trg_check_resource_qty: Try to insert negative quantity (should fail)
            try:
                cur.execute("""
                    INSERT INTO RESOURCES (RES_ID, QUANTITY, TYPE, TEAM_ID)
                    VALUES (9999, -5, 'Test Resource', 301)
                """)
                conn.commit()
                return api_response(False, 'Trigger failed - negative quantity was allowed!')
            except mysql.connector.Error as e:
                # Expected error from trigger
                return api_response(True, f'Trigger working! Validation error: {e.msg}')
        
        elif trigger_type == 'team':
            # Test trg_check_team_size: Try to insert team with > 50 personnel (should fail)
            try:
                cur.execute("""
                    INSERT INTO TEAM (TEAM_ID, TEAM_NAME, TEAM_LEADER, EQUIPMENT, PERSONNEL, TASK_ID)
                    VALUES (9999, 'Test Team', 'Test Leader', 'Test Equipment', 100, 201)
                """)
                conn.commit()
                return api_response(False, 'Trigger failed - team size > 50 was allowed!')
            except mysql.connector.Error as e:
                # Expected error from trigger
                return api_response(True, f'Trigger working! Validation error: {e.msg}')
        
        else:
            return api_response(False, 'Unknown trigger type', status=400)
            
    except Exception as e:
        conn.rollback()
        return api_response(False, f'Error testing trigger: {e}', status=500)
    finally:
        cur.close()
        conn.close()

@app.route('/api/trigger/logs/<log_type>')
def get_trigger_logs(log_type):
    """Retrieve audit logs or high-value donations."""
    if (resp := require_auth()) is not None:
        return resp
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        if log_type == 'audit':
            # Get AUDIT_LOG entries
            cur.execute("SELECT * FROM AUDIT_LOG ORDER BY TIMESTAMP DESC LIMIT 50")
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            return api_response(True, data={'columns': cols, 'rows': [list(r) for r in rows]})
        
        elif log_type == 'donation':
            # Get donations > 50000 from DONATION table
            cur.execute("""
                SELECT DONATION_ID, NAME, TYPE, AMOUNT, AREA_ID 
                FROM DONATION 
                WHERE AMOUNT > 50000 
                ORDER BY AMOUNT DESC
            """)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            return api_response(True, data={'columns': cols, 'rows': [list(r) for r in rows]})
        
        else:
            return api_response(False, 'Invalid log type', status=400)
        
    except Exception as e:
        return api_response(False, f'Error fetching logs: {e}', status=500)
    finally:
        cur.close()
        conn.close()


if __name__ == '__main__':
    app.run(debug=True)
