from flask import Flask, jsonify, render_template, request
import logging
import os

# Load variables from a local .env file when not running in production
if os.environ.get('ENV') != 'production':
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from controllers.auth import auth_bp
from controllers.routes import configure_routes
from models import db
from models.user import User
from models.novel import Novel  # noqa: F401  (registers the table with SQLAlchemy)
from models.job import Job  # noqa: F401  (registers the table with SQLAlchemy)

IS_PRODUCTION = os.environ.get('ENV') == 'production'

app = Flask(__name__, static_folder='.', static_url_path='')

# Secret key is required for sessions and signed tokens.
secret_key = os.environ.get('SECRET_KEY')
if not secret_key:
    if IS_PRODUCTION:
        raise RuntimeError('SECRET_KEY environment variable must be set in production.')
    secret_key = 'dev-secret-key-change-me'
app.config['SECRET_KEY'] = secret_key

#  Database URL resolution:
#   1. JAWSDB_MARIA_URL  - set by the Heroku JawsDB Maria add-on.
#   2. DATABASE_URL      - generic override for local dev or other hosts.
#   3. sqlite:///local.db - local fallback.
# JawsDB exposes a mysql:// URL; SQLAlchemy needs an explicit driver, so we
# rewrite it to mysql+pymysql://.
database_url = (
    os.environ.get('JAWSDB_MARIA_URL')
    or os.environ.get('DATABASE_URL')
    or 'sqlite:///local.db'
)
if database_url.startswith('mysql://'):
    database_url = database_url.replace('mysql://', 'mysql+pymysql://', 1)
app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# pool_pre_ping issues a lightweight "SELECT 1" before each connection is
# handed to a request, so a stale or dropped connection is detected and
# replaced before it causes an error mid-request.
# pool_recycle discards connections older than N seconds; 1800 (30 min) is
# a safe default for PostgreSQL which has no short server-side idle timeout.
# pool_size / max_overflow are omitted for SQLite (which uses a StaticPool
# and rejects those arguments); for all other databases they cap connections
# at sensible values for Replit's connection limits.
_engine_options = {
    'pool_pre_ping': True,
    'pool_recycle': 1800,
}
if not database_url.startswith('sqlite'):
    _engine_options['pool_size'] = 5
    _engine_options['max_overflow'] = 10
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = _engine_options

# Determine if the environment is production or development
if IS_PRODUCTION:
    app.config['TESTING'] = False
    app.config['SESSION_COOKIE_SECURE'] = True
    app.config['REMEMBER_COOKIE_SECURE'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
else:
    app.config['TESTING'] = True

db.init_app(app)
migrate = Migrate(app, db)

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.init_app(app)

_logger = logging.getLogger(__name__)

# CSRF protection for HTML form POSTs. JSON API endpoints used by scripts.js
# (/novel-gen, /create-pdf) are exempted inside controllers/routes.py; those
# endpoints require an authenticated session plus user-supplied data an
# attacker cannot forge, so CSRF exposure there is negligible.
csrf = CSRFProtect(app)

# Rate limiting. In production, set RATELIMIT_STORAGE_URI (e.g. to a Heroku
# Redis URL) so limits are shared across dynos. Without it Flask-Limiter uses
# in-memory storage which is per-process only.
limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=['200 per hour'],
    storage_uri=os.environ.get('RATELIMIT_STORAGE_URI', 'memory://'),
    headers_enabled=True,
)


@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except Exception:
        _logger.warning('Could not load user %s from DB', user_id, exc_info=True)
        return None


def _is_json_request():
    """Return True when the client expects a JSON response."""
    return (request.is_json
            or request.path.startswith('/api/')
            or request.accept_mimetypes.best == 'application/json')


from sqlalchemy.exc import DatabaseError, OperationalError  # noqa: E402


@app.errorhandler(OperationalError)
@app.errorhandler(DatabaseError)
def handle_db_error(exc):
    """Return a friendly response when the database is unreachable."""
    _logger.error('Database error during request %s %s: %s',
                  request.method, request.path, exc)
    try:
        db.session.rollback()
    except Exception:
        pass
    if _is_json_request():
        return jsonify({
            'error': 'Database is temporarily unavailable. Please try again shortly.'
        }), 503
    return render_template('db_error.html'), 503


app.register_blueprint(auth_bp)
configure_routes(app, csrf=csrf, limiter=limiter)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)