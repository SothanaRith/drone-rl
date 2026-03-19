"""
API Package
===========
Registers the API blueprint with the Flask app.
"""

from dashboard.api.routes import api_bp


def init_app(app):
    """Initialize API with Flask app."""
    app.register_blueprint(api_bp)
