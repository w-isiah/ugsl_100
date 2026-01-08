from flask import Blueprint

blueprint = Blueprint(
    'videos_blueprint',  # endpoint prefix
    __name__,
    url_prefix=''
)
