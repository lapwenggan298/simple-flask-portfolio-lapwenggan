import os

from dotenv import load_dotenv
from flask import Flask

# load environment variables
load_dotenv()
# create and configure app
def create_app(test_config=None):
    """
    Create FolioAndBlogs App and Set up with blueprints
    """
    app = Flask(__name__, instance_relative_config=True)

    #config/get environment variables
    app.config.from_mapping(
        # Set Up
        SECRET_KEY = os.getenv('SECRET_KEY'),

        # Database Configuration
        DB_NAME = os.getenv('DB_NAME'),
        DB_USER = os.getenv('DB_USER'),
        DB_PASSWORD = os.getenv('DB_PASSWORD'),
        DB_HOST = os.getenv('DB_HOST'),
        DB_PORT = os.getenv('DB_PORT'),
    )

    if test_config is None:
        app.config.from_pyfile('config.py', silent = True)
    else:
        app.config.from_mapping(test_config)

    from . import db
    db.init_app(app)

    from . import auth
    app.register_blueprint(auth.bp)

    # Set up white noise in app middleware/wsgi
    if os.getenv('FLASK_ENV') == 'production':
        from whitenoise import WhiteNoise
        static_dir = os.path.join(app.root_path, 'static')
        # max_age value from stackOverflow and Gemini.
        app.wsgi_app = WhiteNoise(app.wsgi_app, root = static_dir, max_age = 2592000, prefix = 'static/',)


    return app