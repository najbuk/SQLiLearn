"""
SQLiLearn - Flask Backend Application
Main application file with routes and API endpoints
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from functools import wraps
import os
import time
import mysql.connector


basedir = os.path.abspath(os.path.dirname(__file__))


app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    'sqlite:///' + os.path.join(basedir, 'data', 'sqlilearn.db'),
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# ==================== DATABASE MODELS ====================


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Lab(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(50), nullable=False)
    estimated_time = db.Column(db.Integer, default=0)
    flag = db.Column(db.String(255), nullable=False)
    points = db.Column(db.Integer, default=0)
    order = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'difficulty': self.difficulty,
            'estimated_time': self.estimated_time,
            'flag': self.flag,
            'points': self.points,
            'order': self.order,
        }


class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lab_id = db.Column(db.Integer, db.ForeignKey('lab.id'), nullable=False)
    question = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_answer = db.Column(db.String(1), nullable=False)
    explanation = db.Column(db.Text, nullable=False)
    order = db.Column(db.Integer, nullable=False, default=1)

    lab = db.relationship('Lab', backref='quizzes')

    def to_dict(self, include_answer: bool = True) -> dict:
        """Serialize quiz for API responses.

        When include_answer is False (used by the public quiz endpoint),
        return the options in a nested "options" dict that matches what
        the frontend expects in lab.html.
        """

        if not include_answer:
            # Shape expected by the lab quiz UI
            return {
                'id': self.id,
                'lab_id': self.lab_id,
                'question': self.question,
                'options': {
                    'A': self.option_a,
                    'B': self.option_b,
                    'C': self.option_c,
                    'D': self.option_d,
                },
                'order': self.order,
            }

        # Full shape including correct answer and explanation
        return {
            'id': self.id,
            'lab_id': self.lab_id,
            'question': self.question,
            'option_a': self.option_a,
            'option_b': self.option_b,
            'option_c': self.option_c,
            'option_d': self.option_d,
            'correct_answer': self.correct_answer,
            'explanation': self.explanation,
            'order': self.order,
        }


class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lab_id = db.Column(db.Integer, db.ForeignKey('lab.id'), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)
    score = db.Column(db.Integer, default=0)


class Attempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lab_id = db.Column(db.Integer, db.ForeignKey('lab.id'), nullable=False)
    submitted_flag = db.Column(db.Text, nullable=False)
    is_correct = db.Column(db.Boolean, default=False)
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow)


class QuizAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    selected_answer = db.Column(db.String(1), nullable=False)
    is_correct = db.Column(db.Boolean, default=False)
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow)


class Badge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon = db.Column(db.String(10), nullable=False)
    badge_type = db.Column(db.String(50), nullable=False)
    requirement = db.Column(db.String(120), nullable=False)
    points = db.Column(db.Integer, default=0)

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon': self.icon,
            'badge_type': self.badge_type,
            'requirement': self.requirement,
            'points': self.points,
        }


class UserBadge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    badge_id = db.Column(db.Integer, db.ForeignKey('badge.id'), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)


class AdminFeedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lab_id = db.Column(db.Integer, db.ForeignKey('lab.id'), nullable=False)
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    feedback = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'lab_id': self.lab_id,
            'admin_id': self.admin_id,
            'feedback': self.feedback,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


# ==================== AUTH DECORATORS ====================


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Authentication required'}), 401
            return redirect(url_for('login'))
        return f(*args, **kwargs)

    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': 'Admin access required'}), 401

        user = User.query.get(user_id)
        if not user or not user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403

        return f(*args, **kwargs)

    return decorated_function


# ==================== DOCKER SQL HELPERS ====================


LAB_DB_CONFIG = {
    # "port" is the host port (for running the app directly on the host)
    # "service_host"/"service_port" are the Docker network hostname/port
    1: {
        'port': 3307,
        'database': 'login_db',
        'service_host': 'lab1-login-bypass',
        'service_port': 3306,
    },
    2: {
        'port': 3308,
        'database': 'products_db',
        'service_host': 'lab2-union-sqli',
        'service_port': 3306,
    },
    3: {
        'port': 3309,
        'database': 'store_db',
        'service_host': 'lab3-error-based',
        'service_port': 3306,
    },
    4: {
        'port': 3310,
        'database': 'users_db',
        'service_host': 'lab4-blind-sqli',
        'service_port': 3306,
    },
    5: {
        'port': 3311,
        'database': 'accounts_db',
        'service_host': 'lab5-time-based',
        'service_port': 3306,
    },
    6: {
        'port': 3312,
        'database': 'profiles_db',
        'service_host': 'lab6-second-order',
        'service_port': 3306,
    },
    7: {
        'port': 3313,
        'database': 'xml_db',
        'service_host': 'lab7-xml-injection',
        'service_port': 3306,
    },
    8: {
        'port': 3314,
        'database': 'nosql_db',
        'service_host': 'lab8-nosql',
        'service_port': 3306,
    },
    9: {
        'port': 3315,
        'database': 'advanced_db',
        'service_host': 'lab9-advanced-union',
        'service_port': 3306,
    },
    10: {
        'port': 3316,
        'database': 'system_db',
        'service_host': 'lab10-command-injection',
        'service_port': 3306,
    },
}


def _get_mysql_connection(lab_id: int):
    cfg = LAB_DB_CONFIG.get(lab_id)
    if not cfg:
        raise ValueError(f'No Docker database configured for lab {lab_id}')

    last_error = None
    # 1) Prefer Docker network hostname when running inside docker-compose
    service_host = cfg.get('service_host')
    service_port = cfg.get('service_port', 3306)
    if service_host:
        try:
            return mysql.connector.connect(
                host=service_host,
                port=service_port,
                user='webapp',
                password='webapp123',
                database=cfg['database'],
                connection_timeout=3,
            )
        except mysql.connector.Error as e:
            last_error = e

    # 2) Fallback to host-local port (for running Flask on the host)
    try:
        return mysql.connector.connect(
            host='127.0.0.1',
            port=cfg['port'],
            user='webapp',
            password='webapp123',
            database=cfg['database'],
            connection_timeout=3,
        )
    except mysql.connector.Error as e:
        last_error = e

    if last_error:
        raise last_error
    raise ValueError(f'Could not connect to Docker database for lab {lab_id}')


def is_docker_available(lab_id: int) -> bool:
    try:
        conn = _get_mysql_connection(lab_id)
        conn.close()
        return True
    except mysql.connector.Error:
        return False


def execute_sql_on_docker(lab_id: int, query: str, params=None) -> dict:
    start_time = time.time()
    try:
        conn = _get_mysql_connection(lab_id)
        cursor = conn.cursor(dictionary=True)

        if params is not None:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        if cursor.with_rows:
            rows = [dict(row) for row in cursor.fetchall()]
        else:
            conn.commit()
            rows = []

        execution_time = round(time.time() - start_time, 4)
        cursor.close()
        conn.close()

        return {
            'success': True,
            'results': rows,
            'row_count': len(rows),
            'execution_time': execution_time,
        }
    except mysql.connector.Error as e:
        execution_time = round(time.time() - start_time, 4)
        return {
            'success': False,
            'error': str(e),
            'error_code': getattr(e, 'errno', None),
            'execution_time': execution_time,
        }


# ==================== BASIC PAGES & AUTH ====================


@app.route('/')
def index():
    """Homepage: render the login page.

    This keeps the 404 template's link (url_for('index')) working.
    """
    return render_template('login.html')


@app.route('/login')
def login():
    """Login page."""
    return render_template('login.html')


@app.route('/register')
def register():
    """Registration page."""
    return render_template('register.html')


@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard page (non-admin only).

    Admin users are redirected to the admin panel so they are not
    treated as part of the regular learner competition flow.
    """
    user = User.query.get(session['user_id'])
    if user and user.is_admin:
        return redirect(url_for('admin'))

    return render_template('dashboard.html')


@app.route('/admin')
@login_required
def admin():
    """Admin dashboard page."""
    user = User.query.get(session['user_id'])
    if not user or not user.is_admin:
        # Non-admin users should not see the admin page
        return redirect(url_for('dashboard'))
    return render_template('admin.html')


@app.route('/leaderboard')
@login_required
def leaderboard():
    """Leaderboard page."""
    return render_template('leaderboard.html')


@app.route('/help')
def help_page():
    """Help page."""
    return render_template('help.html')


@app.route('/settings')
@login_required
def settings():
    """User settings page."""
    return render_template('settings.html')


@app.route('/lab/<int:lab_id>')
@login_required
def lab(lab_id):
    """Single lab page with SQL editor and tutorial.

    The frontend JavaScript in lab.html will call the REST APIs
    (e.g. /api/labs/<lab_id>, /api/labs/<lab_id>/execute-sql, tutorials,
    hints, quiz, etc.), so this view only needs to render the template
    and pass the current lab_id.
    """
    return render_template('lab.html', lab_id=lab_id)


@app.route('/api/login', methods=['POST'])
def api_login():
    """Authenticate user and start a session."""
    data = request.get_json() or {}

    email = (data.get('email') or '').strip()
    password = data.get('password') or ''

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid email or password'}), 401

    session['user_id'] = user.id

    return jsonify({
        'success': True,
        'message': 'Login successful',
        'user': user.to_dict(),
    }), 200


@app.route('/api/register', methods=['POST'])
def api_register():
    """Register a new user account and start a session."""
    data = request.get_json() or {}

    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip()
    password = data.get('password') or ''

    if not name:
        return jsonify({'error': 'Name is required'}), 400
    if not email:
        return jsonify({'error': 'Email is required'}), 400
    if not password or len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        return jsonify({'error': 'Email is already registered'}), 400

    user = User(name=name, email=email, is_admin=False)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    session['user_id'] = user.id

    return jsonify({
        'success': True,
        'message': 'Registration successful',
        'user': user.to_dict(),
    }), 201


@app.route('/api/logout', methods=['POST'])
def api_logout():
    """Log the user out by clearing the session."""
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'}), 200


@app.route('/api/user', methods=['GET'])
@login_required
def api_get_user():
    """Get current user information"""
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify({
        'success': True,
        'user': user.to_dict()
    }), 200


@app.route('/api/user/update', methods=['POST'])
@login_required
def api_update_user():
    """Update user profile"""
    try:
        user_id = session['user_id']
        user = User.query.get(user_id)

        if not user:
            return jsonify({'error': 'User not found'}), 404

        data = request.get_json()

        # Update name
        if 'name' in data and data['name'].strip():
            user.name = data['name'].strip()

        # Update email (check if unique)
        if 'email' in data and data['email'].strip():
            new_email = data['email'].strip()
            existing_user = User.query.filter_by(email=new_email).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'error': 'Email already in use'}), 400
            user.email = new_email

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/user/change-password', methods=['POST'])
@login_required
def api_change_password():
    """Change user password"""
    try:
        user_id = session['user_id']
        user = User.query.get(user_id)

        if not user:
            return jsonify({'error': 'User not found'}), 404

        data = request.get_json()

        if not data.get('current_password') or not data.get('new_password'):
            return jsonify({'error': 'Current and new passwords are required'}), 400

        # Verify current password
        if not user.check_password(data['current_password']):
            return jsonify({'error': 'Current password is incorrect'}), 400

        # Set new password
        user.set_password(data['new_password'])
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Password changed successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/user/reset-progress', methods=['POST'])
@login_required
def api_reset_progress():
    """Reset all user progress"""
    try:
        user_id = session['user_id']

        # Delete all progress
        Progress.query.filter_by(user_id=user_id).delete()

        # Delete all attempts
        Attempt.query.filter_by(user_id=user_id).delete()

        # Delete all quiz attempts
        QuizAttempt.query.filter_by(user_id=user_id).delete()

        # Delete all badges
        UserBadge.query.filter_by(user_id=user_id).delete()

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'All progress has been reset'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/user/delete', methods=['POST'])
@login_required
def api_delete_user():
    """Delete user account"""
    try:
        user_id = session['user_id']
        user = User.query.get(user_id)

        if not user:
            return jsonify({'error': 'User not found'}), 404

        # Prevent admin deletion
        if user.is_admin:
            return jsonify({'error': 'Cannot delete admin account'}), 403

        # Delete all related data
        Progress.query.filter_by(user_id=user_id).delete()
        Attempt.query.filter_by(user_id=user_id).delete()
        QuizAttempt.query.filter_by(user_id=user_id).delete()
        UserBadge.query.filter_by(user_id=user_id).delete()
        AdminFeedback.query.filter_by(user_id=user_id).delete()

        # Delete user
        db.session.delete(user)
        db.session.commit()

        # Clear session
        session.clear()

        return jsonify({
            'success': True,
            'message': 'Account deleted successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ==================== API ENDPOINTS - LABS ====================

@app.route('/api/labs', methods=['GET'])
@login_required
def api_get_labs():
    """Get all labs with user progress and locked status"""
    user_id = session['user_id']

    # Get all labs ordered by sequence
    labs = Lab.query.order_by(Lab.order).all()

    # Get user's progress
    user_progress = {p.lab_id: p for p in Progress.query.filter_by(user_id=user_id).all()}

    # Build response with locked status
    labs_data = []
    previous_lab_completed = True  # Lab 1 is always unlocked

    for lab in labs:
        lab_dict = lab.to_dict()

        # Add progress information
        progress = user_progress.get(lab.id)
        lab_dict['completed'] = progress.completed if progress else False
        lab_dict['score'] = progress.score if progress else 0

        # Determine if lab is locked (must complete previous lab first)
        if lab.order == 1:
            lab_dict['locked'] = False  # Lab 1 is always unlocked
        else:
            # Check if previous lab is completed
            previous_lab_id = lab.id - 1
            previous_progress = user_progress.get(previous_lab_id)
            lab_dict['locked'] = not (previous_progress and previous_progress.completed)

        labs_data.append(lab_dict)

    return jsonify({
        'success': True,
        'labs': labs_data
    }), 200


@app.route('/api/labs/<int:lab_id>', methods=['GET'])
@login_required
def api_get_lab(lab_id):
    """Get specific lab details with lock check"""
    user_id = session['user_id']

    lab = Lab.query.get(lab_id)
    if not lab:
        return jsonify({'error': 'Lab not found'}), 404

    # Check if lab is locked (except Lab 1)
    if lab.order > 1:
        previous_lab_id = lab_id - 1
        previous_progress = Progress.query.filter_by(user_id=user_id, lab_id=previous_lab_id).first()

        if not (previous_progress and previous_progress.completed):
            return jsonify({
                'error': 'Lab is locked',
                'message': f'You must complete Lab {lab.order - 1} first to unlock this lab.',
                'locked': True,
                'required_lab': lab.order - 1
            }), 403

    # Get user's progress
    progress = Progress.query.filter_by(user_id=user_id, lab_id=lab_id).first()

    lab_dict = lab.to_dict()
    lab_dict['completed'] = progress.completed if progress else False
    lab_dict['score'] = progress.score if progress else 0
    lab_dict['locked'] = False  # If we got here, lab is unlocked

    return jsonify({
        'success': True,
        'lab': lab_dict
    }), 200


@app.route('/api/labs/<int:lab_id>/submit', methods=['POST'])
@login_required
def api_submit_flag(lab_id):
    """Submit flag for a lab"""
    try:
        user_id = session['user_id']
        data = request.get_json()

        if not data or not data.get('flag'):
            return jsonify({'error': 'Flag is required'}), 400

        # Get lab
        lab = Lab.query.get(lab_id)
        if not lab:
            return jsonify({'error': 'Lab not found'}), 404

        # Check if lab is locked (except Lab 1)
        if lab.order > 1:
            previous_lab_id = lab_id - 1
            previous_progress = Progress.query.filter_by(user_id=user_id, lab_id=previous_lab_id).first()

            if not (previous_progress and previous_progress.completed):
                return jsonify({
                    'error': 'Lab is locked',
                    'message': f'You must complete Lab {lab.order - 1} first.',
                    'locked': True
                }), 403
        
        submitted_flag = data['flag'].strip()

        # Allow for legacy/alternate flag values for specific labs.
        # This keeps existing databases working even if the
        # vulnerable app or Docker data expose a slightly different
        # flag string.
        alternate_flags = []
        if lab_id == 1:
            # Lab 1 vulnerable login portal currently shows this flag.
            alternate_flags.append('FLAG{SQL_1NJ3CT10N_B4S1CS}')

        is_correct = submitted_flag == lab.flag or submitted_flag in alternate_flags
        
        # Record attempt
        attempt = Attempt(
            user_id=user_id,
            lab_id=lab_id,
            submitted_flag=submitted_flag,
            is_correct=is_correct
        )
        db.session.add(attempt)
        
        # Update or create progress
        progress = Progress.query.filter_by(user_id=user_id, lab_id=lab_id).first()
        
        if is_correct:
            if not progress:
                progress = Progress(user_id=user_id, lab_id=lab_id)
                db.session.add(progress)
            
            if not progress.completed:
                progress.completed = True
                progress.completed_at = datetime.utcnow()
                progress.score = lab.points
        
        db.session.commit()

        # Check and award badges
        newly_earned_badges = []
        if is_correct:
            newly_earned_badges = check_and_award_badges(user_id)

        # Build response
        if is_correct:
            response = {
                'success': True,
                'correct': True,
                'message': '✅ Correct! Well done. Your progress has been updated.'
            }
        else:
            response = {
                'success': True,
                'correct': False,
                'message': '❌ Not quite. Try reviewing the hints or the lesson material.'
            }

        if is_correct:
            response['points'] = lab.points
            response['flag'] = lab.flag
            if newly_earned_badges:
                response['badges_earned'] = newly_earned_badges

        return jsonify(response), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/progress', methods=['GET'])
@login_required
def api_get_progress():
    """Get user's overall progress"""
    user_id = session['user_id']
    
    # Get all progress records
    progress_records = Progress.query.filter_by(user_id=user_id).all()
    
    # Calculate statistics
    total_labs = Lab.query.count()
    completed_labs = sum(1 for p in progress_records if p.completed)
    total_score = sum(p.score for p in progress_records)
    
    # Calculate level (simple formula: 1 level per 2 completed labs)
    level = max(1, (completed_labs // 2) + 1)
    
    return jsonify({
        'success': True,
        'progress': {
            'completed_labs': completed_labs,
            'total_labs': total_labs,
            'total_score': total_score,
            'level': level,
            'completion_percentage': (completed_labs / total_labs * 100) if total_labs > 0 else 0
        }
    }), 200


# ==================== API ENDPOINTS - QUIZ ====================

@app.route('/api/labs/<int:lab_id>/quiz', methods=['GET'])
@login_required
def api_get_quiz(lab_id):
    """Get quiz questions for a lab"""
    try:
        # Check if lab exists
        lab = Lab.query.get(lab_id)
        if not lab:
            return jsonify({'error': 'Lab not found'}), 404
        
        # Get all quiz questions for this lab
        quizzes = Quiz.query.filter_by(lab_id=lab_id).order_by(Quiz.order).all()
        
        return jsonify({
            'success': True,
            'quizzes': [quiz.to_dict(include_answer=False) for quiz in quizzes]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/labs/<int:lab_id>/quiz/submit', methods=['POST'])
@login_required
def api_submit_quiz(lab_id):
    """Submit quiz answers"""
    try:
        user_id = session['user_id']
        data = request.get_json()
        
        if not data or 'answers' not in data:
            return jsonify({'error': 'Answers required'}), 400
        
        answers = data['answers']  # {quiz_id: selected_answer, ...}
        results = []
        correct_count = 0
        
        for quiz_id_str, selected_answer in answers.items():
            quiz_id = int(quiz_id_str)
            quiz = Quiz.query.get(quiz_id)
            
            if not quiz or quiz.lab_id != lab_id:
                continue
            
            is_correct = selected_answer.upper() == quiz.correct_answer.upper()
            
            # Record quiz attempt
            quiz_attempt = QuizAttempt(
                user_id=user_id,
                quiz_id=quiz_id,
                selected_answer=selected_answer.upper(),
                is_correct=is_correct
            )
            db.session.add(quiz_attempt)
            
            results.append({
                'quiz_id': quiz_id,
                'correct': is_correct,
                'correct_answer': quiz.correct_answer,
                'explanation': quiz.explanation,
                'selected_answer': selected_answer.upper()
            })
            
            if is_correct:
                correct_count += 1
        
        db.session.commit()
        
        total_questions = len(answers)
        score_percentage = (correct_count / total_questions * 100) if total_questions > 0 else 0
        
        return jsonify({
            'success': True,
            'results': results,
            'score': {
                'correct': correct_count,
                'total': total_questions,
                'percentage': score_percentage
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ==================== API ENDPOINTS - ADMIN ====================

@app.route('/api/admin/users', methods=['GET'])
@admin_required
def api_admin_get_users():
    """Get all users with detailed stats (admin only)"""
    users = User.query.all()
    users_data = []
    
    for user in users:
        # Calculate user stats
        progress_records = Progress.query.filter_by(user_id=user.id).all()
        completed_labs = sum(1 for p in progress_records if p.completed)
        total_score = sum(p.score for p in progress_records)
        completed_labs_ids = [p.lab_id for p in progress_records if p.completed]
        
        users_data.append({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'is_admin': user.is_admin,
            'created_at': user.created_at.isoformat(),
            'completed_labs': completed_labs,
            'completed_labs_ids': completed_labs_ids,
            'total_score': total_score
        })
    
    return jsonify({
        'success': True,
        'users': users_data
    }), 200


@app.route('/api/admin/users/<int:user_id>', methods=['POST'])
@admin_required
def api_admin_update_user(user_id):
    """Update a user's basic details (admin only).

    Allows changing name, email, and role. Safeguards prevent removing
    the last admin or changing the current admin's own email to a duplicate.
    """
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        data = request.get_json() or {}

        # Update name
        if 'name' in data and isinstance(data['name'], str) and data['name'].strip():
            user.name = data['name'].strip()

        # Update email (must be unique)
        if 'email' in data and isinstance(data['email'], str) and data['email'].strip():
            new_email = data['email'].strip()
            existing_user = User.query.filter_by(email=new_email).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'error': 'Email already in use'}), 400
            user.email = new_email

        # Update role (is_admin) if provided
        if 'is_admin' in data:
            new_is_admin = bool(data['is_admin'])

            if user.is_admin and not new_is_admin:
                # Prevent removing admin role from the last admin
                other_admins = User.query.filter(User.id != user.id, User.is_admin == True).count()
                if other_admins == 0:
                    return jsonify({'error': 'Cannot remove admin role from the last admin user'}), 400

            user.is_admin = new_is_admin

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'User updated successfully',
            'user': user.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin/users/<int:user_id>/delete', methods=['POST'])
@admin_required
def api_admin_delete_user(user_id):
    """Delete a user and all related data (admin only).

    Admin accounts cannot be deleted to avoid locking the platform.
    """
    try:
        user = User.query.get(user_id)

        if not user:
            return jsonify({'error': 'User not found'}), 404

        # Prevent deletion of admin accounts
        if user.is_admin:
            return jsonify({'error': 'Cannot delete admin account'}), 403

        # Delete related data
        Progress.query.filter_by(user_id=user_id).delete()
        Attempt.query.filter_by(user_id=user_id).delete()
        QuizAttempt.query.filter_by(user_id=user_id).delete()
        UserBadge.query.filter_by(user_id=user_id).delete()
        AdminFeedback.query.filter_by(user_id=user_id).delete()

        db.session.delete(user)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'User deleted successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin/attempts', methods=['GET'])
@admin_required
def api_admin_get_attempts():
    """Get all flag attempts with user and lab info (admin only)"""
    attempts = Attempt.query.order_by(Attempt.attempted_at.desc()).limit(100).all()
    attempts_data = []

    for attempt in attempts:
        user = User.query.get(attempt.user_id)
        lab = Lab.query.get(attempt.lab_id)

        attempts_data.append({
            'id': attempt.id,
            'user_id': attempt.user_id,
            'user_name': user.name if user else 'Unknown',
            'lab_id': attempt.lab_id,
            'lab_title': lab.title if lab else 'Unknown',
            'submitted_flag': attempt.submitted_flag,
            'is_correct': attempt.is_correct,
            'timestamp': attempt.attempted_at.isoformat()
        })

    return jsonify({
        'success': True,
        'attempts': attempts_data
    }), 200


@app.route('/api/admin/feedback', methods=['POST'])
@admin_required
def api_admin_create_feedback():
    """Create admin feedback for a user's lab attempt"""
    try:
        admin_id = session['user_id']
        data = request.get_json()

        if not data or not data.get('user_id') or not data.get('lab_id') or not data.get('feedback'):
            return jsonify({'error': 'user_id, lab_id, and feedback are required'}), 400

        # Create feedback
        feedback = AdminFeedback(
            user_id=data['user_id'],
            lab_id=data['lab_id'],
            admin_id=admin_id,
            feedback=data['feedback']
        )
        db.session.add(feedback)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Feedback submitted successfully',
            'feedback': feedback.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/user/feedback', methods=['GET'])
@login_required
def api_get_user_feedback():
    """Get feedback for current user"""
    try:
        user_id = session['user_id']
        feedbacks = AdminFeedback.query.filter_by(user_id=user_id).order_by(AdminFeedback.created_at.desc()).all()

        return jsonify({
            'success': True,
            'feedbacks': [f.to_dict() for f in feedbacks]
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin/feedback/<int:user_id>/<int:lab_id>', methods=['GET'])
@admin_required
def api_admin_get_feedback(user_id, lab_id):
    """Get feedback for specific user and lab"""
    try:
        feedbacks = AdminFeedback.query.filter_by(user_id=user_id, lab_id=lab_id).order_by(AdminFeedback.created_at.desc()).all()

        return jsonify({
            'success': True,
            'feedbacks': [f.to_dict() for f in feedbacks]
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== API ENDPOINTS - LEADERBOARD ====================

@app.route('/api/leaderboard', methods=['GET'])
def api_get_leaderboard():
    """Get leaderboard of top users"""
    try:
        # Get all users with their progress
        users = User.query.all()
        leaderboard = []

        for user in users:
            if user.is_admin:
                continue  # Skip admin users from leaderboard

            # Calculate user stats
            progress_records = Progress.query.filter_by(user_id=user.id).all()
            completed_labs = sum(1 for p in progress_records if p.completed)
            total_score = sum(p.score for p in progress_records)

            # Calculate quiz score
            quiz_attempts = QuizAttempt.query.filter_by(user_id=user.id).all()
            correct_quizzes = sum(1 for qa in quiz_attempts if qa.is_correct)

            # Get badges count
            user_badges = UserBadge.query.filter_by(user_id=user.id).count()

            leaderboard.append({
                'id': user.id,
                'name': user.name,
                'completed_labs': completed_labs,
                'total_score': total_score,
                'correct_quizzes': correct_quizzes,
                'badges': user_badges,
                'created_at': user.created_at.isoformat()
            })

        # Sort by total score (descending), then by completed labs
        leaderboard.sort(key=lambda x: (x['total_score'], x['completed_labs']), reverse=True)

        # Add rank
        for i, entry in enumerate(leaderboard):
            entry['rank'] = i + 1

        return jsonify({
            'success': True,
            'leaderboard': leaderboard
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== API ENDPOINTS - BADGES ====================

@app.route('/api/badges', methods=['GET'])
def api_get_badges():
    """Get all available badges"""
    try:
        badges = Badge.query.all()
        return jsonify({
            'success': True,
            'badges': [badge.to_dict() for badge in badges]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/user/badges', methods=['GET'])
@login_required
def api_get_user_badges():
    """Get badges earned by current user"""
    try:
        user_id = session['user_id']
        user_badges = UserBadge.query.filter_by(user_id=user_id).all()

        # Get all badges with earned status
        all_badges = Badge.query.all()
        earned_badge_ids = [ub.badge_id for ub in user_badges]

        badges_data = []
        for badge in all_badges:
            badge_dict = badge.to_dict()
            badge_dict['earned'] = badge.id in earned_badge_ids
            badge_dict['earned_at'] = next(
                (ub.earned_at.isoformat() for ub in user_badges if ub.badge_id == badge.id),
                None
            )
            badges_data.append(badge_dict)

        return jsonify({
            'success': True,
            'badges': badges_data,
            'total_earned': len(earned_badge_ids),
            'total_available': len(all_badges)
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


def check_and_award_badges(user_id):
    """Check if user qualifies for any new badges and award them"""
    try:
        newly_earned = []

        # Get user progress
        progress_records = Progress.query.filter_by(user_id=user_id).all()
        completed_labs = sum(1 for p in progress_records if p.completed)
        total_score = sum(p.score for p in progress_records)

        # Get quiz attempts
        quiz_attempts = QuizAttempt.query.filter_by(user_id=user_id).all()
        correct_quizzes = sum(1 for qa in quiz_attempts if qa.is_correct)

        # Get already earned badges
        earned_badges = UserBadge.query.filter_by(user_id=user_id).all()
        earned_badge_ids = [ub.badge_id for ub in earned_badges]

        # Check all badges
        all_badges = Badge.query.all()

        for badge in all_badges:
            # Skip if already earned
            if badge.id in earned_badge_ids:
                continue

            # Check requirements
            should_award = False

            if badge.requirement == 'complete_1_lab' and completed_labs >= 1:
                should_award = True
            elif badge.requirement == 'complete_5_labs' and completed_labs >= 5:
                should_award = True
            elif badge.requirement == 'complete_all_labs' and completed_labs >= 10:
                should_award = True
            elif badge.requirement == 'score_500' and total_score >= 500:
                should_award = True
            elif badge.requirement == 'score_1000' and total_score >= 1000:
                should_award = True
            elif badge.requirement == 'score_2000' and total_score >= 2000:
                should_award = True
            elif badge.requirement == 'perfect_quiz' and correct_quizzes >= 3:
                should_award = True
            elif badge.requirement == 'quiz_master' and correct_quizzes >= 30:
                should_award = True
            elif badge.requirement.startswith('complete_lab_'):
                lab_num = int(badge.requirement.split('_')[-1])
                specific_lab = next((p for p in progress_records if p.lab_id == lab_num and p.completed), None)
                if specific_lab:
                    should_award = True

            # Award badge if qualified
            if should_award:
                user_badge = UserBadge(user_id=user_id, badge_id=badge.id)
                db.session.add(user_badge)
                newly_earned.append(badge.to_dict())

        db.session.commit()
        return newly_earned

    except Exception as e:
        db.session.rollback()
        return []


# ==================== DATABASE INITIALIZATION ====================

def init_database():
    """Initialize database with sample data.

    This is now a thin wrapper that delegates the heavy seeding work
    to db_seed.seed_database so app.py stays small.
    """
    from db_seed import seed_database

    with app.app_context():
        db.create_all()

        # Avoid reseeding if labs already exist
        if Lab.query.count() > 0:
            print("Database already initialized")
            return

        seed_database(db, Lab, Quiz, User, Badge)
        print("Database initialized successfully!")


# ==================== API ENDPOINTS - VULNERABLE APPS (EDUCATIONAL) ====================

@app.route('/api/labs/<int:lab_id>/vulnerable-app', methods=['POST'])
@login_required
def api_vulnerable_app(lab_id):
    """Simulate vulnerable applications for each lab (INTENTIONALLY VULNERABLE FOR EDUCATION)"""
    try:
        data = request.get_json()
        
        # Lab 6: Second-Order SQLi (uses vulnerable-app for session storage)
        if lab_id == 6:
            action = data.get('action', 'view')

            if action == 'register':
                username = data.get('username', '')
                # Store potentially malicious username
                session[f'lab6_stored_username'] = username

                return jsonify({
                    'success': True,
                    'message': 'Registration successful. Now try viewing your profile.',
                    'hint': 'The payload is stored. It will be executed when retrieved later.'
                }), 200

            elif action == 'view_profile':
                stored_username = session.get(f'lab6_stored_username', 'user')
                query = f"SELECT * FROM user_profiles WHERE username = '{stored_username}'"

                # Check if stored username contains SQLi
                if "'" in stored_username and ("UNION" in stored_username.upper() or "OR" in stored_username.upper()):
                    return jsonify({
                        'success': True,
                        'vulnerable': True,
                        'message': '🎉 Second-order injection successful!',
                        'query': query,
                        'flag': 'FLAG{L2_ENUM_DB}',
                        'explanation': 'Your malicious payload was stored safely, then executed when retrieved in a different context.'
                    }), 200

                return jsonify({
                    'success': False,
                    'message': 'Profile loaded',
                    'query': query,
                    'hint': 'Register with a malicious username, then view the profile.'
                }), 200

        # Other labs should use Docker endpoints instead
        elif lab_id >= 1 and lab_id <= 10:
            return jsonify({
                'success': False,
                'vulnerable': False,
                'message': 'This lab uses Docker mode',
                'hint': 'This lab runs on real MySQL. Use the lab interface to execute queries.',
                'docker_required': True
            }), 400

        # Lab 7: Advanced UNION Attacks
        elif lab_id == 7:
            payload = data.get('payload', '')
            query = f"SELECT product_name, price FROM products WHERE category = '{payload}'"

            # Check for information_schema usage
            if 'INFORMATION_SCHEMA' in payload.upper() or 'TABLE_NAME' in payload.upper() or 'COLUMN_NAME' in payload.upper():
                return jsonify({
                    'success': True,
                    'vulnerable': True,
                    'message': '🎉 Advanced UNION attack successful!',
                    'query': query,
                    'result': {
                        'products': [
                            {'product_name': 'Laptop', 'price': '999'},
                        ],
                        'extracted_tables': ['users', 'admin_keys', 'sensitive_data', 'passwords'],
                        'extracted_columns': ['username', 'password', 'email', 'secret_key', 'api_token']
                    },
                    'flag': 'FLAG{ADV4NC3D_UN10N_PWND}',
                    'explanation': 'You successfully used information_schema to map the entire database structure and extract sensitive metadata.'
                }), 200
            elif 'UNION' in payload.upper() and 'SELECT' in payload.upper():
                return jsonify({
                    'success': True,
                    'vulnerable': True,
                    'message': 'Good! But try using information_schema for deeper enumeration.',
                    'query': query,
                    'hint': 'Use information_schema.tables and information_schema.columns to map the database.'
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'vulnerable': False,
                    'message': 'Product search results',
                    'query': query,
                    'result': [{'product_name': 'Laptop', 'price': '999'}],
                    'hint': 'Try UNION with information_schema to enumerate database structure.'
                }), 200

        # Lab 8: Out-of-Band SQLi
        elif lab_id == 8:
            payload = data.get('payload', '')
            query = f"SELECT * FROM logs WHERE log_id = '{payload}'"

            # Check for OOB techniques
            if any(keyword in payload.upper() for keyword in ['LOAD_FILE', 'XP_DIRTREE', 'UTL_HTTP', 'UTL_INADDR']):
                return jsonify({
                    'success': True,
                    'vulnerable': True,
                    'message': '🎉 Out-of-band exfiltration successful!',
                    'query': query,
                    'dns_request': 'Detected DNS query to: admin-password-hash123.attacker.com',
                    'http_request': 'HTTP GET to attacker.com/?data=sensitive_information',
                    'flag': 'FLAG{0UT_0F_B4ND_D4T4}',
                    'explanation': 'You successfully used out-of-band techniques to exfiltrate data through DNS/HTTP channels.'
                }), 200
            elif 'UNION' in payload.upper() or 'SELECT' in payload.upper():
                return jsonify({
                    'success': False,
                    'vulnerable': True,
                    'message': 'Normal SQLi detected, but no output available. Try out-of-band methods.',
                    'query': query,
                    'hint': 'Use LOAD_FILE or DNS exfiltration functions to send data externally.'
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'vulnerable': False,
                    'message': 'No output displayed',
                    'query': query,
                    'hint': 'This application shows no output. Try out-of-band data exfiltration techniques.'
                }), 200

        # Lab 9: WAF Bypass Techniques
        elif lab_id == 9:
            payload = data.get('payload', '')

            # Simulate WAF detection
            blocked_keywords = ['UNION', 'SELECT', 'OR', 'AND', '--', '#', '/*']
            is_blocked = any(keyword in payload.upper() for keyword in blocked_keywords)

            # Check for bypass techniques
            has_case_variation = any(c.isupper() and c.islower() for word in payload.split() for c in word)
            has_comments = '/**/' in payload
            has_encoding = '%' in payload

            if (has_case_variation or has_comments or has_encoding) and 'UNION' in payload.upper():
                return jsonify({
                    'success': True,
                    'vulnerable': True,
                    'message': '🎉 WAF bypassed successfully!',
                    'waf_status': 'BYPASSED',
                    'bypass_technique': 'Case variation/Comment injection/Encoding detected',
                    'query': f"SELECT * FROM products WHERE name = '{payload}'",
                    'result': {'admin': 'secretpass', 'flag_location': 'hidden_table'},
                    'flag': 'FLAG{W4F_BYP4SS_M4ST3R}',
                    'explanation': 'You successfully evaded WAF detection using obfuscation techniques.'
                }), 200
            elif is_blocked:
                return jsonify({
                    'success': False,
                    'vulnerable': False,
                    'message': '🛡️ WAF BLOCKED: Malicious pattern detected',
                    'waf_status': 'BLOCKED',
                    'detected_pattern': 'SQL Injection keywords detected',
                    'hint': 'Try case variation (UnIoN), comments (UN/**/ION), or encoding (%55NION).'
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'vulnerable': False,
                    'message': 'Search results',
                    'query': f"SELECT * FROM products WHERE name = '{payload}'",
                    'hint': 'Try SQL injection, but note that a WAF is protecting this application.'
                }), 200

        # Lab 10: Final Challenge
        elif lab_id == 10:
            payload = data.get('payload', '')
            challenge_step = data.get('step', 1)

            # Multi-stage challenge
            if challenge_step == 1:
                # Step 1: Authentication bypass
                if "'" in payload and ('OR' in payload.upper() or '1=1' in payload):
                    return jsonify({
                        'success': True,
                        'vulnerable': True,
                        'message': '✅ Step 1/3 Complete: Authentication bypassed',
                        'next_step': 2,
                        'hint': 'Now enumerate the database structure using UNION and information_schema.'
                    }), 200

            elif challenge_step == 2:
                # Step 2: Database enumeration
                if 'INFORMATION_SCHEMA' in payload.upper() or 'TABLE_NAME' in payload.upper():
                    return jsonify({
                        'success': True,
                        'vulnerable': True,
                        'message': '✅ Step 2/3 Complete: Database structure mapped',
                        'tables_found': ['users', 'secret_flags', 'admin_panel'],
                        'next_step': 3,
                        'hint': 'Extract the flag from the secret_flags table, but watch out for WAF protection.'
                    }), 200

            elif challenge_step == 3:
                # Step 3: Final extraction with WAF bypass
                has_bypass = '/**/' in payload or any(c.isupper() for c in payload if c.isalpha())
                has_extraction = 'UNION' in payload.upper() and 'SECRET' in payload.upper()

                if has_bypass and has_extraction:
                    return jsonify({
                        'success': True,
                        'vulnerable': True,
                        'message': '🎉🎉🎉 FINAL CHALLENGE COMPLETE! Congratulations!',
                        'flag': 'FLAG{F1N4L_CH4LL3NG3_C0MPL3T3}',
                        'completion_message': 'You have mastered SQL Injection! You successfully:\n- Bypassed authentication\n- Enumerated database structure\n- Evaded WAF protection\n- Extracted sensitive data',
                        'explanation': 'You demonstrated comprehensive SQL injection skills by combining multiple advanced techniques.'
                    }), 200
                else:
                    return jsonify({
                        'success': False,
                        'message': 'WAF blocked your attempt. Try combining bypass techniques with data extraction.',
                        'hint': 'Use comment injection or case variation to bypass WAF while extracting from secret_flags table.'
                    }), 200

            return jsonify({
                'success': False,
                'message': 'Final Challenge - Multi-stage attack required',
                'current_step': challenge_step,
                'hint': 'Start with authentication bypass (step 1).'
            }), 200

        return jsonify({'error': 'Lab not found'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== API ENDPOINTS - REAL SQL EXECUTION (DOCKER) ====================

@app.route('/api/labs/<int:lab_id>/execute-sql', methods=['POST'])
@login_required
def api_execute_sql(lab_id):
    """Thin wrapper that delegates to the lab handler module.

    All per-lab SQL logic lives in lab_handlers.handle_execute_sql so this
    route stays small and easier to maintain.
    """
    from lab_handlers import handle_execute_sql

    try:
        data = request.get_json() or {}
        return handle_execute_sql(lab_id, data, execute_sql_on_docker, is_docker_available)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== API ENDPOINTS - TUTORIALS ====================

@app.route('/api/labs/<int:lab_id>/tutorial', methods=['GET'])
@login_required
def api_get_tutorial(lab_id):
    """Get interactive tutorial content for each lab.

    Heavy content lives in tutorial_content.get_tutorial to keep app.py small.
    """
    from tutorial_content import get_tutorial

    tutorial = get_tutorial(lab_id)

    return jsonify({
        'success': True,
        'tutorial': tutorial
    }), 200


# ==================== API ENDPOINTS - HINTS ====================

@app.route('/api/labs/<int:lab_id>/hints', methods=['GET'])
@login_required
def api_get_hints(lab_id):
    """Get progressive hints for each lab.

    Heavy content lives in hint_content.get_hints to keep app.py small.
    """
    from hint_content import get_hints

    lab_hints = get_hints(lab_id)

    return jsonify({
        'success': True,
        'hints': lab_hints
    }), 200


def _get_lab_solution(lab_id: int):
    """Return a high-level solution explanation for a lab.

    This mirrors the simple guidance from howtoanswer.md and is kept
    here so it always works inside the container (no extra imports).
    """

    lab_id = int(lab_id)

    solutions = {
        1: {
            "title": "Lab 1 Solution Idea",
            "summary": (
                "Log in without knowing the real password by injecting into "
                "the username field. Close the string, add OR 1=1 to make the "
                "WHERE clause always true, and comment out the rest so the "
                "password check is skipped. For example, use this as the "
                "username: ' OR 1=1 -- and any password."
            ),
        },
        2: {
            "title": "Lab 2 Solution Idea",
            "summary": (
                "Use the product search box to inject a payload that breaks out "
                "of the LIKE pattern and uses UNION SELECT to pull data from "
                "the lab_flags table for lab 2. For example, search for: "
                "' UNION SELECT 1, flag_value, 'x' FROM lab_flags WHERE lab=2-- "
                "so one of the results shows the flag value."
            ),
        },
        3: {
            "title": "Lab 3 Solution Idea",
            "summary": (
                "Inject into the numeric product ID so the query calls an error-"
                "based function (like UPDATEXML/EXTRACTVALUE) with a subquery "
                "that selects the flag from error_secrets. For example, use a "
                "product ID like: 1 AND EXTRACTVALUE(1, CONCAT(0x3a, (SELECT "
                "secret_value FROM error_secrets WHERE secret_key='flag' LIMIT 1))) "
                "so the database error message includes the flag."
            ),
        },
        4: {
            "title": "Lab 4 Solution Idea",
            "summary": (
                "Test each input field with a simple payload (like a single quote "
                "or OR 1=1) to find which field is actually used in the SQL "
                "query. The vulnerable one is the email field, so you can use a "
                "value like: test@example.com' OR 1=1 # to always match (the # "
                "comments out the rest of the line, including the final quote) "
                "and then use the returned account to get the flag."
            ),
        },
        5: {
            "title": "Lab 5 Solution Idea",
            "summary": (
                "Figure out how many columns the original SELECT returns (3), then "
                "build a UNION SELECT with 3 columns that reads from secrets/flags. "
                "For example, search for: ' UNION SELECT 1, 'FLAG{L2_UNION_SQLI}', 0-- "
                "or a UNION that selects the real flag from the secrets table into "
                "the name column."
            ),
        },
        6: {
            "title": "Lab 6 Solution Idea",
            "summary": (
                "Abuse a stored/second-order value (like a username) that later "
                "gets used in a SQL query. First, register with a malicious username "
                "that closes the quote and adds SQL, for example: test' UNION SELECT 1, "
                "flag_value, 'x' FROM lab_flags WHERE lab=6-- then click 'View Profile' "
                "so the stored payload is used in a SELECT and reveals the flag."
            ),
        },
        7: {
            "title": "Lab 7 Solution Idea",
            "summary": (
                "Treat the application like a yes/no oracle. In the condition field, "
                "send boolean expressions such as: LENGTH(secret)>10 or "
                "ASCII(SUBSTRING(secret,1,1))>70. The response tells you TRUE/FALSE, "
                "so by adjusting the guesses you can recover FLAG{L2_BOOLEAN_BLIND} "
                "one character at a time."
            ),
        },
        8: {
            "title": "Lab 8 Solution Idea",
            "summary": (
                "Use time-based conditions to turn the database into a timing "
                "oracle. Put payloads like: IF(SUBSTRING(secret,1,1)='F', SLEEP(3), 0) "
                "into the condition field. If the response is slow, your guess is "
                "TRUE; if fast, it's FALSE. Repeat for each character of FLAG{L2_TIME_BLIND}."
            ),
        },
        9: {
            "title": "Lab 9 Solution Idea",
            "summary": (
                "Target the business logic that decides whether an order is approved. "
                "Manipulate the user/amount fields so that your query matches an "
                "already-approved admin order. For this lab, set user to 'admin' and "
                "amount to 9999.99 so the query matches the pre-approved admin order "
                "and the app treats your request as approved and returns the flag."
            ),
        },
        10: {
            "title": "Lab 10 Solution Idea",
            "summary": (
                "Confirm that your earlier SQL injection tricks no longer work "
                "because the application now uses parameterized queries, input "
                "validation, and least-privilege access. In the login form, try a "
                "username like: ' OR 1=1 -- with any password. The app detects the "
                "dangerous characters, blocks the injection, and still returns the "
                "prevention flag FLAG{L3_PREVENTION} to show that proper defenses "
                "are in place."
            ),
        },
    }

    default_solution = {
        "title": "Solution Idea",
        "summary": (
            "Use the hints and tutorial to identify where user input reaches "
            "the SQL query, then apply the appropriate SQL injection technique "
            "(tautology, UNION, error-based, or blind) to extract the hidden "
            "flag from the database."
        ),
    }

    return solutions.get(lab_id, default_solution)


# ==================== API ENDPOINTS - SOLUTION EXPLANATIONS ====================

@app.route('/api/labs/<int:lab_id>/solution', methods=['GET'])
@login_required
def api_get_solution(lab_id):
    """Get a high-level solution explanation for the lab.

    This describes *how* to solve the lab (technique and reasoning)
    without returning the actual flag value.
    """
    try:
        solution = _get_lab_solution(lab_id)

        return jsonify({
            'success': True,
            'solution': solution
        }), 200
    except Exception as e:
        # Return a JSON error so the frontend never receives HTML for this API
        # endpoint (avoids JSON parse errors in the browser).
        return jsonify({
            'success': False,
            'error': str(e) or 'Failed to load solution explanation'
        }), 500


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Endpoint not found'}), 404
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Internal server error'}), 500
    return render_template('500.html'), 500


# ==================== CACHE CONTROL ====================

@app.after_request
def add_header(response):
    """Add cache-control headers to prevent browser caching issues"""
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response


# ==================== MAIN ====================

if __name__ == '__main__':
    # Initialize database
    init_database()

    # Run app
    print("Starting SQLiLearn Platform...")
    print("Access at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
