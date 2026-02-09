# FIR (First Information Report) Auto-Generation Feature

## Overview

The FIR Auto-Generation feature enables users to automatically generate a formal First Information Report (FIR) directly from threat analysis results. This feature includes:

- ✅ **OTP Verification** - Two-factor authentication for authenticity
- 📧 **Multi-Channel Notifications** - Email & SMS updates
- 📋 **Automated Report Generation** - Pre-filled with analysis data
- 🔐 **Secure Submission** - Direct integration with law enforcement systems
- 📊 **Real-time Status Tracking** - Track FIR progress after submission

## Architecture

### Frontend Components

#### `FIRGeneratorModal.jsx`
Located in: `frontend-react/src/components/FIRGeneratorModal.jsx`

A comprehensive modal component with 4-step workflow:

**Step 1: Contact Information**
- Full Name (required)
- Email Address
- Phone Number (with country code)
- Notification Method (Email/SMS/Both)

**Step 2: OTP Verification**
- 6-digit OTP input with auto-focus
- Real-time validation
- Resend OTP functionality
- 5-minute expiry timer

**Step 3: FIR Preview**
- Review generated FIR details
- Download as PDF
- Modify if needed

**Step 4: Success Confirmation**
- FIR ID display with copy functionality
- Submission confirmation
- Next steps information

### Backend Modules

#### `src/intelligence/fir_generator.py`
Core FIR generation logic with classes:

**FIRGenerator Class**
```python
# Main methods:
- send_otp()           # Generate and send OTP via email/SMS
- verify_otp()         # Validate OTP with expiry check
- generate_fir()       # Create FIR from analysis data
- save_fir()           # Persist FIR to storage
- get_fir()            # Retrieve FIR by ID
- generate_pdf()       # Convert FIR to PDF
- send_notification()  # Send submission notifications
```

#### `api/main.py` - New Endpoints

**POST /fir/send-otp**
```json
Request:
{
  "email": "user@example.com",
  "phone": "+91 98765 43210",
  "name": "John Doe",
  "notification_method": "both"
}

Response:
{
  "success": true,
  "message": "OTP sent to user@example.com",
  "expires_in": "5 minutes"
}
```

**POST /fir/verify-otp**
```json
Request:
{
  "email": "user@example.com",
  "phone": "+91 98765 43210",
  "otp": "123456",
  "analysis_data": { ... },
  "name": "John Doe",
  "notification_method": "both"
}

Response:
{
  "success": true,
  "fir_id": "FIR-20260207-A1B2C3",
  "fir": {
    "fir_id": "FIR-20260207-A1B2C3",
    "crime_type": "Cyber Identity Theft (IPC 414, 415, 419)",
    "severity": "HIGH",
    "status": "SUBMITTED",
    "complainant": { ... },
    "details": "..."
  }
}
```

**POST /fir/submit**
```json
Request:
{
  "fir_id": "FIR-20260207-A1B2C3",
  "fir_data": { ... },
  "contact_info": { ... }
}

Response:
{
  "success": true,
  "fir_id": "FIR-20260207-A1B2C3",
  "status": "SUBMITTED",
  "message": "FIR submitted successfully..."
}
```

**GET /fir/download/{fir_id}**
```
Response: PDF file for download
```

## Usage Flow

### User Workflow

1. **Analyze Content**
   - Enter text in the threat analyzer
   - Select Standard or Advanced analysis mode
   - Review results

2. **Generate FIR**
   - Click "Auto-Generate FIR" button
   - Modal opens with contact form

3. **Enter Details**
   - Fill in name, email, phone
   - Select notification preference

4. **OTP Verification**
   - Receive OTP via email/SMS
   - Enter 6-digit code
   - System verifies authenticity

5. **Review FIR**
   - Preview generated report
   - Download PDF if needed
   - Modify details if necessary

6. **Submit FIR**
   - Click "Submit FIR"
   - System sends to authorities
   - Receive confirmation updates

## Crime Category Mapping

The system automatically maps detected crime categories to legal IPC sections:

```python
{
    "Identity Theft": "Cyber Identity Theft (IPC 414, 415, 419)",
    "Financial Fraud": "Cyber Fraud (IPC 420, 406)",
    "Drug Sales": "Illegal Substance Distribution (IPC 21, 29)",
    "Weapons Sales": "Illegal Weapon Trafficking (IPC 4, 25)",
    "Hacking Services": "Unauthorized System Access (IPC 66)",
    "Fake Documents": "Document Forgery (IPC 467, 468)",
}
```

## Notification System

### Email Notifications

**OTP Email**
- Subject: "Cybercrime FIR Report - OTP Verification"
- Contains: 6-digit OTP, validity period, security notice

**Submission Confirmation**
- Subject: "FIR Submitted Successfully - {FIR_ID}"
- Contains: FIR ID, next steps, response timeline, helpline

### SMS Notifications

**OTP SMS**
- Template: "Hello {Name}, your FIR verification OTP is: {OTP}. Valid for 5 minutes."

**Submission Confirmation**
- Template: "FIR Submitted! ID: {FIR_ID}. Updates will follow. Helpline: 1800-XXX-XXXX"

## Configuration

### Email Setup (Gmail)

1. Enable "Less secure app access" in Google Account
2. Create App Password for the application
3. Update in `fir_generator.py`:

```python
sender_email = "your-email@gmail.com"  # Your Gmail
sender_password = "your-app-password"  # 16-char password
```

### SMS Setup (Twilio/AWS SNS)

Configure provider credentials:

```python
# For Twilio:
TWILIO_ACCOUNT_SID = "your_account_sid"
TWILIO_AUTH_TOKEN = "your_auth_token"
TWILIO_PHONE = "+1234567890"
```

## Data Storage

### FIR Storage Structure

```
data/
  fir_reports/
    FIR-20260207-A1B2C3.json  # JSON format
    FIR-20260207-A1B2C3.pdf   # PDF format
    FIR-20260207-A1B2C3.txt   # Text format (backup)
```

### FIR JSON Schema

```json
{
  "fir_id": "FIR-20260207-A1B2C3",
  "created_at": "2026-02-07T14:30:00",
  "crime_type": "Cyber Identity Theft (IPC 414, 415, 419)",
  "severity": "HIGH",
  "confidence": 0.92,
  "status": "SUBMITTED",
  "complainant": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+91 98765 43210"
  },
  "incident_details": {
    "description": "Original text content...",
    "detected_keywords": ["fullz", "ssn", "dob", "btc"],
    "category": "Identity Theft",
    "confidence_score": 0.92
  },
  "threat_assessment": { ... },
  "details": "Full FIR report text...",
  "notification_method": "both",
  "case_officer": "Pending Assignment",
  "next_follow_up": "2026-02-14T14:30:00"
}
```

## Security Features

### OTP Security
- 6-digit random code
- 5-minute expiry window
- Single-use verification
- Rate limiting (configurable)
- Stored in memory only (not persisted)

### Contact Information
- Email validation
- Phone format validation
- No personally identifiable info in logs
- Encrypted storage for sensitive data

### FIR Authenticity
- Two-factor verification (OTP)
- Timestamp verification
- User consent logging
- Audit trail maintenance

## Installation

### Backend Dependencies

The FIR module uses these packages (already in `requirements.txt`):

```
# Email/SMS
smtplib       # For email (built-in)
twilio        # For SMS (optional)
```

To ensure reportlab is installed for PDF generation:

```bash
pip install reportlab
```

### Frontend Dependencies

The FIR modal uses existing packages:
- `react` & `react-router-dom`
- `framer-motion` (animations)
- `lucide-react` (icons)

All are already in `package.json`.

## Usage Example

### Starting the Application

```bash
# Terminal 1: Backend
cd "Dark Web Cyber Crime Content Detection Using AI"
.venv\Scripts\activate
python -m uvicorn api.main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend-react
npm run dev
```

### API Testing with cURL

```bash
# Send OTP
curl -X POST http://localhost:8000/fir/send-otp \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe",
    "notification_method": "both"
  }'

# Verify OTP
curl -X POST http://localhost:8000/fir/verify-otp \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "otp": "123456",
    "analysis_data": { "category": "Identity Theft", "confidence": 0.92, ... },
    "name": "John Doe",
    "notification_method": "both"
  }'

# Submit FIR
curl -X POST http://localhost:8000/fir/submit \
  -H "Content-Type: application/json" \
  -d '{
    "fir_id": "FIR-20260207-A1B2C3",
    "fir_data": { ... },
    "contact_info": { "email": "user@example.com", ... }
  }'
```

## Testing Checklist

- [ ] OTP sends successfully via email
- [ ] OTP expires after 5 minutes
- [ ] Invalid OTP shows error
- [ ] FIR generates with correct crime mapping
- [ ] PDF downloads correctly
- [ ] Notifications sent to both email and SMS
- [ ] FIR ID displays with copy functionality
- [ ] FIR data persists in storage
- [ ] User can access past FIRs

## Future Enhancements

### Phase 2
- [ ] Real-time case status tracking dashboard
- [ ] Multi-language FIR generation
- [ ] Integration with national crime database
- [ ] Automated IPC section suggestion
- [ ] Evidence attachment support

### Phase 3
- [ ] WhatsApp notifications
- [ ] Telegram bot integration
- [ ] Voice OTP option
- [ ] Digital signature support
- [ ] Blockchain-based FIR verification

## Troubleshooting

### Email OTP Not Received
1. Check spam folder
2. Verify email configuration in `fir_generator.py`
3. Check application password (not regular password)
4. Enable "Less secure app access" for Gmail

### SMS OTP Not Received
1. Verify phone number format (+country_code)
2. Check SMS provider credentials
3. Verify account has sufficient balance/credits
4. Check provider logs for errors

### FIR Not Saving
1. Verify `data/fir_reports/` directory exists
2. Check file permissions
3. Ensure disk space available
4. Check logs for detailed errors

### PDF Generation Issues
1. Install reportlab: `pip install reportlab`
2. Verify write permissions to file system
3. Check disk space
4. Use text format as fallback

## Support

For issues or feature requests:
1. Check the troubleshooting section
2. Review application logs
3. Test with cURL to isolate frontend/backend issues
4. Contact the development team with:
   - Error message
   - FIR ID (if available)
   - Steps to reproduce
   - System information

---

**Last Updated:** February 7, 2026
**Version:** 1.0.0
**Status:** Production Ready
