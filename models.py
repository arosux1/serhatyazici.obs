from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # student | academic | admin
    name = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    student_no = db.Column(db.String(20), nullable=True)
    academic_no = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    taught_courses = db.relationship(
        'Course', backref='academic', lazy=True,
        foreign_keys='Course.academic_id'
    )
    enrollments = db.relationship(
        'Enrollment', backref='student', lazy=True,
        foreign_keys='Enrollment.student_id'
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def full_name(self):
        return f"{self.name} {self.surname}"

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class Course(db.Model):
    __tablename__ = 'courses'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    code = db.Column(db.String(20), nullable=False, unique=True)
    credit = db.Column(db.Integer, nullable=False, default=3)
    semester = db.Column(db.String(30), nullable=False)
    academic_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    enrollments = db.relationship('Enrollment', backref='course', lazy=True)

    @property
    def student_count(self):
        return len(self.enrollments)

    def __repr__(self):
        return f'<Course {self.code}: {self.name}>'


class Enrollment(db.Model):
    __tablename__ = 'enrollments'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    absent_count = db.Column(db.Integer, default=0)
    total_weeks = db.Column(db.Integer, default=14)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)

    grade = db.relationship('Grade', backref='enrollment', uselist=False, lazy=True)

    def attendance_percentage(self):
        if self.total_weeks == 0:
            return 100.0
        present = self.total_weeks - self.absent_count
        return round((present / self.total_weeks) * 100, 1)

    def __repr__(self):
        return f'<Enrollment student={self.student_id} course={self.course_id}>'


class Grade(db.Model):
    __tablename__ = 'grades'

    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey('enrollments.id'), nullable=False)
    midterm = db.Column(db.Float, nullable=True)
    final = db.Column(db.Float, nullable=True)
    project = db.Column(db.Float, nullable=True)
    presentation = db.Column(db.Float, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def calculate_average(self):
        """
        Ortalama = Vize*0.30 + Final*0.40 + Proje*0.20 + Sunum*0.10
        Eksik notlar için ağırlık dağılımı yeniden hesaplanır.
        """
        components = []
        if self.midterm is not None:
            components.append((self.midterm, 0.30))
        if self.final is not None:
            components.append((self.final, 0.40))
        if self.project is not None:
            components.append((self.project, 0.20))
        if self.presentation is not None:
            components.append((self.presentation, 0.10))

        if not components:
            return None

        total_weight = sum(w for _, w in components)
        if total_weight == 0:
            return None

        weighted_sum = sum(score * weight for score, weight in components)
        return round(weighted_sum / total_weight, 2)

    def get_letter_grade(self):
        avg = self.calculate_average()
        if avg is None:
            return '-'
        if avg >= 90:   return 'AA'
        elif avg >= 85: return 'BA'
        elif avg >= 80: return 'BB'
        elif avg >= 75: return 'CB'
        elif avg >= 70: return 'CC'
        elif avg >= 65: return 'DC'
        elif avg >= 60: return 'DD'
        elif avg >= 50: return 'FD'
        else:           return 'FF'

    def get_gpa_point(self):
        gpa_map = {
            'AA': 4.0, 'BA': 3.5, 'BB': 3.0, 'CB': 2.5,
            'CC': 2.0, 'DC': 1.5, 'DD': 1.0, 'FD': 0.5,
            'FF': 0.0, '-': None
        }
        return gpa_map.get(self.get_letter_grade())

    def get_letter_color_class(self):
        letter = self.get_letter_grade()
        if letter in ('AA', 'BA', 'BB'):
            return 'grade-success'
        elif letter in ('CB', 'CC', 'DC', 'DD'):
            return 'grade-warning'
        elif letter in ('FD', 'FF'):
            return 'grade-danger'
        return 'grade-neutral'

    def __repr__(self):
        return f'<Grade enrollment={self.enrollment_id} avg={self.calculate_average()}>'
