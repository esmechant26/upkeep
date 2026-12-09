from routes.auth import auth_bp
from routes.assets import assets_bp
from routes.maintenance import maintenance_bp


def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(assets_bp)
    app.register_blueprint(maintenance_bp)