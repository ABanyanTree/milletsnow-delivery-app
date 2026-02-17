import base64
from library import *
from settings import *
from models import *



@app.route('/')
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')

    # Check if username exists and password matches
    if username in USERS and USERS[username] == password:
        session['Username'] = username
        return redirect(url_for('dashboard'))
    else:
        flash("Invalid username or password!")
        return redirect(url_for('home'))
    
@app.route('/logout')
def logout():
    session.pop('Username', None)
    print("User logged out.")
    print(session)
    return redirect(url_for('home'))


@app.route('/dashboard')
def dashboard():
    if 'Username' not in session:
        return redirect(url_for('home'))
    projects = HeadProject.query.all()
    return render_template('dashboard.html', projects=projects)

@app.route('/head-project/create', methods=['POST'])
def create_head_project():

    name = request.form.get('name')
    desc = request.form.get('description')
    if name:
        db.session.add(HeadProject(name=name, description=desc))
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/head-project/<int:hp_id>/update', methods=['POST'])
def update_head_project(hp_id):

    project = HeadProject.query.get_or_404(hp_id)
    project.name = request.form.get('name')
    project.description = request.form.get('description')
    db.session.commit()
    return redirect(url_for('view_project', hp_id=hp_id))

@app.route('/head-project/<int:hp_id>')
def view_project(hp_id):
    if 'Username' not in session:
        return redirect(url_for('home'))
    project = HeadProject.query.get_or_404(hp_id)
    return render_template('project_detail.html', project=project)


@app.route('/entry/status/<int:entry_id>/<string:action>')
def update_entry_status(entry_id, action):
    entry = ReceiverEntry.query.get_or_404(entry_id)
    
    if action == 'approve':
        entry.form_status = 'Approved'
    elif action == 'reject':
        entry.form_status = 'Rejected'
    elif action == 'reset':
        entry.form_status = 'Pending'
        
    db.session.commit()
    # Redirect back to the page the user came from (the project detail page)
    return redirect(request.referrer)


@app.route('/entry/edit/<int:entry_id>', methods=['POST'])
def edit_entry_details(entry_id):
    entry = ReceiverEntry.query.get_or_404(entry_id)
    ts = int(time.time())

    # 1. Handle School Short Form (Stored in signature_filename)
    short_form = request.form.get('short_form')
    if short_form:
        entry.signature_filename = short_form

    # 2. Handle Box Image Upload to S3
    if 'boxes' in request.files:
        file = request.files['boxes']
        if file and file.filename != '':
            clean_name = secure_filename(file.filename)
            # Unique filename for S3
            s3_filename = f"{ts}_boxes_{clean_name}"
            
            try:
                s3_client.upload_fileobj(
                    file,
                    S3_BUCKET_NAME,
                    s3_filename,
                    ExtraArgs={'ContentType': file.content_type}
                )
                # Construct and store the URL in photo_filename column
                photo_url = f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{s3_filename}"
                entry.photo_filename = photo_url
                
            except Exception as e:
                print(f"S3 Photo Upload Error: {e}")

    # 3. Update other fields
    new_batch = request.form.get('batch_no')
    new_boxes_count = request.form.get('box_count')
    
    if new_batch: entry.batch_no = new_batch
    if new_boxes_count: entry.box_count = int(new_boxes_count)
        
    db.session.commit()
    flash('Entry updated successfully!', 'success')
    return redirect(request.referrer)










@app.route('/head-project/<int:hp_id>/add-point', methods=['POST'])
def add_donation_point(hp_id):
    name = request.form.get('name')
    location = request.form.get('location')
    latitude=request.form.get('latitude')
    longitude=request.form.get('longitude')
    if name:
        db.session.add(DonationPoint(head_project_id=hp_id, name=name, location=location, latitude=latitude, longitude=longitude))
        db.session.commit()
    flash('School added successfully!', 'success')
    return redirect(url_for('view_project', hp_id=hp_id))

@app.route('/donation-point/<int:dp_id>/delete')
def delete_donation_point(dp_id):
    point = DonationPoint.query.get_or_404(dp_id)
    hp_id = point.head_project_id
    db.session.delete(point)
    db.session.commit()
    return redirect(url_for('view_project', hp_id=hp_id))

@app.route('/entry/<int:entry_id>/delete')
def delete_entry(entry_id):
    entry = ReceiverEntry.query.get_or_404(entry_id)
    hp_id = entry.donation_point.head_project_id
    # Optional: Delete the image file here to save space
    db.session.delete(entry)
    db.session.commit()
    return redirect(url_for('view_project', hp_id=hp_id))

# --- QR GENERATION ---
@app.route('/donation-point/<int:dp_id>/qr')
def generate_qr(dp_id):
    point = DonationPoint.query.get_or_404(dp_id)
    target_url = url_for('capture_form', dp_id=dp_id, _external=True)
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(target_url)
    qr.make(fit=True)
    img = qr.make_image(fill='black', back_color='white')
    buffer = io.BytesIO()
    img.save(buffer, 'PNG')
    buffer.seek(0)
    return send_file(buffer, mimetype='image/png', download_name=f'qr_{dp_id}.png')

# --- PUBLIC FORM ---
# @app.route('/collect/<int:dp_id>', methods=['GET', 'POST'])
# def capture_form(dp_id):
#     point = DonationPoint.query.get_or_404(dp_id)
    
#     if request.method == 'POST':
#         ts = datetime.now().timestamp()
        
#         # 1. Handle Photo Upload (Existing)
#         photo_filename = None
#         if 'photo' in request.files:
#             file = request.files['photo']
#             if file.filename != '':
#                 photo_filename = secure_filename(f"{ts}_proof_{file.filename}")
#                 file.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))

#         # 2. Handle Signature Upload (NEW)
#         signature_filename = None
#         sig_data = request.form.get('signature_data') # This is the Base64 string
        
#         if sig_data and ',' in sig_data:
#             try:
#                 # Format is usually: "data:image/png;base64,iVBORw0KGgoAAA..."
#                 # We need to split at the comma
#                 header, encoded = sig_data.split(",", 1)
#                 data = base64.b64decode(encoded)
                
#                 signature_filename = f"{ts}_sig_{dp_id}.png"
#                 sig_path = os.path.join(app.config['UPLOAD_FOLDER'], signature_filename)
                
#                 with open(sig_path, "wb") as f:
#                     f.write(data)
#             except Exception as e:
#                 print(f"Signature save error: {e}")

#         # 3. Create Database Entry
#         new_entry = ReceiverEntry(
#             donation_point_id=dp_id,
#             district=request.form.get('district'),
#             tahsil=request.form.get('tahsil'),
            
#             # New Fields
#             receiver_name=request.form.get('receiver_name'),
#             signature_filename=signature_filename,
#             form_status='Pending', # Default status for Admin approval
            
#             status=request.form.get('status'),
#             batch_no=request.form.get('batch_no'),
#             box_count=request.form.get('box_count'),
#             is_closed=request.form.get('is_closed'),
#             closed_location=request.form.get('closed_location'),
#             latitude=request.form.get('latitude'),
#             longitude=request.form.get('longitude'),
#             photo_filename=photo_filename
#         )
        
#         db.session.add(new_entry)
#         db.session.commit()
        
#         return render_template('success.html', point=point)
        
#     return render_template('capture_form.html', point=point)



@app.route('/collect/<int:dp_id>', methods=['GET', 'POST'])
def capture_form(dp_id):
    point = DonationPoint.query.get_or_404(dp_id)
    
    if request.method == 'POST':
        ts = datetime.now().timestamp()
        
        # Initialize URL variables
        photo_url = None
        signature_url = None

        # ---------------------------------------------------------
        # 1. Handle Photo Upload
        # ---------------------------------------------------------
        if 'photo' in request.files:
            file = request.files['photo']
            if file.filename != '':
                clean_name = secure_filename(file.filename)
                photo_filename = f"{ts}_proof_{clean_name}"
                
                try:
                    s3_client.upload_fileobj(
                        file,
                        S3_BUCKET_NAME,
                        photo_filename,
                        ExtraArgs={'ContentType': file.content_type}
                    )
                    # Construct the URL
                    photo_url = f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{photo_filename}"
                    
                except Exception as e:
                    print(f"S3 Photo Upload Error: {e}")

        # ---------------------------------------------------------
        # 2. Handle Signature Upload
        # ---------------------------------------------------------
        sig_data = request.form.get('signature_data')
        
        if sig_data and ',' in sig_data:
            try:
                header, encoded = sig_data.split(",", 1)
                data = base64.b64decode(encoded)
                signature_filename = f"{ts}_sig_{dp_id}.png"
                
                s3_client.put_object(
                    Bucket=S3_BUCKET_NAME,
                    Key=signature_filename,
                    Body=data,
                    ContentType='image/png'
                )
                # Construct the URL
                signature_url = f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{signature_filename}"
                
            except Exception as e:
                print(f"S3 Signature Upload Error: {e}")

        # ---------------------------------------------------------
        # 3. Create Database Entry (Storing URLs)
        # ---------------------------------------------------------
        new_entry = ReceiverEntry(
            donation_point_id=dp_id,
            district=request.form.get('district'),
            tahsil=request.form.get('tahsil'),
            receiver_name=request.form.get('receiver_name'),
            
            # --- CHANGE: Storing the full URL string here ---
            # Ensure your DB columns are VARCHAR(255) or TEXT to fit the length
            signature_filename=signature_url, 
            photo_filename=photo_url,
            
            form_status='Pending',
            status=request.form.get('status'),
            batch_no=request.form.get('batch_no'),
            box_count=request.form.get('box_count'),
            is_closed=request.form.get('is_closed'),
            closed_location=request.form.get('closed_location'),
            latitude=request.form.get('latitude'),
            longitude=request.form.get('longitude')
        )
        
        db.session.add(new_entry)
        db.session.commit()
        
        return render_template('success.html', point=point)
        
    return render_template('capture_form.html', point=point)




@app.route('/export_project/<int:hp_id>')
def export_project_data(hp_id):
    # 1. Get the project
    project = HeadProject.query.get_or_404(hp_id)
    
    # 2. Prepare list to hold flattened data
    data_list = []

    # 3. Iterate through points and their entries
    # Note: efficient way is to query DB directly, but using relationship loops 
    # is often easier to read for moderate data sizes.
    for point in project.donation_points:
        for entry in point.entries:
            data_list.append({
                'Project ID': project.id,
                'Project Name': project.name,
                'Delivery Point ID': point.id,
                'School/Point Name': point.name,
                'Point Location': point.location,
                'Point Lat': point.latitude,
                'Point Long': point.longitude,
                'Entry ID': entry.id,
                'Timestamp': entry.timestamp,
                'Entry Lat': entry.latitude,
                'Entry Long': entry.longitude,
                'District': entry.district,
                'Tahsil': entry.tahsil,
                'Receiver Name': entry.receiver_name,
                'Batch No': entry.batch_no,
                'Meals Count': entry.box_count,
                'Status': entry.status,
                'Is Closed': entry.is_closed,
                'Closed Location': entry.closed_location,
                'Form Status': entry.form_status,
                'Photo Filename': entry.photo_filename,
                'Signature Filename': entry.signature_filename
            })
            
    # 4. Handle case with no data
    if not data_list:
        # Create an empty DF with columns if no data exists to avoid errors
        df = pd.DataFrame(columns=['Project Name', 'Message'])
        df.loc[0] = [project.name, "No entries found for this project"]
    else:
        df = pd.DataFrame(data_list)

    # 5. Write to BytesIO buffer
    output = io.BytesIO()
    # Use ExcelWriter to save the file
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Project Data')

    output.seek(0)
    
    # 6. Return the file
    filename = f"{project.name.replace(' ', '_')}_Data.xlsx"
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename
    )


@app.route('/edit-school/<int:dp_id>', methods=['POST'])
def edit_school(dp_id):
    point = DonationPoint.query.get_or_404(dp_id)
    point.name = request.form.get('name')
    point.location = request.form.get('location')
    db.session.commit()
    flash('School updated successfully!', 'success')
    return redirect(url_for('view_project', hp_id=point.head_project_id))


@app.route('/bulk-delete-entries', methods=['POST'])
def bulk_delete_entries():
    entry_ids = request.form.getlist('entry_ids')
    if not entry_ids:
        flash('No entries selected', 'warning')
        return redirect(request.referrer)
        
    ReceiverEntry.query.filter(ReceiverEntry.id.in_(entry_ids)).delete(synchronize_session=False)
    db.session.commit()
    flash(f'Deleted {len(entry_ids)} entries.', 'success')
    return redirect(request.referrer)