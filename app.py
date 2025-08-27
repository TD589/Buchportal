# /var/www/buchportal/app.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from config import Config
from models import db, User
from routes.book import book_bp
from flask_migrate import Migrate
from datetime import datetime
from dotenv import load_dotenv
import logging
import os
load_dotenv()


login_manager = LoginManager()
mail = Mail()

app = Flask(__name__, static_url_path='/buchportal/static')
app.config.from_object(Config)

# Logging konfigurieren
if not app.debug:
    log_level = os.environ.get('LOG_LEVEL', 'INFO').upper()
    log_file = os.environ.get('LOG_FILE', 'buchportal.log')
    
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s %(levelname)s %(name)s %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    app.logger.setLevel(getattr(logging, log_level))
    app.logger.info('Buchportal startup')

db.init_app(app)
migrate = Migrate(app, db)

login_manager.init_app(app)
mail.init_app(app)

login_manager.login_view = 'auth.login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

#@login_required
#def admin_view():
#    if current_user.role != "admin":
#        return "Zugriff verweigert", 403

@app.context_processor
def inject_cache_bust():
    return {'cache_bust': datetime.utcnow().strftime("%Y%m%d%H%M%S")}

# 💡 Blueprint mit /buchportal prefix
from routes.auth import auth_bp
from routes.user import user_bp
from routes.main import main_bp
from routes.admin import admin_bp

app.register_blueprint(auth_bp, url_prefix="/buchportal/auth")
app.register_blueprint(user_bp, url_prefix="/buchportal/user")
app.register_blueprint(main_bp, url_prefix="/buchportal")
app.register_blueprint(admin_bp, url_prefix="/buchportal/admin")
app.register_blueprint(book_bp, url_prefix="/buchportal")

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5003)
