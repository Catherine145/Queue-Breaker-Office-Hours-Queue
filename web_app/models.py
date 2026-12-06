from datetime import date, datetime
from urllib.parse import quote

from .extensions import db
from .queue_logic import build_whatsapp_url, format_day_label, public_name


class OfficeHoursSession(db.Model):
    __tablename__ = "sessions"

    id = db.Column(db.Integer, primary_key=True)
    course = db.Column(db.String(80), nullable=False)
    instructor = db.Column(db.String(80), nullable=False)
    location = db.Column(db.String(80))
    session_date = db.Column(db.Date, nullable=False, default=date.today)
    start_time = db.Column(db.String(10))
    end_time = db.Column(db.String(10))
    avg_minutes = db.Column(db.Integer, nullable=False, default=8)
    passcode = db.Column(db.String(40))
    is_open = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    closed_at = db.Column(db.DateTime)

    entries = db.relationship(
        "QueueEntry",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="QueueEntry.id",
    )

    @property
    def day_label(self):
        return format_day_label(self.session_date)

    @property
    def time_window(self):
        if self.start_time and self.end_time:
            return f"{self.start_time} – {self.end_time}"
        return self.start_time or ""

    @property
    def waiting(self):
        return [entry for entry in self.entries if entry.status == "waiting"]

    @property
    def serving(self):
        return next((entry for entry in self.entries if entry.status == "serving"), None)

    @property
    def done(self):
        return [entry for entry in self.entries if entry.status == "done"]

    @property
    def cancelled(self):
        return [entry for entry in self.entries if entry.status == "cancelled"]

    @property
    def no_shows(self):
        return [entry for entry in self.entries if entry.status == "no_show"]

    @property
    def positions(self):
        return {entry.id: position for position, entry in enumerate(self.waiting, start=1)}


class QueueEntry(db.Model):
    __tablename__ = "queue_entries"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("sessions.id"), nullable=False)
    student_id = db.Column(db.String(30), nullable=False, default="")
    name = db.Column(db.String(80), nullable=False)
    phone = db.Column(db.String(30))
    topic = db.Column(db.String(160), nullable=False)
    tag = db.Column(db.String(30))
    answer = db.Column(db.String(280))
    anonymous = db.Column(db.Boolean, nullable=False, default=False)
    status = db.Column(db.String(12), nullable=False, default="waiting")
    joined_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    called_at = db.Column(db.DateTime)
    finished_at = db.Column(db.DateTime)

    session = db.relationship("OfficeHoursSession", back_populates="entries")

    @property
    def public_name(self):
        return public_name(self.name, self.anonymous)

    @property
    def status_label(self):
        labels = {
            "waiting": "Waiting",
            "serving": "Now serving",
            "done": "Done",
            "cancelled": "Left",
            "no_show": "No-show",
        }
        return labels.get(self.status, self.status)


class ScheduleEntry(db.Model):
    """Instructor / TA availability slot, planned day off, or urgent day off."""

    __tablename__ = "schedule_entries"

    id = db.Column(db.Integer, primary_key=True)
    instructor = db.Column(db.String(80), nullable=False)
    course = db.Column(db.String(80))
    day = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(16), nullable=False, default="available")
    start_time = db.Column(db.String(10))
    end_time = db.Column(db.String(10))
    note = db.Column(db.String(160))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    @property
    def day_label(self):
        return format_day_label(self.day)

    @property
    def time_window(self):
        if self.start_time and self.end_time:
            return f"{self.start_time} – {self.end_time}"
        return self.start_time or ""

    @property
    def is_off(self):
        return self.status in ("off", "urgent_off")

    @property
    def status_label(self):
        labels = {
            "available": "Available",
            "off": "Day Off",
            "urgent_off": "Urgent Off Today",
        }
        return labels.get(self.status, self.status)


class CancellationNotification(db.Model):
    """Tracks WhatsApp or in-app notifications when an instructor cancels office hours."""

    __tablename__ = "cancellation_notifications"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("sessions.id"), nullable=False)
    entry_id = db.Column(db.Integer, db.ForeignKey("queue_entries.id"), nullable=False)
    student_id = db.Column(db.String(30), nullable=False, default="")
    student_name = db.Column(db.String(80), nullable=False)
    phone = db.Column(db.String(30))
    course = db.Column(db.String(80), nullable=False)
    instructor = db.Column(db.String(80), nullable=False)
    channel = db.Column(db.String(20), nullable=False)  # "whatsapp" | "in_app"
    delivery_status = db.Column(db.String(20), nullable=False, default="pending")
    message = db.Column(db.String(500), nullable=False)
    note = db.Column(db.String(160))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    acknowledged_at = db.Column(db.DateTime)

    @property
    def whatsapp_url(self):
        if not self.phone:
            return None
        return build_whatsapp_url(self.phone, self.message)


class SessionAlertSetting(db.Model):
    """Instructor preference for receiving new-booking alerts (email or WhatsApp)."""

    __tablename__ = "session_alert_settings"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(
        db.Integer, db.ForeignKey("sessions.id"), nullable=False, unique=True
    )
    channel = db.Column(db.String(20), nullable=False, default="none")
    destination = db.Column(db.String(120))


class BookingAlert(db.Model):
    """Tracks email or WhatsApp alerts sent/prepared for instructors on new bookings."""

    __tablename__ = "booking_alerts"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("sessions.id"), nullable=False)
    entry_id = db.Column(db.Integer, db.ForeignKey("queue_entries.id"), nullable=False)
    course = db.Column(db.String(80), nullable=False)
    channel = db.Column(db.String(20), nullable=False)  # "email" | "whatsapp"
    destination = db.Column(db.String(120), nullable=False)
    student_id = db.Column(db.String(30), nullable=False, default="")
    student_name = db.Column(db.String(80), nullable=False)
    topic = db.Column(db.String(160), nullable=False)
    delivery_status = db.Column(db.String(20), nullable=False, default="ready")
    message = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    @property
    def action_url(self):
        if self.channel == "whatsapp":
            return build_whatsapp_url(self.destination, self.message)
        if self.channel == "email":
            subject = quote(f"Queue Breakers: New booking in {self.course}")
            body = quote(self.message)
            return f"mailto:{self.destination}?subject={subject}&body={body}"
        return None


class StaffAccount(db.Model):
    """Individual Instructor or TA login account with optional alert contact."""

    __tablename__ = "staff_accounts"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    role = db.Column(db.String(20), nullable=False, default="TA")
    password_hash = db.Column(db.String(256), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
