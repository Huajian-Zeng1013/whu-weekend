import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'whu-weekend-dev-key-2024')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(
        os.path.join(basedir, 'instance'), 'whu.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
