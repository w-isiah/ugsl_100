from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, FileField, BooleanField, SelectField
from wtforms.validators import DataRequired

class VideoUploadForm(FlaskForm):
    title = StringField('Word / Phrase', validators=[DataRequired()])
    category = StringField('Category')
    description = TextAreaField('Description')
    video = FileField('Video File', validators=[DataRequired()])

class VideoEditForm(FlaskForm):
    title = StringField('Word / Phrase', validators=[DataRequired()])
    category = StringField('Category')
    description = TextAreaField('Description')
    approved = BooleanField('Approved')
