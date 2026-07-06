from flask import Flask, request, render_template, flash, redirect, url_for, jsonify
import os
import hashlib
import sqlite3
from datetime import datetime
from werkzeug.utils import secure_filename
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['QUARANTINE_FOLDER'] = 'quarantine'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Malware hash database (SHA-256)
MALWARE_HASHES = {
    '275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f',  # EICAR test file
    'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',  # Empty file
    # Add more known malware hashes here
}

# Malware signatures (simple string patterns)
MALWARE_SIGNATURES = [
    b'X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*',  # EICAR
    b'eval(',
    b'exec(',
    b'<script>alert(',
    b'javascript:',
]

def init_database():
    """Initialize SQLite database for logging"""
    conn = sqlite3.connect('database/scan_logs.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scan_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            file_hash TEXT NOT NULL,
            scan_result TEXT NOT NULL,
            file_size INTEGER,
            ip_address TEXT
        )
    ''')
    conn.commit()
    conn.close()

def calculate_file_hash(file_path):
    """Calculate SHA-256 hash of a file"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()

def signature_scan(file_path):
    """Perform signature-based malware scanning"""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
            for signature in MALWARE_SIGNATURES:
                if signature in content:
                    return True, f"Malicious signature detected"
        return False, "No malicious signatures found"
    except Exception as e:
        return False, f"Error during signature scan: {str(e)}"

def hash_scan(file_hash):
    """Check if file hash matches known malware hashes"""
    if file_hash in MALWARE_HASHES:
        return True, "File hash matches known malware"
    return False, "File hash not in malware database"

def log_scan_result(filename, file_hash, scan_result, file_size, ip_address):
    """Log scan results to database"""
    conn = sqlite3.connect('database/scan_logs.db')
    cursor = conn.cursor()
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        INSERT INTO scan_logs (filename, timestamp, file_hash, scan_result, file_size, ip_address)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (filename, timestamp, file_hash, scan_result, file_size, ip_address))
    conn.commit()
    conn.close()

def allowed_file(filename):
    """Check if file extension is allowed"""
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'zip'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main upload page"""
    return render_template('upload.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and scanning"""
    if 'file' not in request.files:
        flash('No file selected')
        return redirect(request.url)
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        temp_path = os.path.abspath(f'temp_{filename}')
        file.save(temp_path)
        
        # Calculate file hash
        file_hash = calculate_file_hash(temp_path)
        file_size = os.path.getsize(temp_path)
        client_ip = request.environ.get('HTTP_X_REAL_IP', request.remote_addr)
        
        # Perform scans
        hash_malware, hash_msg = hash_scan(file_hash)
        sig_malware, sig_msg = signature_scan(temp_path)
        
        is_malware = hash_malware or sig_malware
        scan_result = "MALWARE DETECTED" if is_malware else "SAFE"
        
        if is_malware:
            # Move to quarantine
            quarantine_path = os.path.abspath(os.path.join(app.config['QUARANTINE_FOLDER'], filename))
            os.rename(temp_path, quarantine_path)
            result_msg = f"MALWARE DETECTED - File quarantined. {hash_msg if hash_malware else sig_msg}"
        else:
            # Move to safe uploads
            upload_path = os.path.abspath(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            os.rename(temp_path, upload_path)
            result_msg = "SAFE - File uploaded successfully"
        
        # Log the result
        log_scan_result(filename, file_hash, scan_result, file_size, client_ip)
        
        return render_template('result.html', 
                             filename=filename, 
                             result=scan_result, 
                             message=result_msg,
                             file_hash=file_hash)
    else:
        flash('File type not allowed')
        return redirect(request.url)

@app.route('/logs')
def view_logs():
    """View scan logs"""
    conn = sqlite3.connect('database/scan_logs.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM scan_logs ORDER BY timestamp DESC LIMIT 50')
    logs = cursor.fetchall()
    conn.close()
    return render_template('logs.html', logs=logs)

@app.route('/api/scan-stats')
def scan_stats():
    """API endpoint for scan statistics"""
    conn = sqlite3.connect('database/scan_logs.db')
    cursor = conn.cursor()
    cursor.execute('SELECT scan_result, COUNT(*) FROM scan_logs GROUP BY scan_result')
    stats = dict(cursor.fetchall())
    conn.close()
    return jsonify(stats)

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['QUARANTINE_FOLDER'], exist_ok=True)
    os.makedirs('database', exist_ok=True)
    
    # Initialize database
    init_database()
    
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)