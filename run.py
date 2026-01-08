# -*- encoding: utf-8 -*-
"""
UGSL Flask App Runner (MySQL Only)
"""

import os
from flask_migrate import Migrate
from flask_minify import Minify
from sys import exit

from apps import create_app, db
from apps.config import config_dict

# -------------------------
# Determine configuration
# -------------------------
DEBUG = os.getenv('DEBUG', 'False').lower() in ['true', '1', 'yes']
config_mode = 'Debug' if DEBUG else 'Production'

try:
    app_config = config_dict[config_mode]
except KeyError:
    exit('Error: Invalid config mode. Expected values [Debug, Production]')

# -------------------------
# Create Flask app
# -------------------------
app = create_app(app_config)

# -------------------------
# Database initialization (MySQL only)
# -------------------------
with app.app_context():
    try:
        db.create_all()
    except Exception as e:
        exit(f"> Fatal Database Error: {e}\nMake sure your MySQL server is running and the credentials in .env are correct.")

# -------------------------
# Flask-Migrate
# -------------------------
migrate = Migrate(app, db)

# -------------------------
# Minify for production
# -------------------------
if not DEBUG:
    Minify(app=app, html=True, js=False, cssless=False)

# -------------------------
# Debug Logging
# -------------------------
if DEBUG:
    app.logger.info(f'DEBUG            = {DEBUG}')
    app.logger.info(f'Page Compression = {"FALSE" if DEBUG else "TRUE"}')
    app.logger.info(f'DBMS             = {app_config.SQLALCHEMY_DATABASE_URI}')

# -------------------------
# Run the app
# -------------------------
if __name__ == "__main__":
    app.run(debug=DEBUG)
