# 🔐 SecureFile Storage System

A robust and secure web application for file encryption and decryption using AES, RSA, Blowfish, and Hybrid encryption algorithms. The system also includes user authentication via **email OTP verification**, secure login, and security measures such as **file deletion after 3 failed decryption attempts**.

---

## 🚀 Features

- 🔐 **Encrypt & Decrypt Any File**
  - Supports `.txt`, `.pdf`, `.docx`, `.jpg`, `.png`, `.mp4`, etc.
  - Encryption algorithms:
    - **AES (Advanced Encryption Standard)**
    - **RSA (Rivest–Shamir–Adleman)**
    - **Blowfish**
    - **Hybrid** (combines symmetric & asymmetric encryption)

- 👨‍💻 **User Authentication**
  - Email-based **OTP verification** during registration
  - Secure **sign-in system**
  - Individual user dashboard

- 🧠 **Smart Security Logic**
  - If a user enters the wrong decryption PIN **3 times**, the file is **automatically deleted** for protection.

- 📁 Files are stored **locally** and replaced upon encryption/decryption, ensuring no unencrypted copy remains.

---

## 🔧 Technologies Used

- **Backend:** Django
- **Frontend:** HTML, CSS, JavaScript
- **Encryption Libraries:** `pycryptodome`, `cryptography`, `rsa`
- **Email OTP:** Python `smtplib`
- **Database:** SQLite (Django ORM)

---

## 🛡️ Encryption Algorithms

| Algorithm | Type     | Use Case                                     |
|----------|----------|-----------------------------------------------|
| AES      | Symmetric | Fast, suitable for large files               |
| RSA      | Asymmetric | Secure key exchange and small files         |
| Blowfish | Symmetric | Lightweight, fast, good for small-medium files |
| Hybrid   | Symmetric + Asymmetric | Combines AES + RSA for best performance and security |

---

## 🧪 Workflow

1. **Register** with your email and password
2. **Verify** your email with the OTP sent to your inbox
3. **Sign in** to your dashboard
4. Upload a file → Select encryption method → **Encrypt**
5. To decrypt:
   - Provide the correct PIN
   - If entered incorrectly **3 times**, the file will be **deleted**
6. Successfully decrypted files are restored in their original location

---

## 📽 Demo

https://github.com/user-attachments/assets/c28105cb-6b3e-42b8-8f5a-2759f253e33c

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Git

### Step 1: Clone the Repository
```bash
git clone https://github.com/your-username/SecureFileStorageSystem-.git
cd SecureFileStorageSystem-
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python3 -m venv my_env

# Activate virtual environment
# On Linux/macOS:
source my_env/bin/activate
# On Windows:
# my_env\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Database Setup
```bash
# Apply database migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### Step 5: Configure Email Settings
Edit `project2/settings.py` and configure your email settings:

```python
# Email configuration for OTP
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # Change to your email provider
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'  # Use app password for Gmail
```

### Step 6: Run the Server
```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

---

## 📂 Project Structure

```
SecureFileStorageSystem-/
├── file_crypto/                 # Main app for file encryption/decryption
│   ├── models.py               # Database models
│   ├── views.py                # Business logic
│   ├── forms.py                # Django forms
│   ├── urls.py                 # URL routing
│   ├── aes_crypto.py           # AES encryption implementation
│   ├── rsa_crypto.py           # RSA encryption implementation
│   ├── blowfish_crypto.py      # Blowfish encryption implementation
│   ├── hybrid_crypto.py        # Hybrid encryption implementation
│   └── keys/                   # RSA key storage
├── securefile/                 # User authentication app
├── templates/                  # HTML templates
│   ├── index.html              # Home page
│   ├── register.html           # User registration
│   ├── signin.html             # User login
│   ├── dashboard.html          # User dashboard
│   ├── encrypt.html            # File encryption page
│   ├── decrypt.html            # File decryption page
│   └── history.html            # Encryption/decryption history
├── assets/                     # Static files (CSS, JS, images)
├── media/                      # Uploaded and processed files
├── project2/                   # Django project settings
└── requirements.txt            # Python dependencies
```

---

## 🎯 Usage Guide

### 1. User Registration
- Navigate to `/register`
- Enter email and password
- Verify your email with the OTP sent to your inbox
- You'll be automatically redirected to the dashboard

### 2. File Encryption
- Go to dashboard and click "Encrypt File"
- Upload your file
- Select encryption algorithm (AES, RSA, Blowfish, or Hybrid)
- Set a PIN for decryption
- Click "Encrypt" - the encrypted file will download automatically

### 3. File Decryption
- Go to dashboard and click "Decrypt File"
- Upload the encrypted file
- Enter the correct PIN
- Click "Decrypt" - the decrypted file will download automatically
- ⚠️ **Warning:** 3 wrong PIN attempts will delete the file permanently

### 4. History Management
- View all your encrypted and decrypted files in the "History" section
- Switch between "Encrypted" and "Decrypted" tabs
- Download files directly from history
- Decrypt encrypted files from the history page

---

## 🔧 Features in Detail

### Auto-Download
- Files automatically download after successful encryption/decryption
- No manual download steps required

### History Tracking
- Complete history of all file operations
- Tabbed interface for encrypted and decrypted files
- Download and decrypt options available from history

### Security Features
- 3-strike deletion policy for wrong PIN attempts
- Secure file storage with proper naming conventions
- OTP-based email verification
- Session-based user authentication

---

## 🚨 Troubleshooting

### Common Issues

1. **Virtual Environment Activation Issues**
   ```bash
   # Make sure you're using the correct command for your OS
   # Linux/macOS: source my_env/bin/activate
   # Windows: my_env\Scripts\activate
   ```

2. **Database Migration Errors**
   ```bash
   # Reset migrations if needed
   python manage.py makemigrations --empty file_crypto
   python manage.py migrate
   ```

3. **Email OTP Not Working**
   - Check your email provider settings
   - For Gmail, use App Passwords instead of regular password
   - Ensure 2FA is enabled for Gmail App Passwords

4. **File Upload Issues**
   - Check media folder permissions
   - Ensure MEDIA_ROOT is properly configured in settings.py

5. **Static Files Not Loading**
   ```bash
   python manage.py collectstatic
   ```

### Development Mode
```bash
# Run with debug mode (for development only)
python manage.py runserver --settings=project2.settings
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Create a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Developer

**Pratik** - Full Stack Developer

---

## 🙏 Acknowledgments

- Django Community for the excellent web framework
- Cryptography libraries for secure encryption implementations
- Bootstrap for responsive UI components

---


