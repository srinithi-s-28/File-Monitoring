# Configuration file for Secure File Upload System

# Security Settings
SECRET_KEY = 'your-secret-key-change-in-production'
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 
    'doc', 'docx', 'zip', 'csv', 'xlsx'
}

# Known malware SHA-256 hashes (add more as needed)
MALWARE_HASHES = {
    # EICAR test file hash
    '275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f',
    # Empty file hash (sometimes used maliciously)
    'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
    # Add more known malware hashes here
}

# Malware signatures (byte patterns to detect)
MALWARE_SIGNATURES = [
    b'X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*',
    b'eval(',
    b'exec(',
    b'<script>alert(',
    b'javascript:',
    b'cmd.exe',
    b'powershell',
]

# Server settings
HOST = '0.0.0.0'
PORT = 5000
DEBUG = True  # Set to False in production