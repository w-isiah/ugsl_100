from flask import Blueprint, render_template, request, jsonify, current_app, url_for
from werkzeug.utils import secure_filename
import os
from apps import db
from apps.models import Media, Sign, Annotation
import datetime as dt

bp = Blueprint('ugsl', __name__, url_prefix='/')

# Upload page (renders signs for selection)
@bp.route('/upload')
def upload_page():
    signs = Sign.query.order_by(Sign.code).all()
    return render_template('ugsl/upload.html', signs=signs)

# Media detail page
@bp.route('/media/<int:media_id>')
def media_detail(media_id):
    media = Media.query.get_or_404(media_id)
    # simple storage: serve from /uploads/<filename> (dev only)
    media_url = url_for('static', filename='uploads/' + media.filename)
    thumbnails = []  # populate if you store thumbnails
    annotations = Annotation.query.filter_by(media_id=media.id).order_by(Annotation.created_at.desc()).all()
    return render_template('ugsl/media_detail.html', media=media, media_url=media_url, thumbnails=thumbnails, annotations=annotations)

# API: upload endpoint (multipart)
@bp.route('/api/uploads', methods=['POST'])
def api_upload():
    f = request.files.get('file')
    if not f:
        return 'Missing file', 400
    filename = secure_filename(f.filename)
    # store in static/uploads/ for dev - you should use object storage in prod
    upload_folder = os.path.join(current_app.root_path, 'static', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)
    save_path = os.path.join(upload_folder, filename)
    f.save(save_path)

    media_type = request.form.get('media_type', 'video')
    sign_id = request.form.get('sign_id') or None

    duration = None
    # Optional: inspect duration with ffprobe for video

    media = Media(
        sign_id=sign_id,
        user_id=None,
        media_type=media_type,
        filename=filename,
        content_type=f.mimetype,
        duration=duration,
        processed=False,
        created_at=dt.datetime.utcnow()
    )
    db.session.add(media)
    db.session.commit()

    # enqueue background job to process media (if you have celery)
    # send task here, e.g., process_media.delay(media.id)

    return jsonify({'id': media.id, 'filename': filename}), 201

# API: add annotation
@bp.route('/api/media/<int:media_id>/annotations', methods=['POST'])
def api_annotations(media_id):
    media = Media.query.get_or_404(media_id)
    data = request.get_json() or {}
    label = data.get('label') or ''
    start_time = data.get('start_time')
    end_time = data.get('end_time')
    annotator_id = data.get('annotator_id')

    ann = Annotation(
        media_id=media.id,
        annotator_id=annotator_id,
        label=label,
        start_time=start_time,
        end_time=end_time,
        confidence=None,
        notes=None,
        created_at=dt.datetime.utcnow()
    )
    db.session.add(ann)
    db.session.commit()

    return jsonify({
        'id': ann.id,
        'label': ann.label,
        'start_time': ann.start_time,
        'end_time': ann.end_time,
        'created_at': ann.created_at.isoformat()
    }), 201