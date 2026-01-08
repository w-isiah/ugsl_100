# -*- encoding: utf-8 -*-
"""
UGSL Videos Routes
"""

import os
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required
from werkzeug.utils import secure_filename

from apps import db
from apps.videos import blueprint as video_bp
from apps.videos.models import USLVideo
from apps.videos.forms import VideoUploadForm, VideoEditForm
from apps.videos.utils import allowed_file, generate_filename, ensure_upload_folder, get_upload_path

# ----------------------------
# ADMIN: List All Videos
# ----------------------------
@video_bp.route("/")
@login_required
def list_videos():
    """List all videos for admin."""
    videos = USLVideo.query.order_by(USLVideo.created_at.desc()).all()
    return render_template("videos/list.html", videos=videos)


# ----------------------------
# ADMIN: Upload Video
# ----------------------------
@video_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload_video():
    """Upload a new UGSL video."""
    form = VideoUploadForm()

    if form.validate_on_submit():
        file = form.video.data

        if not allowed_file(file.filename):
            flash("Only MP4, WEBM, and MOV files are allowed.", "danger")
            return redirect(request.url)

        # Ensure upload folder exists
        ensure_upload_folder()

        # Generate unique filename and save
        filename = generate_filename(file.filename)
        filepath = os.path.join(get_upload_path(), secure_filename(filename))
        file.save(filepath)

        # Create database record
        video = USLVideo(
            title=form.title.data,
            category=form.category.data,
            description=form.description.data,
            filename=filename,
        )
        db.session.add(video)
        db.session.commit()

        flash("UGSL video uploaded successfully!", "success")
        return redirect(url_for("videos_blueprint.list_videos"))

    return render_template("videos/upload.html", form=form)


# ----------------------------
# ADMIN: Edit / Approve Video
# ----------------------------
@video_bp.route("/<int:video_id>/edit", methods=["GET", "POST"])
@login_required
def edit_video(video_id):
    """Edit a video or approve it for public view."""
    video = USLVideo.query.get_or_404(video_id)
    form = VideoEditForm(obj=video)

    if form.validate_on_submit():
        video.title = form.title.data
        video.category = form.category.data
        video.description = form.description.data
        video.approved = form.approved.data

        db.session.commit()
        flash("Video updated successfully.", "success")
        return redirect(url_for("videos_blueprint.list_videos"))

    return render_template("videos/edit.html", form=form, video=video)


# ----------------------------
# ADMIN: Delete Video
# ----------------------------
@video_bp.route("/<int:video_id>/delete", methods=["POST"])
@login_required
def delete_video(video_id):
    """Delete a video from database and filesystem."""
    video = USLVideo.query.get_or_404(video_id)

    video_path = os.path.join(get_upload_path(), video.filename)
    if os.path.exists(video_path):
        os.remove(video_path)

    db.session.delete(video)
    db.session.commit()

    flash("Video deleted successfully.", "warning")
    return redirect(url_for("videos_blueprint.list_videos"))


# ----------------------------
# PUBLIC: List Approved Videos
# ----------------------------
@video_bp.route("/public")
def public_videos():
    """Public view: Only approved videos."""
    videos = USLVideo.query.filter_by(approved=True).order_by(USLVideo.created_at.desc()).all()
    return render_template("videos/public_list.html", videos=videos)
