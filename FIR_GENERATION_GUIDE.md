# FIR Generation Feature Documentation

## Overview

The First Information Report (FIR) generation feature allows users to automatically create official police FIR reports based on analyzed cybercrime content. Reports are generated as PDF documents and stored in a case-file system with unique reference numbers for easy retrieval.

**New:** OTP verification has been removed. FIRs are generated directly after collecting complainant information.

## Key Features

✅ **One-Click FIR Generation** - Generate FIR directly from threat analysis results
✅ **Official Format** - FIR follows standard police FIR template with all legal sections
✅ **PDF Export** - Download FIR as PDF for submission to authorities
✅ **Case File Storage** - Each FIR is stored with a unique case reference number
✅ **Direct Submissions** - No OTP verification required; instant PDF generation
✅ **Notification Support** - Optional email/SMS confirmations

## FIR Template Structure

Each generated FIR contains:

```
FIRST INFORMATION REPORT (FIR)

Header Section
├── Police Station: __________
├── District: __________
├── FIR No.: __________ (auto-populated)
├── Date: __________ (auto-populated)
└── Time: __________ (auto-populated)

Incident Details
└── The incident occurred on [date] at [time] at [exact location].

Offense Description
└── [Brief, clear description of offense extracted from analysis]

Suspect Details
└── [Unknown or identified from digital evidence]

Applicable Law Sections
├── IPC / IT Act / NDPS Act sections (auto-populated based on crime category)
├── CrPC Section 154 (FIR procedure)
├── Information Technology Act, 2000
└── (Others as applicable)

Signatures & Sealing
├── Signature of Informant: __________
├── Date: __________
├── Signature of Officer: __________
└── Police Station Seal

References (Official)
```

## File Storage Structure

### FIR Reports (`data/fir_reports/`)
- **FIR JSON**: `FIR-YYYYMMDD-XXXXXX.json` - Contains analysis data, complainant info, and metadata
- **FIR PDF**: `FIR-YYYYMMDD-XXXXXX.pdf` - Generated PDF document (printable, submittable to police)

**Example:**
```
data/fir_reports/
├── FIR-20260207-A1B2C3.json
└── FIR-20260207-A1B2C3.pdf
```

### Case Files (`data/case_files/`)
- **Case Metadata**: `CASE-YYYYMMDD-XXXXXX.json` - Stores case reference info, complainant details, PDF path, and status

**Example Case Record:**
```json
{
  "case_ref": "CASE-20260207-A1B2C3",
  "fir_id": "FIR-20260207-A1B2C3",
  "created_at": "2026-02-07T10:30:45.123456",
  "pdf_path": "data/fir_reports/FIR-20260207-A1B2C3.pdf",
  "complainant": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+91 98765 43210"
  },
  "crime_type": "Cyber Identity Theft (IPC 414, 415, 419)",
  "severity": "HIGH",
  "status": "SUBMITTED",
  "notes": []
}
```

## API Endpoints

### 1. Generate FIR

**Endpoint:** `POST /fir/generate`

**Request:**
```json
{
  "analysis_data": {
    "originalText": "Selling stolen credit card numbers...",
    "category": "Financial Fraud",
    "severity": "HIGH",
    "confidence": 0.92,
    "keywords": ["credit card", "stolen", "selling"],
    "risk_level": "CRITICAL"
  },
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+91 98765 43210",
  "notification_method": "both"
}
```

**Response (Success):**
```json
{
  "success": true,
  "fir_id": "FIR-20260207-A1B2C3",
  "case_ref": "CASE-20260207-A1B2C3",
  "case_file": "data/case_files/CASE-20260207-A1B2C3.json",
  "pdf_path": "data/fir_reports/FIR-20260207-A1B2C3.pdf",
  "fir": { ... },
  "message": "FIR generated successfully"
}
```

**Error Response:**
```json
{
  "detail": "Failed to generate FIR"
}
```

### 2. Download FIR PDF

**Endpoint:** `GET /fir/download/{fir_id}`

**Example:**
```
GET /fir/download/FIR-20260207-A1B2C3
```

**Response:** Binary PDF file (FileResponse)

**Usage:**
```bash
curl -O http://localhost:8000/fir/download/FIR-20260207-A1B2C3
```

### 3. Submit FIR (Optional)

**Endpoint:** `POST /fir/submit`

**Request:**
```json
{
  "fir_id": "FIR-20260207-A1B2C3",
  "fir_data": { ... },
  "contact_info": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+91 98765 43210",
    "notificationMethod": "both"
  }
}
```

**Response:**
```json
{
  "success": true,
  "fir_id": "FIR-20260207-A1B2C3",
  "status": "SUBMITTED",
  "message": "FIR submitted successfully. Confirmation sent to complainant."
}
```

## Frontend Usage Flow

### From the Threat Analyzer UI:

1. **Run Analysis**
   - Enter content to analyze
   - System analyzes and displays result with threat level

2. **Click "Generate FIR Report" Button**
   - Opens FIR generation dialog
   - Prompts for complaint details (Name *, Email, Phone)

3. **Submit**
   - System generates FIR PDF and case record
   - Shows success with FIR ID and Case Reference

4. **Download PDF**
   - Click "Download PDF" button
   - PDF file downloads to your device

5. **Copy References**
   - Copy FIR ID or Case Reference for tracking
   - Use Case Reference to retrieve case files later

## Crime Category Mapping

The system automatically maps detected crime categories to applicable Indian legal sections:

| Detected Category | Legal Sections |
|------------------|------|
| Identity Theft | IPC 414, 415, 419 |
| Financial Fraud | IPC 420, 406 |
| Drug Sales | IPC 21, 29 |
| Weapons Sales | IPC 4, 25 |
| Hacking Services | IPC 66 (IT Act) |
| Fake Documents | IPC 467, 468 |

## Environment Configuration (Optional)

### Email Notification (Optional)

For email notifications on FIR generation, configure in `src/intelligence/fir_generator.py`:

```python
def _send_email_notification(self, email: str, name: str, fir_id: str):
    sender_email = "your-email@gmail.com"           # Set from .env
    sender_password = "your-app-password"           # Set from .env
```

### SMS Notification (Optional)

For SMS notifications, integrate Twilio or AWS SNS:

```python
def _send_sms_notification(self, phone: str, name: str, fir_id: str):
    # Configure Twilio or AWS SNS credentials
    # Example: client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
```

## Accessing Case Files

### Via CLI

```bash
# List all case files
ls data/case_files/

# Read a specific case file
cat data/case_files/CASE-20260207-A1B2C3.json

# Download the associated PDF
wget data/fir_reports/FIR-20260207-A1B2C3.pdf
```

### Via API

Create an endpoint to list case files (example):
```python
@app.get("/cases")
async def list_cases():
    """List all case files"""
    case_dir = Path("data/case_files")
    return {
        "cases": [f.stem for f in case_dir.glob("*.json")]
    }

@app.get("/cases/{case_ref}")
async def get_case(case_ref: str):
    """Retrieve a case file by reference"""
    case_path = Path(f"data/case_files/{case_ref}.json")
    with open(case_path) as f:
        return json.load(f)
```

## Example Curl Requests

### Generate FIR
```bash
curl -X POST http://localhost:8000/fir/generate \
  -H "Content-Type: application/json" \
  -d '{
    "analysis_data": {
      "originalText": "Selling stolen credit card numbers",
      "category": "Financial Fraud",
      "severity": "HIGH",
      "confidence": 0.92,
      "keywords": ["credit card", "stolen"]
    },
    
  }'
```

### Download Generated PDF
```bash
curl -O http://localhost:8000/fir/download/FIR-20260207-A1B2C3
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| PDF generation fails | Ensure `reportlab` is installed: `pip install reportlab` |
| Case files not created | Check write permissions on `data/case_files/` directory |
| Email notifications not sent | Configure SMTP settings (sender_email, sender_password, smtp server) |
| FIR ID not returned | Check backend logs for generate_fir() errors |
| Case reference is None | Ensure `create_case_file()` is called in `/fir/generate` endpoint |

## Future Enhancements

- [ ] Add API endpoint to list all case files with filters
- [ ] Add Web UI for case file search and retrieval
- [ ] Add database storage for case files (MongoDB)
- [ ] Add digital signatures for FIR PDFs
- [ ] Add multi-language FIR support
- [ ] Add priority case tracking (SLA monitoring)
- [ ] Add case file archival (move old cases to archive)

## References (Official)

- **CrPC Section 154** – FIR procedure: https://indiacode.nic.in/handle/123456789/1610
- **Indian Penal Code**: https://indiacode.nic.in/handle/123456789/1560
- **Information Technology Act, 2000**: https://www.indiacode.nic.in/handle/123456789/1999

---

**Last Updated:** February 7, 2026
**Status:** Active (OTP flow removed, direct generation enabled)
