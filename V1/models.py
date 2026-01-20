from library import *
from settings import *


# --- MODELS ---

class HeadProject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200))
    donation_points = db.relationship('DonationPoint', backref='head_project', lazy=True, cascade="all, delete-orphan")

class DonationPoint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    head_project_id = db.Column(db.Integer, db.ForeignKey('head_project.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False) # The "School Name"
    location = db.Column(db.String(100)) # General location
    entries = db.relationship('ReceiverEntry', backref='donation_point', lazy=True, cascade="all, delete-orphan")

class ReceiverEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donation_point_id = db.Column(db.Integer, db.ForeignKey('donation_point.id'), nullable=False)
    
    # 1. Place & Time
    timestamp = db.Column(db.DateTime, default=datetime.now)
    latitude = db.Column(db.String(50))  # Captured via GPS
    longitude = db.Column(db.String(50)) # Captured via GPS

    # 2. District & Tahsil
    district = db.Column(db.String(100))
    tahsil = db.Column(db.String(100))

    # 5. Status
    status = db.Column(db.String(50)) # Delivered / Received

    # 6. Batch No
    batch_no = db.Column(db.String(50))

    # 7. No of Boxes
    box_count = db.Column(db.Integer)

    # 8. Center Closed?
    is_closed = db.Column(db.String(10)) # Yes / No

    # 9. If Closed - Where kept?
    closed_location = db.Column(db.String(200))

    # 10. Photo
    photo_filename = db.Column(db.String(200))

# Create tables
with app.app_context():
    db.create_all()