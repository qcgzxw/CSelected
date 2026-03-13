from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_admin import Admin
from flask_cors import CORS

from app.config import config

db = SQLAlchemy()
migrate = Migrate()
flask_admin = Admin(name='Hardware Ladder', template_mode='bootstrap3')

_admin_views_registered = False


def create_app(config_name='default'):
    global _admin_views_registered

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:5173", "http://127.0.0.1:5173", "*"],
            "methods": ["GET", "POST", "PUT", "DELETE"]
        }
    })

    # Register blueprints
    from app.api.routers import routers_bp
    app.register_blueprint(routers_bp, url_prefix='/api')

    from app.api.rankings import rankings_bp
    app.register_blueprint(rankings_bp, url_prefix='/api')

    from app.api.compare import compare_bp
    app.register_blueprint(compare_bp, url_prefix='/api')

    from app.api.meta import meta_bp
    app.register_blueprint(meta_bp, url_prefix='/api')

    # Only init Flask-Admin in non-testing mode
    if not app.config.get('FLASK_ADMIN_DISABLED', False):
        flask_admin.init_app(app)
        if not _admin_views_registered:
            with app.app_context():
                from app.models.router import Router
                from app.admin.views import RouterAdminView
                flask_admin.add_view(RouterAdminView(Router, db.session, name='路由器'))
            _admin_views_registered = True

    return app