"""Notification builders and optional WhatsApp / Email dispatch."""

import base64
import json
import os
import smtplib
import urllib.error
import urllib.parse
import urllib.request
from email.message import EmailMessage

from .extensions import db
from .models import BookingAlert, CancellationNotification
from .queue_logic import whatsapp_international_number


def format_cancellation_message(course, instructor, note=None):
    """Build a clear apology and reschedule prompt for cancelled office hours."""
    reason = f" ({note})" if note else ""
    return (
        f"Sorry, today's {course} office hours with {instructor} were cancelled{reason}. "
        "Please check the schedule and register for another available slot."
    )


def send_whatsapp_via_api(phone, message):
    """Send a WhatsApp message if Meta Cloud API or Twilio credentials are configured."""
    intl_digits = whatsapp_international_number(phone)
    if not intl_digits:
        return False, "No valid phone number"

    meta_token = os.environ.get("WHATSAPP_API_TOKEN", "").strip()
    meta_phone_id = os.environ.get("WHATSAPP_PHONE_NUMBER_ID", "").strip()
    if meta_token and meta_phone_id:
        url = f"https://graph.facebook.com/v20.0/{meta_phone_id}/messages"
        payload = json.dumps(
            {
                "messaging_product": "whatsapp",
                "to": intl_digits,
                "type": "text",
                "text": {"body": message},
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={
                "Authorization": f"Bearer {meta_token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                if 200 <= resp.status < 300:
                    return True, "Sent via WhatsApp API"
                return False, f"WhatsApp API HTTP {resp.status}"
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            return False, f"WhatsApp API error: {exc}"

    twilio_sid = os.environ.get("TWILIO_ACCOUNT_SID", "").strip()
    twilio_token = os.environ.get("TWILIO_AUTH_TOKEN", "").strip()
    twilio_from = os.environ.get("TWILIO_WHATSAPP_FROM", "").strip()
    if twilio_sid and twilio_token and twilio_from:
        url = f"https://api.twilio.com/2010-04-01/Accounts/{twilio_sid}/Messages.json"
        from_val = twilio_from if twilio_from.startswith("whatsapp:") else f"whatsapp:{twilio_from}"
        form_data = urllib.parse.urlencode(
            {
                "From": from_val,
                "To": f"whatsapp:+{intl_digits}",
                "Body": message,
            }
        ).encode("utf-8")
        creds = base64.b64encode(f"{twilio_sid}:{twilio_token}".encode()).decode("ascii")
        req = urllib.request.Request(
            url,
            data=form_data,
            headers={
                "Authorization": f"Basic {creds}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                if 200 <= resp.status < 300:
                    return True, "Sent via Twilio WhatsApp"
                return False, f"Twilio HTTP {resp.status}"
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            return False, f"Twilio error: {exc}"

    return False, "Ready to send via WhatsApp"


def notify_cancelled_waiting_entries(entries, office_session, note=None):
    """Create WhatsApp (when phone is present) or in-app notices for cancelled waiting students."""
    created = []
    if not entries:
        return created

    message = format_cancellation_message(
        office_session.course, office_session.instructor, note=note
    )
    for entry in entries:
        if entry.phone:
            sent, _detail = send_whatsapp_via_api(entry.phone, message)
            channel = "whatsapp"
            delivery_status = "sent" if sent else "ready"
        else:
            channel = "in_app"
            delivery_status = "pending"

        notif = CancellationNotification(
            session_id=office_session.id,
            entry_id=entry.id,
            student_id=entry.student_id or "",
            student_name=entry.name,
            phone=entry.phone,
            course=office_session.course,
            instructor=office_session.instructor,
            channel=channel,
            delivery_status=delivery_status,
            message=message,
            note=note,
        )
        db.session.add(notif)
        created.append(notif)

    return created


def delivery_capabilities():
    """Report whether automatic SMTP email and WhatsApp API credentials are configured."""
    smtp_ready = bool(os.environ.get("SMTP_HOST", "").strip())
    meta_ready = bool(
        os.environ.get("WHATSAPP_API_TOKEN", "").strip()
        and os.environ.get("WHATSAPP_PHONE_NUMBER_ID", "").strip()
    )
    twilio_ready = bool(
        os.environ.get("TWILIO_ACCOUNT_SID", "").strip()
        and os.environ.get("TWILIO_AUTH_TOKEN", "").strip()
        and os.environ.get("TWILIO_WHATSAPP_FROM", "").strip()
    )
    return {
        "email_auto": smtp_ready,
        "whatsapp_auto": meta_ready or twilio_ready,
    }


def send_email_via_smtp(to_email, subject, body):
    """Send an email via SMTP (STARTTLS or SSL) if SMTP_HOST is configured."""
    smtp_host = os.environ.get("SMTP_HOST", "").strip()
    if not smtp_host or not to_email:
        return False, "Email ready"

    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_pass = os.environ.get("SMTP_PASS", "").strip()
    smtp_from = os.environ.get("SMTP_FROM", smtp_user or "noreply@queuebreakers.app").strip()
    use_ssl = os.environ.get("SMTP_USE_SSL", "").strip().lower() in ("1", "true", "yes")

    msg = EmailMessage()
    msg["From"] = smtp_from
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        if use_ssl or smtp_port == 465:
            with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=5) as server:
                if smtp_user and smtp_pass:
                    server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=5) as server:
                server.ehlo()
                if smtp_port in (587, 25):
                    server.starttls()
                    server.ehlo()
                if smtp_user and smtp_pass:
                    server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        return True, "Sent via Email"
    except (OSError, smtplib.SMTPException) as exc:
        return False, f"Email error: {exc}"


def notify_instructor_new_booking(office_session, entry, setting):
    """Create and optionally send an Email or WhatsApp alert when a student joins."""
    if setting is None or setting.channel not in ("email", "whatsapp") or not setting.destination:
        return None

    message = (
        f"New Queue Breakers booking in {office_session.course}: "
        f"{entry.name} (ID {entry.student_id}) — Topic: {entry.topic}."
    )
    if setting.channel == "whatsapp":
        sent, _detail = send_whatsapp_via_api(setting.destination, message)
    else:
        subject = f"Queue Breakers: New booking in {office_session.course}"
        sent, _detail = send_email_via_smtp(setting.destination, subject, message)

    alert = BookingAlert(
        session_id=office_session.id,
        entry_id=entry.id,
        course=office_session.course,
        channel=setting.channel,
        destination=setting.destination,
        student_id=entry.student_id or "",
        student_name=entry.name,
        topic=entry.topic,
        delivery_status="sent" if sent else "ready",
        message=message,
    )
    db.session.add(alert)
    return alert
