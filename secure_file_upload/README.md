# Secure File Upload and Malware Detection System

## Project Overview

This is a beginner-friendly cybersecurity project that demonstrates file upload security and malware detection techniques. The system provides a web interface for uploading files and automatically scans them for malware using multiple detection methods.

## Features

- **Web Interface**: Clean Flask-based upload interface
- **Dual Detection**: SHA-256 hash comparison + signature-based scanning
- **EICAR Support**: Detects the standard EICAR test string
- **Quarantine System**: Automatically isolates malicious files
- **Logging**: SQLite database logging with timestamps and results
- **File Validation**: Restricts file types and sizes
- **Real-time Results**: Immediate feedback on upload safety

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Browser   │───▶│   Flask App      │───▶│   File Scanner  │
│                 │    │   (app.py)       │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │   SQLite DB      │    │   File Storage  │
                       │   (scan_logs.db) │    │   uploads/      │
                       └──────────────────┘    │   quarantine/   │
                                               └─────────────────┘
```

## Setup Instructions

### 1. Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### 2. Installation

```bash
# Clone or download the project
cd secure_file_upload

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

### 3. Access the Application
- Open your web browser
- Navigate to: http://localhost:5000
- Start uploading files for scanning

## Project Structure

```
secure_file_upload/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── database/             # SQLite database storage
│   └── scan_logs.db      # Auto-created on first run
├── uploads/              # Safe files storage
├── quarantine/           # Malicious files storage
├── templates/            # HTML templates
│   ├── upload.html       # Main upload page
│   ├── result.html       # Scan results page
│   └── logs.html         # Logs viewing page
└── tests/                # Test files
    ├── eicar.txt         # EICAR test file (malware)
    ├── safe_file.txt     # Clean test file
    └── suspicious_file.txt # Signature-based detection test
```

## Testing the System

### Test Files Provided:

1. **safe_file.txt** - Clean file (should show "SAFE")
2. **eicar.txt** - EICAR test string (should show "MALWARE DETECTED")
3. **suspicious_file.txt** - Contains JavaScript signature (should show "MALWARE DETECTED")

### Test Scenarios:

1. **Upload Safe File**: Upload `safe_file.txt` → Should be marked as SAFE
2. **Upload EICAR**: Upload `eicar.txt` → Should be quarantined as malware
3. **Upload Suspicious**: Upload `suspicious_file.txt` → Should be detected by signature scan
4. **View Logs**: Check `/logs` to see all scan history
5. **File Size Test**: Try uploading a file larger than 16MB → Should be rejected

## Security Features Explained

### 1. Hash-Based Detection
- Calculates SHA-256 hash of uploaded files
- Compares against known malware hash database
- Instant detection of known threats

### 2. Signature-Based Scanning
- Scans file content for malicious patterns
- Detects EICAR test string
- Identifies suspicious JavaScript/code patterns

### 3. File Validation
- Restricts allowed file extensions
- Enforces maximum file size limits
- Uses secure filename handling

### 4. Quarantine System
- Malicious files moved to quarantine folder
- Safe files stored in uploads folder
- Prevents accidental execution

## Module Descriptions

### app.py (Main Application)
- **Flask Routes**: Handles web requests and file uploads
- **Scanning Engine**: Implements hash and signature detection
- **Database Operations**: Logs all scan results
- **File Management**: Handles safe storage and quarantine

### Templates (Web Interface)
- **upload.html**: Main file upload interface
- **result.html**: Displays scan results with file info
- **logs.html**: Shows historical scan data

### Database Schema
```sql
scan_logs (
    id INTEGER PRIMARY KEY,
    filename TEXT,
    timestamp TEXT,
    file_hash TEXT,
    scan_result TEXT,
    file_size INTEGER,
    ip_address TEXT
)
```

## Configuration Options

Edit `app.py` to customize:
- `MALWARE_HASHES`: Add known malware SHA-256 hashes
- `MALWARE_SIGNATURES`: Add suspicious byte patterns
- `ALLOWED_EXTENSIONS`: Modify allowed file types
- `MAX_CONTENT_LENGTH`: Change maximum file size

## Security Considerations

- Change the SECRET_KEY in production
- Run behind a reverse proxy (nginx/Apache)
- Implement rate limiting for uploads
- Regular database backups
- Monitor quarantine folder

## Troubleshooting

### Common Issues:
1. **Port 5000 in use**: Change port in `app.run(port=5001)`
2. **Permission errors**: Ensure write access to project directory
3. **Database locked**: Close any open database connections

### Logs Location:
- Application logs: Console output
- Scan logs: SQLite database (`/logs` endpoint)
- File locations: `uploads/` and `quarantine/` folders

## Educational Value

This project demonstrates:
- Web application security principles
- File upload vulnerabilities and mitigations
- Malware detection techniques
- Database logging and audit trails
- Secure file handling practices

Perfect for cybersecurity students and professionals learning about:
- OWASP Top 10 (Unrestricted File Upload)
- Malware analysis basics
- Web application security
- Python security programming