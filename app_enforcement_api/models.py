from django.db import models
from django.contrib.auth.models import User

# ---------------------------
# ENFORCER (extends Django's built-in User)
# ---------------------------
class Enforcer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    badge_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=15, blank=True)
    is_on_duty = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    profile_photo = models.ImageField(upload_to='enforcer_profiles/', blank=True, null=True)

    assigned_area = models.CharField(max_length=255, blank=True, default='')
    photo_data = models.BinaryField(null=True, blank=True)
    photo_type = models.CharField(max_length=50, default='image/jpeg')

    # Administrator who created this enforcer account (audit trail)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='created_enforcers',
    )

    def __str__(self):
        return f"{self.full_name} ({self.badge_id})"


# ---------------------------
# VIOLATION TYPE (e.g. No Parking, Obstruction)
# ---------------------------
class Violation(models.Model):
    name = models.CharField(max_length=100)
    fine_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


# ---------------------------
# TICKET (the actual issued ticket/apprehension)
# ---------------------------
class Ticket(models.Model):
    STATUS_CHOICES = [
        ('unpaid', 'Unpaid'),
        ('paid', 'Paid'),
    ]

    transaction_code = models.CharField(max_length=20, unique=True)
    plate_number = models.CharField(max_length=15)
    vehicle_type = models.CharField(max_length=50, blank=True)
    driver_name = models.CharField(max_length=100, blank=True, default='')
    vehicle_color = models.CharField(max_length=30, blank=True, default='')
    clamp_id = models.CharField(max_length=30, blank=True, default='')
    violation = models.ForeignKey(Violation, on_delete=models.SET_NULL, null=True)
    location = models.CharField(max_length=255)
    enforcer = models.ForeignKey(Enforcer, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='unpaid')
    date_issued = models.DateTimeField(auto_now_add=True)
    date_paid = models.DateTimeField(null=True, blank=True)

    # Payment details (entered manually when marking as paid)
    receipt_number = models.CharField(max_length=100, null=True, blank=True, unique=True)
    owner_name = models.CharField(max_length=255, null=True, blank=True)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    payment_method = models.CharField(max_length=50, null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)

    # Administrator who processed the settlement (audit trail)
    processed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='processed_tickets',
    )

    photo = models.ImageField(upload_to='ticket_photos/', blank=True, null=True)
    signature_data = models.BinaryField(null=True, blank=True)

    def __str__(self):
        return f"{self.transaction_code} - {self.plate_number}"


# ---------------------------
# DETECTION (from your YOLOv5 + ALPR system)
# ---------------------------
class Detection(models.Model):
    STATUS_CHOICES = [
        ('monitoring', 'Monitoring'),
        ('pending', 'Pending Review'),
        ('in_progress', 'In Progress'),
        ('confirmed', 'Confirmed'),
        ('declined', 'Declined (False Positive)'),
    ]

    plate_number = models.CharField(max_length=15)
    location = models.CharField(max_length=255)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=2)  # e.g. 92.50%
    detected_photo = models.ImageField(upload_to='detections/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    detected_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(Enforcer, on_delete=models.SET_NULL, null=True, blank=True)
    claimed_by = models.ForeignKey(Enforcer, on_delete=models.SET_NULL, null=True, blank=True, related_name='claimed_detections')
    claimed_at = models.DateTimeField(null=True, blank=True)
    linked_ticket = models.ForeignKey(Ticket, on_delete=models.SET_NULL, null=True, blank=True)
    decline_reason = models.CharField(max_length=255, blank=True, default='')
    decline_notes = models.TextField(blank=True, default='')
    declined_at = models.DateTimeField(null=True, blank=True)
    last_seen = models.DateTimeField(null=True, blank=True)
    sighting_count = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"Detection - {self.plate_number} ({self.status})"


class DeclinedDetection(Detection):
    class Meta:
        proxy = True
        verbose_name = 'Declined detection'
        verbose_name_plural = 'Declined detections'


class ConfirmedDetection(Detection):
    class Meta:
        proxy = True
        verbose_name = 'Confirmed detection'
        verbose_name_plural = 'Confirmed detections'


class InProgressDetection(Detection):
    class Meta:
        proxy = True
        verbose_name = 'Claimed detection (in progress)'
        verbose_name_plural = 'Claimed detections (in progress)'


class DetectionImage(models.Model):
    detection = models.OneToOneField(
        Detection, on_delete=models.CASCADE, related_name='image'
    )
    data = models.BinaryField()
    content_type = models.CharField(max_length=50, default='image/jpeg')
    created_at = models.DateTimeField(auto_now_add=True)


# ---------------------------
# DECLINE EVIDENCE (geotagged photo + geotagged video per declined detection)
# ---------------------------
class DeclineEvidence(models.Model):
    detection = models.ForeignKey(
        Detection, on_delete=models.CASCADE, related_name='decline_evidence'
    )
    file_type = models.CharField(max_length=10, default='photo')  # 'photo' | 'video'

    # photo bytes live in the DB (as before); video is a file on the media storage
    data = models.BinaryField(null=True, blank=True)
    content_type = models.CharField(max_length=50, default='image/jpeg')
    video = models.FileField(upload_to='decline_videos/', null=True, blank=True)

    # Geotag + capture time (sent by the mobile app)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    accuracy = models.FloatField(null=True, blank=True)  # meters
    address = models.CharField(max_length=255, blank=True, default='')
    captured_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Decline {self.file_type} for detection {self.detection_id}"


# Create your models here.

class VehicleRegistration(models.Model):
    plate_number = models.CharField(max_length=20, unique=True)
    owner_name   = models.CharField(max_length=100)
    owner_contact = models.CharField(max_length=20, blank=True)
    vehicle_type = models.CharField(max_length=100, blank=True)
    brand        = models.CharField(max_length=50, blank=True)
    color        = models.CharField(max_length=30, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.plate_number


class DeviceToken(models.Model):
    user = models.ForeignKey(
        'auth.User', on_delete=models.CASCADE, related_name='device_tokens'
    )
    token = models.CharField(max_length=300, unique=True)
    updated_at = models.DateTimeField(auto_now=True)


## ─────────────────────────────────────────
# EVIDENCE (photos/videos per ticket, with geotag + capture time)
# ─────────────────────────────────────────
class Evidence(models.Model):
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name='evidence'
    )
    file = models.FileField(upload_to='evidence/')
    file_type = models.CharField(max_length=10)  # 'photo' or 'video'
    uploaded_at = models.DateTimeField(auto_now_add=True)

    # Geotag + capture time (sent by the mobile app)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    accuracy = models.FloatField(null=True, blank=True)  # meters
    address = models.CharField(max_length=255, blank=True, default='')
    captured_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Evidence for {self.ticket.transaction_code}"


# ─────────────────────────────────────────
# TICKET SIGNATURE (violator's signature, captured on the web settlement page only)
# ─────────────────────────────────────────
class TicketSignature(models.Model):
    ticket = models.OneToOneField(
        Ticket, on_delete=models.CASCADE, related_name='signature'
    )
    data = models.BinaryField()
    content_type = models.CharField(max_length=50, default='image/png')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Signature for {self.ticket.transaction_code}"


# ─────────────────────────────────────────
# ENFORCER SIGNATURE (enforcer's signature, captured in the mobile app at issuing)
# ─────────────────────────────────────────
class EnforcerSignature(models.Model):
    ticket = models.OneToOneField(
        Ticket, on_delete=models.CASCADE, related_name='enforcer_signature'
    )
    data = models.BinaryField()
    content_type = models.CharField(max_length=50, default='image/png')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Enforcer signature for {self.ticket.transaction_code}"


# ─────────────────────────────────────────
# ADMIN PROFILE (web dashboard: settings page + sidebar)
# ─────────────────────────────────────────
class AdminProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    position = models.CharField(max_length=100, blank=True, default='')
    office = models.CharField(max_length=100, blank=True, default='')
    address = models.CharField(max_length=255, blank=True, default='')
    bio = models.TextField(blank=True, default='')
    photo_data = models.BinaryField(null=True, blank=True)
    photo_type = models.CharField(max_length=50, default='image/jpeg')

    def __str__(self):
        return f"Admin profile: {self.user.username}"
