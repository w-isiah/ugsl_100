# -*- encoding: utf-8 -*-
"""
UGSL Flask App Initialization
"""

import os
from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from importlib import import_module

# -------------------------
# Global Extensions
# -------------------------
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "authentication.login"  # default login route

# -------------------------
# Register Flask Extensions
# -------------------------
def register_extensions(app):
    db.init_app(app)
    login_manager.init_app(app)

# -------------------------
# Register Blueprints
# -------------------------
def register_blueprints(app):
    """
    Automatically registers blueprints from the given modules.
    Supports 'apps.<module>.routes' and fallback 'apps.<module>_routes'.
    """
    module_names = ('authentication', 'home', 'dyn_dt', 'charts', 'videos')

    for module_name in module_names:
        module = None
        tried = []

        for mod_path in (f'apps.{module_name}.routes', f'apps.{module_name}_routes'):
            tried.append(mod_path)
            try:
                module = import_module(mod_path)
                break
            except ModuleNotFoundError:
                module = None
            except Exception as e:
                print(f"> Error importing {mod_path}: {e}")
                module = None

        if not module:
            print(f"> Warning: Could not find routes module for apps.{module_name} (tried: {', '.join(tried)})")
            continue

        # Accept 'blueprint' or 'bp' as the blueprint variable name
        bp = getattr(module, 'blueprint', None) or getattr(module, 'bp', None)
        if bp:
            app.register_blueprint(bp)
            print(f"> Registered blueprint: {bp.name} from {module.__name__}")
        else:
            print(f"> Warning: module {module.__name__} has no 'blueprint' or 'bp'; skipping")

# -------------------------
# OAuth Blueprints (Optional)
# -------------------------
try:
    from apps.authentication.oauth import github_blueprint, google_blueprint
except ModuleNotFoundError:
    github_blueprint = None
    google_blueprint = None

# -------------------------
# Create Flask App
# -------------------------
def create_app(config_class):
    """
    Initialize Flask app with:
        - Config
        - Extensions
        - Blueprints
        - OAuth
    """
    # Compute absolute paths
    templates_dir = os.path.join(os.path.dirname(config_class.BASE_DIR), 'templates')
    static_dir = os.path.join(os.path.dirname(config_class.BASE_DIR), 'static')

    print(f" > TEMPLATES_FOLDER: {templates_dir}")
    print(f" > STATIC_FOLDER:    {static_dir}")

    app = Flask(
        __name__,
        static_url_path='/static',
        template_folder=templates_dir,
        static_folder=static_dir
    )

    # Load configuration
    app.config.from_object(config_class)

    # Register extensions
    register_extensions(app)

    # Register blueprints
    register_blueprints(app)

    # Register OAuth blueprints if available
    if github_blueprint:
        app.register_blueprint(github_blueprint, url_prefix="/login")
    if google_blueprint:
        app.register_blueprint(google_blueprint, url_prefix="/login")
    

    # Optional: default flash category mapping
    @app.context_processor
    def inject_flash_categories():
        return dict(flash_categories={
            'message': 'info',
            'error': 'danger',
            'warning': 'warning',
            'success': 'success'
        })

    return app
