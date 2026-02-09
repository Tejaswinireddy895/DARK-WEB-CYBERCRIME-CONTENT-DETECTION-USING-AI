# FIR Feature - Quick Setup Guide

This guide will help you set up the FIR (First Information Report) Auto-Generation feature with email and SMS notifications.

## Prerequisites
- Python 3.11 with project dependencies installed
- Node.js 18+ with frontend dependencies
- An email account (Gmail recommended)
- SMS provider account (Twilio or AWS SNS - optional)

## Step 1: Backend FIR Module Setup

The FIR module is already installed at:
- **Backend:** `src/intelligence/fir_generator.py`
- **API Endpoints:** Added to `api/main.py`

### Verify Installation
```bash
cd "Dark Web Cyber Crime Content Detection Using AI"
.venv\Scripts\Activate.ps1

# Test FIR module
python -c "from src.intelligence.fir_generator import fir_generator; print('✓ FIR Generator loaded successfully')"
```

## Step 2: Configure Email Notifications

### For Gmail (Recommended)

1. **Enable App Passwords:**
   - Go to https://myaccount.google.com/security
   - Enable "2-Step Verification" if not already enabled
   - Go to App Passwords (under Security)
   - Select "Mail" and "Windows Computer"
   - Generate and copy the 16-character password

2. **Update Configuration:**
   Open `src/intelligence/fir_generator.py` and find the email functions:

   ```python
   # Line ~115 in _send_email_otp method
   sender_email = "your-email@gmail.com"  # Replace with your Gmail
   sender_password = "xxxx xxxx xxxx xxxx"  # Paste 16-char app password
   
   # Line ~173 in _send_email_notification method
   sender_email = "your-email@gmail.com"  # Replace with your Gmail
   sender_password = "xxxx xxxx xxxx xxxx"  # Paste 16-char app password
   ```

3. **Test Email:**
   ```bash
   python -c "
   from src.intelligence.fir_generator import fir_generator
   result = fir_generator.send_otp(
       email='test@example.com',
       name='Test User',
       notification_method='email'
   )
   print(result)
   "
   ```

### For Other Email Providers

Update the SMTP settings:
```python
# Replace in _send_email_otp and _send_email_notification:
SMTP_HOST = "mx.provider.com"  # Your provider's SMTP server
SMTP_PORT = 587  # Usually 587 for TLS, 465 for SSL
sender_email = "your-email@provider.com"
sender_password = "your-password"
```

## Step 3: Configure SMS Notifications (Optional)

### Using Twilio

1. **Create Account:**
   - Sign up at https://www.twilio.com
   - Get your Account SID and Auth Token
   - Get a Twilio phone number

2. **Install Twilio:**
   ```bash
   pip install twilio
   ```

3. **Update Configuration:**
   Open `src/intelligence/fir_generator.py` and update the `_send_sms_otp` method:

   ```python
   from twilio.rest import Client
   
   # Around line 140
   def _send_sms_otp(self, phone: str, name: str, otp: str):
       TWILIO_ACCOUNT_SID = "your_account_sid"
       TWILIO_AUTH_TOKEN = "your_auth_token"
       TWILIO_PHONE = "+1234567890"  # Your Twilio number
       
       client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
       message = f"Hello {name}, your FIR verification OTP is: {otp}. Valid for 5 minutes."
       client.messages.create(
           to=phone,
           from_=TWILIO_PHONE,
           body=message
       )
   ```

4. **Test SMS:**
   ```bash
   python -c "
   from src.intelligence.fir_generator import fir_generator
   result = fir_generator.send_otp(
       phone='+1234567890',
       name='Test User',
       notification_method='sms'
   )
   print(result)
   "
   ```

### Using AWS SNS

1. **Install AWS SDK:**
   ```bash
   pip install boto3
   ```

2. **Configure AWS Credentials:**
   Follow AWS documentation for credentials setup

3. **Update Configuration:**
   ```python
   import boto3
   
   def _send_sms_otp(self, phone: str, name: str, otp: str):
       sns = boto3.client('sns', region_name='us-east-1')
       message = f"Hello {name}, your FIR verification OTP is: {otp}."
       sns.publish(
           PhoneNumber=phone,
           Message=message
       )
   ```

## Step 4: Set Up FIR Storage Directory

The system automatically creates the FIR storage directory:

```bash
# Verify directory is created
dir data\fir_reports\

# If not, create manually:
mkdir data\fir_reports
```

## Step 5: Verify PDF Generation (Optional)

For PDF generation, install reportlab:

```bash
pip install reportlab
```

If not installed, the system will fallback to text format.

## Step 6: Start the Application

### Terminal 1: Backend
```bash
cd "Dark Web Cyber Crime Content Detection Using AI"
.venv\Scripts\Activate.ps1
python -m uvicorn api.main:app --reload --port 8000
```

### Terminal 2: Frontend
```bash
cd "Dark Web Cyber Crime Content Detection Using AI\frontend-react"
npm run dev
```

### Expected Output

**Backend:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**Frontend:**
```
VITE v5.4.21  ready in 352 ms
➜  Local:   http://localhost:3001/
```

## Step 7: Test FIR Feature

1. **Open Frontend:**
   - Navigate to http://localhost:3001
   - Login or register

2. **Analyze Content:**
   - Go to "Threat Analyzer"
   - Enter test content (e.g., text containing "fullz ssn btc")
   - Click "Analyze" or use Advanced mode

3. **Generate FIR:**
   - Click "Auto-Generate FIR" button
   - Enter contact information
   - Click "Send OTP"
   - Check email/SMS for OTP
   - Enter OTP code
   - Review FIR preview
   - Click "Submit FIR"

4. **Verify Success:**
   - Should see success page with FIR ID
   - Check email/SMS for confirmation
   - FIR should be saved in `data/fir_reports/`

## Environment Variables (Optional)

Create a `.env` file in the root directory for production deployment:

```env
# Email Configuration
EMAIL_SENDER=your-email@gmail.com
EMAIL_PASSWORD=xxxx xxxx xxxx xxxx
EMAIL_SMTP_HOST=smtp.gmail.com
EMAIL_SMTP_PORT=465

# SMS Configuration (if using Twilio)
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# FIR Configuration
FIR_STORAGE_PATH=data/fir_reports
OTP_EXPIRY_MINUTES=5
```

Then update `fir_generator.py` to use these environment variables:

```python
import os
from dotenv import load_dotenv

load_dotenv()

sender_email = os.getenv("EMAIL_SENDER")
sender_password = os.getenv("EMAIL_PASSWORD")
```

## Troubleshooting

### OTP Not Sending
1. Check email configuration (correct email/password)
2. Check email account security settings
3. Look for error logs in console
4. Test SMTP connection manually:
   ```bash
   python
   >>> import smtplib
   >>> server = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=5)
   >>> server.login("email@gmail.com", "password")
   >>> print("✓ Email connection successful")
   ```

### FIR Not Saving
1. Verify `data/fir_reports/` directory exists and is writable
2. Check disk space availability
3. Review console logs for permission errors

### SMS Not Sending
1. Verify Twilio/AWS credentials are correct
2. Check account balance
3. Verify phone number format (with country code, e.g., +91)
4. Look for SMS provider logs/dashboard

### PDF Not Generating
1. Install reportlab: `pip install reportlab`
2. Verify write permissions
3. System will fallback to text format automatically

## API Endpoints Reference

```bash
# Send OTP
POST http://localhost:8000/fir/send-otp
Content-Type: application/json
{
  "email": "user@example.com",
  "phone": "+91 98765 43210",
  "name": "John Doe",
  "notification_method": "both"
}

# Verify OTP
POST http://localhost:8000/fir/verify-otp
Content-Type: application/json
{
  "email": "user@example.com",
  "otp": "123456",
  "analysis_data": { ... },
  "name": "John Doe",
  "notification_method": "both"
}

# Submit FIR
POST http://localhost:8000/fir/submit
Content-Type: application/json
{
  "fir_id": "FIR-20260207-A1B2C3",
  "fir_data": { ... },
  "contact_info": { ... }
}

# Download FIR
GET http://localhost:8000/fir/download/FIR-20260207-A1B2C3
```

## Support

For issues:
1. Check the FIR_FEATURE_DOCUMENTATION.md for detailed information
2. Review logs in console for error messages
3. Test each component independently
4. Verify all configuration is correct

---

**Setup Complete!** 🎉

You can now use the FIR Auto-Generation feature. Start the application and test with the above steps.

For more details, see [FIR_FEATURE_DOCUMENTATION.md](FIR_FEATURE_DOCUMENTATION.md)
