from library import *
from settings import *
from models import *

import pandas as pd
from datetime import datetime

def import_school_data(file_path):
    # 1. Load the data, skipping the header metadata (starts at index 5)
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    # Cleanup: remove empty rows or rows where 'School Name' is missing
    df = df.dropna(subset=['School Name'])

    with app.app_context():
        # 2. Setup the Head Project
        project = HeadProject.query.filter_by(name="ADM Project").first()
        if not project:
            project = HeadProject(
                name="ADM Project", 
                description="Distribution of Millets based product"
            )
            db.session.add(project)
            db.session.commit()

        print(f"Starting import for {len(df)} records...")

        for index, row in df.iterrows():
            # --- DATE HANDLING ---
            raw_date = str(row['Date']).strip()
            
            # Fix the "206" typo to "2026"
            if raw_date.endswith('/206'):
                raw_date = raw_date.replace('/206', '/2026')
            
            try:
                # Handle DD/MM/YYYY format
                timestamp = datetime.strptime(raw_date, "%d/%m/%Y")
            except ValueError:
                print(f"Row {index}: Invalid date format '{raw_date}'. Skipping.")
                continue

            # --- SCHOOL & LOCATION HANDLING ---
            school_full_name = str(row['School Name']).strip()
            
            # Logic to extract District/Tahsil (Assuming: Name, Tahsil, District)
            parts = [p.strip() for p in school_full_name.split(',')]
            district = parts[-1] if len(parts) > 0 else "Unknown"
            tahsil = parts[-2] if len(parts) > 2 else (parts[-1] if len(parts) > 1 else "")

            # 3. Handle DonationPoint (The School)
            donation_point = DonationPoint.query.filter_by(name=school_full_name).first()
            if not donation_point:
                donation_point = DonationPoint(
                    head_project_id=project.id,
                    name=school_full_name,
                    location=district,
                    # Latitude/Longitude could be added here if available in Excel
                )
                db.session.add(donation_point)
                db.session.flush() # Flush to get donation_point.id

            # --- ENTRY HANDLING ---
            # 4. Create the ReceiverEntry
            # Mapping 'Quantity (Meals)' to 'box_count'
            try:
                qty = int(row['Quantity'])
            except:
                qty = 0

            new_entry = ReceiverEntry(
                donation_point_id=donation_point.id,
                timestamp=timestamp,
                district=district,
                tahsil=tahsil,
                box_count=qty,
                status='Delivered',
                form_status='Pending', # Admin needs to approve
                is_closed='No'
            )
            db.session.add(new_entry)

        # 5. Finalize Transaction
        try:
            db.session.commit()
            print("Import successful! Database updated.")
        except Exception as e:
            db.session.rollback()
            print(f"Database error: {e}")

if __name__ == "__main__":
    # Ensure this filename matches your actual file
    FILENAME = 'excelFiles/Delivery.csv'
    import_school_data(FILENAME)