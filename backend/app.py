from flask import Flask, request, jsonify, session, render_template, send_file, redirect, url_for
import json
import os
from datetime import datetime, timedelta
import csv
import io
import re
from functools import wraps

app = Flask(__name__, template_folder='../templates', static_folder='../static')
app.secret_key = 'referral_management_secret_key'
app.permanent_session_lifetime = timedelta(minutes=15)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, '../data')
USERS_FILE = os.path.join(DATA_DIR, 'users.json')
REFERRALS_FILE = os.path.join(DATA_DIR, 'referrals.json')
COUNSELLORS_FILE = os.path.join(DATA_DIR, 'counsellors.json')
LOGS_FILE = os.path.join(DATA_DIR, 'logs.json')

def load_json(file_path):
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_json(file_path, data):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)

def log_action(user, action):
    logs = load_json(LOGS_FILE)
    if 'logs' not in logs:
        logs['logs'] = []
    
    logs['logs'].append({
        'timestamp': datetime.now().isoformat(),
        'user': user,
        'action': action
    })
    
    save_json(LOGS_FILE, logs)

def requires_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def requires_admin(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session or session.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

def validate_password(password):
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-zA-Z0-9]', password):
        return False
    return True

@app.route('/')
def index():
    if 'username' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('user_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        users = load_json(USERS_FILE)
        
        # Check admin credentials
        if username == 'admin' and password == 'admin123':
            session['username'] = username
            session['role'] = 'admin'
            session.permanent = True
            log_action(username, 'Logged in')
            return redirect(url_for('admin_dashboard'))
        
        # Check user credentials
        if 'users' in users:
            for user in users['users']:
                if user['username'] == username and user['password'] == password:
                    session['username'] = username
                    session['role'] = 'user'
                    session.permanent = True
                    log_action(username, 'Logged in')
                    return redirect(url_for('user_dashboard'))
        
        return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    username = session.get('username')
    if username:
        log_action(username, 'Logged out')
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@requires_auth
def user_dashboard():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))
    
    username = session['username']
    users = load_json(USERS_FILE)
    referrals = load_json(REFERRALS_FILE)
    
    user_data = None
    if 'users' in users:
        for user in users['users']:
            if user['username'] == username:
                user_data = user
                break
    
    if not user_data:
        return redirect(url_for('logout'))
    
    user_referrals = []
    if 'referrals' in referrals:
        user_referrals = [ref for ref in referrals['referrals'] if ref.get('referrer') == username]
    
    return render_template('user_dashboard.html', user=user_data, referrals=user_referrals)

@app.route('/admin')
@requires_admin
def admin_dashboard():
    users = load_json(USERS_FILE)
    referrals = load_json(REFERRALS_FILE)
    
    total_users = len(users.get('users', []))
    total_referrals = len(referrals.get('referrals', []))
    pending_referrals = len([r for r in referrals.get('referrals', []) if r.get('status') == 'Pending'])
    converted_referrals = len([r for r in referrals.get('referrals', []) if r.get('status') == 'Converted'])
    
    stats = {
        'total_users': total_users,
        'total_referrals': total_referrals,
        'pending_referrals': pending_referrals,
        'converted_referrals': converted_referrals
    }
    
    return render_template('admin_dashboard.html', stats=stats)

# API Endpoints for Referral Management
@app.route('/api/referrals', methods=['GET', 'POST'])
@requires_auth
def manage_referrals():
    if request.method == 'POST':
        data = request.json
        username = session['username']
        
        # Validate required fields
        required_fields = ['name', 'phone', 'city', 'relationship', 'qualification', 'course_interested']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check for duplicates
        referrals = load_json(REFERRALS_FILE)
        if 'referrals' not in referrals:
            referrals['referrals'] = []
        
        for ref in referrals['referrals']:
            if (ref.get('name').lower() == data['name'].lower() and 
                ref.get('phone') == data['phone']) or \
               (data.get('email') and ref.get('email') == data.get('email')):
                return jsonify({'error': 'Duplicate referral found'}), 400
        
        # Generate new referral ID
        ref_id = f"ref_{len(referrals['referrals']) + 1:03d}"
        
        # Get user's counsellor
        users = load_json(USERS_FILE)
        counsellor_id = ''
        for user in users.get('users', []):
            if user['username'] == username:
                counsellor_id = user.get('counsellor_id', '')
                break
        
        new_referral = {
            'id': ref_id,
            'referrer': username,
            'counsellor_id': counsellor_id,
            'name': data['name'],
            'city': data['city'],
            'relationship': data['relationship'],
            'qualification': data['qualification'],
            'course_interested': data['course_interested'],
            'phone': data['phone'],
            'email': data.get('email', ''),
            'status': 'Pending',
            'admission_amount': 0,
            'points_awarded': 50,
            'created_date': datetime.now().isoformat(),
            'updated_date': datetime.now().isoformat()
        }
        
        referrals['referrals'].append(new_referral)
        save_json(REFERRALS_FILE, referrals)
        
        # Update user points and referral list
        users = load_json(USERS_FILE)
        for user in users.get('users', []):
            if user['username'] == username:
                user['points'] += 50
                user['referrals'].append(ref_id)
                break
        save_json(USERS_FILE, users)
        
        log_action(username, f'Added referral {ref_id} - {data["name"]}')
        return jsonify({'success': True, 'referral_id': ref_id})
    
    # GET request - return user's referrals
    username = session['username']
    referrals = load_json(REFERRALS_FILE)
    user_referrals = [ref for ref in referrals.get('referrals', []) if ref.get('referrer') == username]
    return jsonify(user_referrals)

@app.route('/api/admin/referrals', methods=['GET', 'PUT'])
@requires_admin
def admin_manage_referrals():
    referrals = load_json(REFERRALS_FILE)
    
    if request.method == 'PUT':
        data = request.json
        ref_id = data.get('id')
        new_status = data.get('status')
        admission_amount = data.get('admission_amount', 0)
        
        for ref in referrals.get('referrals', []):
            if ref['id'] == ref_id:
                old_status = ref['status']
                ref['status'] = new_status
                ref['updated_date'] = datetime.now().isoformat()
                
                # Update points based on status change
                users = load_json(USERS_FILE)
                referrer = ref['referrer']
                
                for user in users.get('users', []):
                    if user['username'] == referrer:
                        if new_status == 'Converted' and old_status != 'Converted':
                            conversion_points = 250 + int(admission_amount * 0.01)
                            user['points'] += conversion_points
                            ref['points_awarded'] += conversion_points
                            ref['admission_amount'] = admission_amount
                            log_action('admin', f'Converted referral {ref_id} - added {conversion_points} points to {referrer}')
                        elif new_status == 'Rejected' and old_status != 'Rejected':
                            user['points'] = max(0, user['points'] - ref.get('points_awarded', 50))
                            log_action('admin', f'Rejected referral {ref_id} - revoked points from {referrer}')
                        break
                
                save_json(USERS_FILE, users)
                break
        
        save_json(REFERRALS_FILE, referrals)
        return jsonify({'success': True})
    
    return jsonify(referrals.get('referrals', []))

@app.route('/api/admin/counsellors', methods=['GET', 'POST', 'DELETE'])
@requires_admin
def admin_manage_counsellors():
    counsellors = load_json(COUNSELLORS_FILE)
    
    if request.method == 'POST':
        data = request.json
        
        # Validate required fields
        if not data.get('name') or not data.get('email'):
            return jsonify({'error': 'Name and Email are required'}), 400
            
        if 'counsellors' not in counsellors:
            counsellors['counsellors'] = []
            
        # Check for duplicates
        for counsellor in counsellors['counsellors']:
            if counsellor['email'] == data['email']:
                return jsonify({'error': 'Counsellor with this email already exists'}), 400
        
        new_counsellor = {
            'id': f"counsellor_{len(counsellors['counsellors']) + 1:03d}",
            'name': data['name'],
            'email': data['email'],
            'phone': data.get('phone', ''),
            'created_date': datetime.now().isoformat()
        }
        
        counsellors['counsellors'].append(new_counsellor)
        save_json(COUNSELLORS_FILE, counsellors)
        
        log_action('admin', f'Added counsellor {data["name"]}')
        return jsonify({'success': True, 'counsellor': new_counsellor})
        
    elif request.method == 'DELETE':
        counsellor_id = request.json.get('id')
        counsellors['counsellors'] = [c for c in counsellors.get('counsellors', []) if c['id'] != counsellor_id]
        save_json(COUNSELLORS_FILE, counsellors)
        log_action('admin', f'Deleted counsellor {counsellor_id}')
        return jsonify({'success': True})
        
    return jsonify(counsellors.get('counsellors', []))

@app.route('/api/admin/users', methods=['GET', 'POST', 'PUT', 'DELETE'])
@requires_admin
def admin_manage_users():
    users = load_json(USERS_FILE)
    
    if request.method == 'POST':
        data = request.json
        
        # Validate password
        if not validate_password(data.get('password', '')):
            return jsonify({'error': 'Password must be 8+ characters with at least 1 uppercase and alphanumeric'}), 400
        
        # Check for duplicate username
        for user in users.get('users', []):
            if user['username'] == data['username']:
                return jsonify({'error': 'Username already exists'}), 400
        
        new_user = {
            'username': data['username'],
            'password': data['password'],
            'name': data['name'],
            'tier': 'Bronze',
            'points': 0,
            'referrals': [],
            'email': data.get('email', ''),
            'phone': data.get('phone', ''),
            'counsellor_id': data.get('counsellor_id', ''),
            'created_date': datetime.now().isoformat()
        }
        
        if 'users' not in users:
            users['users'] = []
        users['users'].append(new_user)
        save_json(USERS_FILE, users)
        
        log_action('admin', f'Created user {data["username"]}')
        return jsonify({'success': True})
    
    elif request.method == 'PUT':
        data = request.json
        username = data.get('username')
        
        for user in users.get('users', []):
            if user['username'] == username:
                if 'password' in data and data['password']:
                    if not validate_password(data['password']):
                        return jsonify({'error': 'Invalid password format'}), 400
                    user['password'] = data['password']
                    log_action('admin', f'Reset password for {username}')
                
                if 'points' in data:
                    old_points = user['points']
                    user['points'] = data['points']
                    log_action('admin', f'Updated points for {username} from {old_points} to {data["points"]}')
                
                # Update tier based on points
                user['tier'] = calculate_tier(user['points'])
                break
        
        save_json(USERS_FILE, users)
        return jsonify({'success': True})
    
    elif request.method == 'DELETE':
        username = request.json.get('username')
        users['users'] = [u for u in users.get('users', []) if u['username'] != username]
        save_json(USERS_FILE, users)
        log_action('admin', f'Deleted user {username}')
        return jsonify({'success': True})
    
    return jsonify(users.get('users', []))

@app.route('/api/admin/upload/users', methods=['POST'])
@requires_admin
def upload_users_csv():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    users = load_json(USERS_FILE)
    if 'users' not in users:
        users['users'] = []
        
    errors = []
    success_count = 0
    
    try:
        csv_data = file.read().decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(csv_data))
        
        for row_num, row in enumerate(csv_reader, start=2):
            try:
                # Validate required fields
                required_fields = ['username', 'password', 'name']
                missing_fields = [field for field in required_fields if not row.get(field, '').strip()]
                
                if missing_fields:
                    errors.append(f'Row {row_num}: Missing fields: {", ".join(missing_fields)}')
                    continue
                
                username = row['username'].strip()
                password = row['password'].strip()
                
                # Validate password
                if not validate_password(password):
                    errors.append(f'Row {row_num}: Password for {username} does not meet security requirements')
                    continue
                
                # Check for duplicates
                duplicate_found = False
                for user in users['users']:
                    if user['username'] == username:
                        errors.append(f'Row {row_num}: Username {username} already exists')
                        duplicate_found = True
                        break
                
                if duplicate_found:
                    continue
                
                new_user = {
                    'username': username,
                    'password': password,
                    'name': row['name'].strip(),
                    'tier': 'Bronze',
                    'points': 0,
                    'referrals': [],
                    'email': row.get('email', '').strip(),
                    'phone': row.get('phone', '').strip(),
                    'counsellor_id': row.get('counsellor_id', '').strip(),
                    'created_date': datetime.now().isoformat()
                }
                
                users['users'].append(new_user)
                success_count += 1
                
            except Exception as e:
                errors.append(f'Row {row_num}: Error processing row - {str(e)}')
        
        if success_count > 0:
            save_json(USERS_FILE, users)
            log_action('admin', f'Bulk user upload completed: {success_count} users created')
        
        return jsonify({
            'success': True,
            'successful_imports': success_count,
            'errors': errors
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing CSV file: {str(e)}'}), 400

@app.route('/api/upload/csv', methods=['POST'])
@requires_auth
def upload_csv():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    username = session['username']
    referrals = load_json(REFERRALS_FILE)
    users = load_json(USERS_FILE)
    
    if 'referrals' not in referrals:
        referrals['referrals'] = []
    
    errors = []
    success_count = 0
    
    try:
        csv_data = file.read().decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(csv_data))
        
        for row_num, row in enumerate(csv_reader, start=2):
            try:
                # Validate required fields
                required_fields = ['name', 'phone', 'city', 'relationship', 'qualification', 'course_interested']
                missing_fields = [field for field in required_fields if not row.get(field, '').strip()]
                
                if missing_fields:
                    errors.append(f'Row {row_num}: Missing fields: {", ".join(missing_fields)}')
                    continue
                
                # Check for duplicates
                duplicate_found = False
                for ref in referrals['referrals']:
                    if (ref.get('name', '').lower() == row['name'].lower() and 
                        ref.get('phone') == row['phone']) or \
                       (row.get('email', '').strip() and ref.get('email') == row.get('email', '').strip()):
                        errors.append(f'Row {row_num}: Duplicate referral found for {row["name"]}')
                        duplicate_found = True
                        break
                
                if duplicate_found:
                    continue
                
                # Generate new referral ID
                ref_id = f"ref_{len(referrals['referrals']) + 1:03d}"
                
                # Get user's counsellor
                counsellor_id = ''
                for user in users.get('users', []):
                    if user['username'] == username:
                        counsellor_id = user.get('counsellor_id', '')
                        break

                new_referral = {
                    'id': ref_id,
                    'referrer': username,
                    'counsellor_id': counsellor_id,
                    'name': row['name'].strip(),
                    'city': row['city'].strip(),
                    'relationship': row['relationship'].strip(),
                    'qualification': row['qualification'].strip(),
                    'course_interested': row['course_interested'].strip(),
                    'phone': row['phone'].strip(),
                    'email': row.get('email', '').strip(),
                    'status': 'Pending',
                    'admission_amount': 0,
                    'points_awarded': 50,
                    'created_date': datetime.now().isoformat(),
                    'updated_date': datetime.now().isoformat()
                }
                
                referrals['referrals'].append(new_referral)
                success_count += 1
                
                # Update user points and referral list
                for user in users.get('users', []):
                    if user['username'] == username:
                        user['points'] += 50
                        user['referrals'].append(ref_id)
                        break
                
            except Exception as e:
                errors.append(f'Row {row_num}: Error processing row - {str(e)}')
        
        save_json(REFERRALS_FILE, referrals)
        save_json(USERS_FILE, users)
        
        log_action(username, f'CSV upload completed: {success_count} successful, {len(errors)} errors')
        
        return jsonify({
            'success': True,
            'successful_imports': success_count,
            'errors': errors
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing CSV file: {str(e)}'}), 400

def calculate_tier(points):
    if points >= 50000:
        return 'Diamond'
    elif points >= 25000:
        return 'Gold'
    elif points >= 10000:
        return 'Silver'
    else:
        return 'Bronze'

@app.route('/api/tier-benefits')
@requires_auth
def get_tier_benefits():
    tier_benefits = {
        'Bronze': {'points_needed': 0, 'free_courses': 0, 'discount': 0, 'referral_bonus': 5},
        'Silver': {'points_needed': 10000, 'free_courses': 1, 'discount': 2, 'referral_bonus': 5},
        'Gold': {'points_needed': 25000, 'free_courses': 2, 'discount': 4, 'referral_bonus': 6},
        'Diamond': {'points_needed': 50000, 'free_courses': 'All', 'discount': 6, 'referral_bonus': 10}
    }
    return jsonify(tier_benefits)

@app.route('/api/reports/<report_type>')
@requires_admin
def generate_report(report_type):
    referrals = load_json(REFERRALS_FILE)
    users = load_json(USERS_FILE)
    counsellors = load_json(COUNSELLORS_FILE)
    
    # Create mappings
    user_map = {u['username']: u for u in users.get('users', [])}
    counsellor_map = {c['id']: c['name'] for c in counsellors.get('counsellors', [])}
    
    if report_type == 'weekly':
        week_ago = datetime.now() - timedelta(days=7)
        filtered_referrals = [
            ref for ref in referrals.get('referrals', [])
            if datetime.fromisoformat(ref['created_date'].replace('Z', '+00:00')) >= week_ago
        ]
    elif report_type == 'monthly':
        month_ago = datetime.now() - timedelta(days=30)
        filtered_referrals = [
            ref for ref in referrals.get('referrals', [])
            if datetime.fromisoformat(ref['created_date'].replace('Z', '+00:00')) >= month_ago
        ]
    elif report_type == 'pending':
        filtered_referrals = [
            ref for ref in referrals.get('referrals', [])
            if ref.get('status') == 'Pending'
        ]
    else:
        filtered_referrals = referrals.get('referrals', [])
    
    # Generate CSV report
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Referral ID', 'Referrer Username', 'Referrer Name', 'Counsellor', 'Name', 'Phone', 'Email', 'Status', 'Points', 'Date'])
    
    for ref in filtered_referrals:
        referrer_username = ref['referrer']
        referrer_data = user_map.get(referrer_username, {})
        referrer_name = referrer_data.get('name', 'Unknown')
        
        # Get counsellor name
        # First try from referral object
        counsellor_id = ref.get('counsellor_id')
        # If not in referral (legacy data), try from referrer user
        if not counsellor_id:
            counsellor_id = referrer_data.get('counsellor_id')
            
        counsellor_name = counsellor_map.get(counsellor_id, 'Unassigned')
        
        writer.writerow([
            ref['id'],
            referrer_username,
            referrer_name,
            counsellor_name,
            ref['name'],
            ref['phone'],
            ref.get('email', ''),
            ref['status'],
            ref['points_awarded'],
            ref['created_date']
        ])
    
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'{report_type}_referrals_report.csv'
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)