from routes.auth import auth_bp
from routes.assets import assets_bp


def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(assets_bp)