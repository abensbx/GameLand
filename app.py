from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user, login_required


db = SQLAlchemy()
migrate = Migrate()

login_manager = LoginManager()
login_manager.session_protection = "strong"
login_manager.login_view = "home_page"
login_manager.login_message_category = "fail_flash"
login_manager.login_message = "Авторизуйтесь"

def create_app():
    app = Flask(__name__)
    app.url_map.strict_slashes = False

    app.config['SECRET_KEY'] = 'fc69c7857218c4ab99492baa15d57ae2d23942cf'
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///database.db"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = True
    # app.permanent_session_lifetime = datetime.timedelta(days=10)

    login_manager.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)
    
    return app