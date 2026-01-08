from apps import db
from datetime import datetime

class USLVideo(db.Model):
    __tablename__ = "usl_videos"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(100), nullable=True)
    description = db.Column(db.Text, nullable=True)

    filename = db.Column(db.String(255), nullable=False)

    approved = db.Column(db.Boolean, default=False)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<USLVideo {self.title}>"
