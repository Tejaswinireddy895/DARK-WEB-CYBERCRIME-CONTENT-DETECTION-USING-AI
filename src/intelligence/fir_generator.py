"""
FIR (First Information Report) Generator Module
Handles FIR generation, OTP verification, and notifications
"""

import json
import uuid
import random
import string
from datetime import datetime, timedelta
from pathlib import Path
import threading
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class FIRGenerator:
    """Generate First Information Reports (FIR) for incident reporting"""

    def __init__(self):
        self.fir_storage = Path("data/fir_reports")
        self.fir_storage.mkdir(parents=True, exist_ok=True)
        self.otp_cache = {}
        self.otp_expiry = {}

    def generate_otp(self, length=6):
        """Generate a random OTP"""
        return ''.join(random.choices(string.digits, k=length))

    def send_otp(self, email: str = None, phone: str = None, name: str = "", notification_method: str = "both"):
        """Send OTP via email/SMS"""
        otp = self.generate_otp()
        key = email or phone

        # Store OTP with expiry (5 minutes)
        self.otp_cache[key] = otp
        self.otp_expiry[key] = datetime.now() + timedelta(minutes=5)

        try:
            if notification_method in ["email", "both"] and email:
                self._send_email_otp(email, name, otp)
            if notification_method in ["sms", "both"] and phone:
                self._send_sms_otp(phone, name, otp)
            return {"success": True, "message": f"OTP sent to {email or phone}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _send_email_otp(self, email: str, name: str, otp: str):
        """Send OTP via email"""
        try:
            sender_email = "your-email@gmail.com"  # Configure from env
            sender_password = "your-app-password"  # Configure from env

            subject = "Cybercrime FIR Report - OTP Verification"
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>FIR Report Submission</h2>
                <p>Hello {name},</p>
                <p>You have requested to submit a First Information Report (FIR) for cybercrime.</p>
                <p style="font-size: 24px; font-weight: bold; color: #e63946; margin: 20px 0;">
                    Your OTP: {otp}
                </p>
                <p style="color: #666;">
                    This OTP is valid for 5 minutes. Please do not share it with anyone.
                </p>
                <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                <p style="color: #999; font-size: 12px;">
                    If you did not request this, please ignore this email.
                </p>
            </body>
            </html>
            """

            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = sender_email
            message["To"] = email

            part = MIMEText(body, "html")
            message.attach(part)

            # Send in background thread
            def send():
                with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                    server.login(sender_email, sender_password)
                    server.sendmail(sender_email, email, message.as_string())

            thread = threading.Thread(target=send, daemon=True)
            thread.start()

        except Exception as e:
            print(f"Email error: {e}")
            raise

    def _send_sms_otp(self, phone: str, name: str, otp: str):
        """Send OTP via SMS (using Twilio or similar)"""
        try:
            # Configure with your SMS provider (e.g., Twilio, AWS SNS)
            message = f"Hello {name}, your FIR verification OTP is: {otp}. Valid for 5 minutes. Do not share with anyone."

            # Implementation depends on SMS provider
            # Example with Twilio:
            # from twilio.rest import Client
            # client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            # client.messages.create(to=phone, from_=TWILIO_PHONE, body=message)

            print(f"SMS to {phone}: {message}")  # Placeholder

        except Exception as e:
            print(f"SMS error: {e}")
            raise

    def verify_otp(self, key: str, otp_input: str):
        """Verify OTP"""
        if key not in self.otp_cache:
            return {"valid": False, "error": "OTP not found"}

        # Check expiry
        if datetime.now() > self.otp_expiry.get(key, datetime.now()):
            del self.otp_cache[key]
            return {"valid": False, "error": "OTP expired"}

        # Verify OTP
        if self.otp_cache[key] == otp_input:
            del self.otp_cache[key]
            return {"valid": True}
        else:
            return {"valid": False, "error": "Invalid OTP"}

    def generate_fir(self, analysis_data: dict, contact_info: dict):
        """Generate FIR from analysis data"""
        fir_id = f"FIR-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

        # Map analysis category to legal crime category
        crime_mapping = {
            "Identity Theft": "Cyber Identity Theft (IPC 414, 415, 419)",
            "Financial Fraud": "Cyber Fraud (IPC 420, 406)",
            "Drug Sales": "Illegal Substance Distribution (IPC 21, 29)",
            "Weapons Sales": "Illegal Weapon Trafficking (IPC 4, 25)",
            "Hacking Services": "Unauthorized System Access (IPC 66)",
            "Fake Documents": "Document Forgery (IPC 467, 468)",
        }

        crime_category = analysis_data.get("category", "Unknown")
        legal_crime = crime_mapping.get(crime_category, f"Cybercrime - {crime_category}")

        fir_data = {
            "fir_id": fir_id,
            "created_at": datetime.now().isoformat(),
            "crime_type": legal_crime,
            "severity": analysis_data.get("severity", "MEDIUM"),
            "confidence": analysis_data.get("confidence", 0),
            "status": "SUBMITTED",
            "complainant": {
                "name": contact_info.get("name", "Anonymous"),
                "email": contact_info.get("email", ""),
                "phone": contact_info.get("phone", ""),
            },
            "incident_details": {
                "description": analysis_data.get("originalText", ""),
                "detected_keywords": analysis_data.get("keywords", []),
                "category": crime_category,
                "confidence_score": analysis_data.get("confidence", 0),
            },
            "threat_assessment": analysis_data.get("threat_alert", {}),
            "details": self._generate_fir_report(analysis_data, legal_crime),
            "notification_method": contact_info.get("notificationMethod", "both"),
            "case_officer": "Pending Assignment",
            "next_follow_up": (datetime.now() + timedelta(days=7)).isoformat(),
        }

        return fir_id, fir_data

    def _generate_fir_report(self, analysis_data: dict, crime_type: str):
        """Generate detailed FIR report text"""
        report = f"""
        FIRST INFORMATION REPORT (FIR)
        Cyber Crime Investigation

        INCIDENT TYPE: {crime_type}
        SEVERITY: {analysis_data.get('severity', 'MEDIUM')}
        CONFIDENCE: {(analysis_data.get('confidence', 0) * 100):.1f}%

        SUMMARY:
        This report documents a potential cybercrime incident detected through
        automated content analysis. The incident involves {analysis_data.get('category', 'Unknown').lower()}
        activities detected on dark web platforms.

        TECHNICAL INDICATORS:
        - Detected Category: {analysis_data.get('category', 'Unknown')}
        - Keywords Found: {', '.join(analysis_data.get('keywords', [])[:10])}
        - Analysis Confidence: {(analysis_data.get('confidence', 0) * 100):.1f}%

        RECOMMENDED ACTIONS:
        1. Immediate investigation by cyber crime unit
        2. Digital evidence preservation
        3. Coordinate with ISP for IP tracking
        4. International cooperation if cross-border
        5. Keep complainant informed of progress

        STATUS: Investigation Pending
        Assigned to: Cyber Crime Unit - Pending
        """
        return report

    def save_fir(self, fir_id: str, fir_data: dict):
        """Save FIR to storage"""
        fir_path = self.fir_storage / f"{fir_id}.json"
        with open(fir_path, 'w') as f:
            json.dump(fir_data, f, indent=2)
        return fir_path

    def create_case_file(self, fir_id: str, fir_data: dict, pdf_path: str = None):
        """Create a case file record for a generated FIR PDF and persist metadata."""
        import shutil
        
        case_storage = Path("data/case_files")
        case_storage.mkdir(parents=True, exist_ok=True)

        case_ref = f"CASE-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        
        # Copy PDF to case_files directory alongside case metadata
        case_pdf_path = None
        if pdf_path and isinstance(pdf_path, (str, Path)):
            pdf_path_obj = Path(pdf_path)
            if pdf_path_obj.exists():
                case_pdf_filename = f"{case_ref}.pdf"
                case_pdf_path = case_storage / case_pdf_filename
                shutil.copy2(str(pdf_path_obj), str(case_pdf_path))
        
        case_record = {
            "case_ref": case_ref,
            "fir_id": fir_id,
            "created_at": datetime.now().isoformat(),
            "pdf_path": str(case_pdf_path) if case_pdf_path else None,
            "pdf_relative_path": f"{case_ref}.pdf" if case_pdf_path else None,
            "complainant": fir_data.get("complainant", {}),
            "crime_type": fir_data.get("crime_type"),
            "severity": fir_data.get("severity"),
            "status": fir_data.get("status"),
            "notes": [],
        }

        case_path = case_storage / f"{case_ref}.json"
        with open(case_path, 'w') as f:
            json.dump(case_record, f, indent=2)

        return case_ref, case_path

    def get_fir(self, fir_id: str):
        """Retrieve FIR by ID"""
        fir_path = self.fir_storage / f"{fir_id}.json"
        if fir_path.exists():
            with open(fir_path, 'r') as f:
                return json.load(f)
        return None

    def generate_pdf(self, fir_id: str, fir_data: dict):
        """Generate PDF from FIR data"""
        # For production, use reportlab or similar
        # This is a placeholder that returns the JSON as a text representation
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors

            pdf_path = self.fir_storage / f"{fir_id}.pdf"

            doc = SimpleDocTemplate(str(pdf_path), pagesize=A4)
            styles = getSampleStyleSheet()
            story = []

            # Title and header fields
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#e63946'),
                spaceAfter=6,
                alignment=1,
            )
            story.append(Paragraph("FIRST INFORMATION REPORT (FIR)", title_style))
            story.append(Spacer(1, 0.15 * inch))

            header_data = [
                ['Police Station:', fir_data.get('police_station', '________________')],
                ['District:', fir_data.get('district', '________________')],
                ['FIR No.:', fir_id],
                ['Date:', fir_data.get('created_at', '')[:10]],
                ['Time:', fir_data.get('created_at', '')[11:19] if fir_data.get('created_at') else ''],
            ]

            t = Table(header_data, colWidths=[1.5 * inch, 4.0 * inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))

            story.append(t)
            story.append(Spacer(1, 0.2 * inch))

            # Incident Details section
            h_style = ParagraphStyle('H', parent=styles['Heading2'], fontSize=12, spaceAfter=6)
            normal = styles['Normal']

            story.append(Paragraph('Incident Details', h_style))
            incident_text = fir_data.get('incident_details', {}).get('description', '') or 'The incident occurred on [date] at [time] at [exact location].'
            story.append(Paragraph(incident_text, normal))
            story.append(Spacer(1, 0.15 * inch))

            # Offense Description
            story.append(Paragraph('Offense Description', h_style))
            offense = fir_data.get('details', '') or 'On the above date and time, the offense took place as follows: [brief, clear description].'
            story.append(Paragraph(offense, normal))
            story.append(Spacer(1, 0.15 * inch))

            # Suspect Details
            story.append(Paragraph('Suspect Details', h_style))
            suspect = fir_data.get('suspect_details', 'Unknown')
            if isinstance(suspect, dict):
                suspect_text = ', '.join(f"{k}: {v}" for k, v in suspect.items() if v)
            else:
                suspect_text = str(suspect)
            story.append(Paragraph(suspect_text or 'Unknown', normal))
            story.append(Spacer(1, 0.15 * inch))

            # Applicable Law
            story.append(Paragraph('Applicable Law Sections', h_style))
            law_text = fir_data.get('applicable_laws', '') or ', '.join(fir_data.get('threat_assessment', {}).get('laws', []) or []) or '[IPC / IT Act / NDPS Act sections applicable to the offense]'
            story.append(Paragraph(law_text or '[IPC / IT Act / NDPS Act sections applicable to the offense]', normal))
            story.append(Spacer(1, 0.3 * inch))

            # Signatures
            sig_data = [
                ['Signature of Informant:', '__________________________', 'Date:', '__________'],
                ['Signature of Officer:', '__________________________', 'Police Station Seal', ''],
            ]
            sig_table = Table(sig_data, colWidths=[1.8 * inch, 2.2 * inch, 1.0 * inch, 1.0 * inch])
            sig_table.setStyle(TableStyle([
                ('SPAN', (0,0),(1,0)),
                ('SPAN', (2,0),(3,0)),
                ('SPAN', (0,1),(1,1)),
                ('SPAN', (2,1),(3,1)),
                ('FONTSIZE', (0,0), (-1,-1), 10),
            ]))
            story.append(sig_table)

            # References
            story.append(Spacer(1, 0.2 * inch))
            story.append(Paragraph('References (Official)', h_style))
            refs = [
                'CrPC Section 154 – FIR procedure: https://indiacode.nic.in/handle/123456789/1610',
                'Indian Penal Code: https://indiacode.nic.in/handle/123456789/1560',
                'Information Technology Act, 2000: https://indiacode.nic.in/handle/123456789/1999'
            ]
            for r in refs:
                story.append(Paragraph(r, normal))

            doc.build(story)
            return pdf_path

        except ImportError:
            # If reportlab not available, create text file
            txt_path = self.fir_storage / f"{fir_id}.txt"
            with open(txt_path, 'w') as f:
                f.write(fir_data.get('details', ''))
            return txt_path

    def send_notification(self, email: str = None, phone: str = None,
                         name: str = "", fir_id: str = "", notification_method: str = "both"):
        """Send notification about submitted FIR"""
        try:
            if notification_method in ["email", "both"] and email:
                self._send_email_notification(email, name, fir_id)
            if notification_method in ["sms", "both"] and phone:
                self._send_sms_notification(phone, name, fir_id)
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _send_email_notification(self, email: str, name: str, fir_id: str):
        """Send FIR submission confirmation"""
        try:
            sender_email = "your-email@gmail.com"
            sender_password = "your-app-password"

            subject = f"FIR Submitted Successfully - {fir_id}"
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>FIR Submission Confirmation</h2>
                <p>Hello {name},</p>
                <p>Your First Information Report (FIR) has been successfully submitted to the authorities.</p>
                <h3 style="color: #e63946;">FIR ID: {fir_id}</h3>
                <p>
                    <strong>Next Steps:</strong>
                </p>
                <ol>
                    <li>Your case will be reviewed by the cyber crime investigation unit</li>
                    <li>You will receive updates via email/SMS</li>
                    <li>Keep your FIR ID for future reference</li>
                    <li>Expected response time: 3-5 business days</li>
                </ol>
                <p style="color: #666;">
                    For urgent matters, contact cyber crime helpline: 1800-XXX-XXXX
                </p>
            </body>
            </html>
            """

            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = sender_email
            message["To"] = email

            part = MIMEText(body, "html")
            message.attach(part)

            def send():
                with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                    server.login(sender_email, sender_password)
                    server.sendmail(sender_email, email, message.as_string())

            thread = threading.Thread(target=send, daemon=True)
            thread.start()

        except Exception as e:
            print(f"Notification email error: {e}")

    def _send_sms_notification(self, phone: str, name: str, fir_id: str):
        """Send FIR submission confirmation via SMS"""
        try:
            message = f"FIR Submitted! ID: {fir_id}. You will receive updates. Helpline: 1800-XXX-XXXX"
            print(f"SMS to {phone}: {message}")  # Placeholder

        except Exception as e:
            print(f"Notification SMS error: {e}")


# Global FIR generator instance
fir_generator = FIRGenerator()
