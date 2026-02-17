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
    latitude = db.Column(db.String(50))  # GPS Latitude
    longitude = db.Column(db.String(50)) # GPS Longitude
    entries = db.relationship('ReceiverEntry', backref='donation_point', lazy=True, cascade="all, delete-orphan")

class ReceiverEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donation_point_id = db.Column(db.Integer, db.ForeignKey('donation_point.id'), nullable=False)
    
    # 1. Place & Time
    timestamp = db.Column(db.DateTime, default=datetime.now)
    latitude = db.Column(db.String(50))
    longitude = db.Column(db.String(50))

    # 2. District & Tahsil
    district = db.Column(db.String(100))
    tahsil = db.Column(db.String(100))

    # 3. Receiver Info (NEW)
    receiver_name = db.Column(db.String(100)) # Name of person accepting
    signature_filename = db.Column(db.String(200)) # Path to signature image

    # 5. Status
    status = db.Column(db.String(50)) 

    # 6. Batch No
    batch_no = db.Column(db.String(50))

    # 7. No of Boxes
    box_count = db.Column(db.Integer)

    # 8. Center Closed?
    is_closed = db.Column(db.String(10)) 
    closed_location = db.Column(db.String(200))

    # 10. Photo
    photo_filename = db.Column(db.String(200))

    # 11. Admin Process (NEW)
    # Default is 'Pending', can be changed to 'Approved' or 'Rejected' by admin
    form_status = db.Column(db.String(20), default='Pending')

# Create tables
with app.app_context():
    db.create_all()