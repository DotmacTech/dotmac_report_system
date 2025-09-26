from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_socketio import SocketIO
from flask_apscheduler import APScheduler
from flask_cors import CORS
from flask_caching import Cache
from flask_restx import Api
from config import config

db = SQLAlchemy()
migrate = Migrate()
socketio = SocketIO(cors_allowed_origins="*")
scheduler = APScheduler()
cache = Cache()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    socketio.init_app(app, async_mode='eventlet')
    scheduler.init_app(app)
    cache.init_app(app)
    CORS(app)
    
    # Initialize API
    api = Api(app, doc='/api/docs/', 
              title='Customer Support API',
              description='Comprehensive customer support reporting system')
    
    # Register blueprints
    from app.resources import register_resources
    register_resources(api)
    
    from app.webhook import webhook_bp
    app.register_blueprint(webhook_bp)
    
    # Start scheduler
    if not app.debug or os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        scheduler.start()
    
    return app