from library import *
from settings import *
from models import *




@app.route('/')
def dashboard():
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
    project = HeadProject.query.get_or_404(hp_id)
    return render_template('project_detail.html', project=project)

@app.route('/head-project/<int:hp_id>/add-point', methods=['POST'])
def add_donation_point(hp_id):
    name = request.form.get('name')
    location = request.form.get('location')
    if name:
        db.session.add(DonationPoint(head_project_id=hp_id, name=name, location=location))
        db.session.commit()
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
@app.route('/collect/<int:dp_id>', methods=['GET', 'POST'])
def capture_form(dp_id):
    point = DonationPoint.query.get_or_404(dp_id)
    
    if request.method == 'POST':
        # Handle Image Upload
        filename = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file.filename != '':
                filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        new_entry = ReceiverEntry(
            donation_point_id=dp_id,
            district=request.form.get('district'),
            tahsil=request.form.get('tahsil'),
            status=request.form.get('status'),
            batch_no=request.form.get('batch_no'),
            box_count=request.form.get('box_count'),
            is_closed=request.form.get('is_closed'),
            closed_location=request.form.get('closed_location'),
            latitude=request.form.get('latitude'),
            longitude=request.form.get('longitude'),
            photo_filename=filename
        )
        db.session.add(new_entry)
        db.session.commit()
        return render_template('success.html', point=point)
        
    return render_template('capture_form.html', point=point)