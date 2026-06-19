from flask import (
    Flask, render_template, redirect, url_for,
    request, flash, jsonify, session
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from functools import wraps
from models import db, User, Course, Enrollment, Grade

# ──────────────────────────────────────────────
# App Configuration
# ──────────────────────────────────────────────
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'obs-secret-key-2024-kurumsal'

# Supabase / PostgreSQL Database Configuration
# You can set this in your environment variables or a .env file.
# Example: postgresql://postgres:[PASSWORD]@[HOST]:5432/postgres
SUPABASE_DB_URI = os.environ.get(
    'SUPABASE_DB_URI', 
    'postgresql://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres' # Please change this
)

# SQLAlchemy needs postgresql:// instead of postgres://
if SUPABASE_DB_URI and SUPABASE_DB_URI.startswith("postgres://"):
    SUPABASE_DB_URI = SUPABASE_DB_URI.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = SUPABASE_DB_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Bu sayfaya erişmek için giriş yapmalısınız.'
login_manager.login_message_category = 'warning'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ──────────────────────────────────────────────
# Role Decorators
# ──────────────────────────────────────────────
def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role not in roles:
                flash('Bu sayfaya erişim yetkiniz bulunmamaktadır.', 'danger')
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator


# ──────────────────────────────────────────────
# Auth Routes
# ──────────────────────────────────────────────
@app.route('/', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for(f'{current_user.role}_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for(f'{user.role}_dashboard'))
        flash('Kullanıcı adı veya şifre hatalı.', 'danger')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Başarıyla çıkış yapıldı.', 'success')
    return redirect(url_for('login'))


# ──────────────────────────────────────────────
# Student Routes
# ──────────────────────────────────────────────
@app.route('/student/dashboard')
@login_required
@role_required('student')
def student_dashboard():
    enrollments = (
        Enrollment.query
        .filter_by(student_id=current_user.id)
        .join(Course)
        .all()
    )
    gno = _calculate_gno(enrollments)
    return render_template('student/dashboard.html',
                           enrollments=enrollments, gno=gno)


@app.route('/student/course/<int:course_id>')
@login_required
@role_required('student')
def student_course_detail(course_id):
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id, course_id=course_id
    ).first_or_404()
    return render_template('student/course_detail.html', enrollment=enrollment)


# ──────────────────────────────────────────────
# Academic Routes
# ──────────────────────────────────────────────
@app.route('/academic/dashboard')
@login_required
@role_required('academic')
def academic_dashboard():
    courses = Course.query.filter_by(academic_id=current_user.id).all()
    return render_template('academic/dashboard.html', courses=courses)


@app.route('/academic/course/<int:course_id>/students')
@login_required
@role_required('academic')
def academic_course_students(course_id):
    course = Course.query.get_or_404(course_id)
    if course.academic_id != current_user.id:
        flash('Bu derse erişim yetkiniz yok.', 'danger')
        return redirect(url_for('academic_dashboard'))
    enrollments = (
        Enrollment.query
        .filter_by(course_id=course_id)
        .join(User, Enrollment.student_id == User.id)
        .all()
    )
    return render_template('academic/course_students.html',
                           course=course, enrollments=enrollments)


@app.route('/academic/course/<int:course_id>/student/<int:student_id>/grades',
           methods=['GET', 'POST'])
@login_required
@role_required('academic')
def academic_grade_entry(course_id, student_id):
    course = Course.query.get_or_404(course_id)
    if course.academic_id != current_user.id:
        flash('Bu derse erişim yetkiniz yok.', 'danger')
        return redirect(url_for('academic_dashboard'))

    enrollment = Enrollment.query.filter_by(
        student_id=student_id, course_id=course_id
    ).first_or_404()

    if enrollment.grade is None:
        grade = Grade(enrollment_id=enrollment.id)
        db.session.add(grade)
        db.session.commit()
# ── Not Girişi ────────────────────────────────────
    if request.method == 'POST':
        grade = enrollment.grade
        grade.midterm = _safe_float(request.form.get('midterm'))
        grade.final = _safe_float(request.form.get('final'))
        grade.project = _safe_float(request.form.get('project'))
        grade.presentation = _safe_float(request.form.get('presentation'))
        enrollment.absent_count = int(request.form.get('absent_count', 0))
        enrollment.total_weeks = int(request.form.get('total_weeks', 14))
        db.session.commit()
        flash('Notlar başarıyla kaydedildi.', 'success')
        return redirect(url_for('academic_course_students', course_id=course_id))

    return render_template('academic/grade_entry.html',
                           course=course, enrollment=enrollment)


@app.route('/academic/student/<int:student_id>')
@login_required
@role_required('academic')
def academic_student_profile(student_id):
    student = User.query.filter_by(id=student_id, role='student').first_or_404()
    # Only show enrollments for courses taught by this academic
    my_course_ids = [c.id for c in current_user.taught_courses]
    enrollments = Enrollment.query.filter(
        Enrollment.student_id == student_id
    ).all()
    gno = _calculate_gno(enrollments)
    return render_template('academic/student_profile.html',
                           student=student, enrollments=enrollments,
                           gno=gno, my_course_ids=my_course_ids)


# ──────────────────────────────────────────────
# Admin Routes
# ──────────────────────────────────────────────
@app.route('/admin/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    stats = {
        'students': User.query.filter_by(role='student').count(),
        'academics': User.query.filter_by(role='academic').count(),
        'courses': Course.query.count(),
        'enrollments': Enrollment.query.count(),
    }
    return render_template('admin/dashboard.html', stats=stats)


# ── Users ────────────────────────────────────
@app.route('/admin/users')
@login_required
@role_required('admin')
def admin_users():
    role_filter = request.args.get('role', 'all')
    query = User.query.filter(User.role != 'admin')
    if role_filter in ('student', 'academic'):
        query = query.filter_by(role=role_filter)
    users = query.order_by(User.surname).all()
    return render_template('admin/users.html', users=users, role_filter=role_filter)

# ── Kullanıcı Ekleme Kısmı ────────────────────────────────────
@app.route('/admin/users/add', methods=['POST'])
@login_required
@role_required('admin')
def admin_add_user():
    role = request.form.get('role')
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()
    name = request.form.get('name', '').strip()
    surname = request.form.get('surname', '').strip()
    password = request.form.get('password', '')
    student_no = request.form.get('student_no', '').strip() or None
    academic_no = request.form.get('academic_no', '').strip() or None

    if User.query.filter_by(username=username).first():
        flash(f'"{username}" kullanıcı adı zaten alınmış.', 'danger')
        return redirect(url_for('admin_users'))
    if User.query.filter_by(email=email).first():
        flash(f'"{email}" e-posta adresi zaten kayıtlı.', 'danger')
        return redirect(url_for('admin_users'))

    user = User(
        username=username, role=role,
        name=name, surname=surname, email=email,
        student_no=student_no, academic_no=academic_no
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    flash(f'{role.capitalize()} "{name} {surname}" başarıyla eklendi.', 'success')
    return redirect(url_for('admin_users'))


@app.route('/admin/users/<int:user_id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Admin kullanıcılar silinemez.', 'danger')
        return redirect(url_for('admin_users'))

    # Cascade delete enrollments and grades
    for enrollment in user.enrollments:
        if enrollment.grade:
            db.session.delete(enrollment.grade)
        db.session.delete(enrollment)

    db.session.delete(user)
    db.session.commit()
    flash(f'"{user.full_name}" başarıyla silindi.', 'success')
    return redirect(url_for('admin_users'))


# ── Courses ───────────────────────────────────
@app.route('/admin/courses')
@login_required
@role_required('admin')
def admin_courses():
    courses = Course.query.order_by(Course.semester.desc(), Course.code).all()
    academics = User.query.filter_by(role='academic').order_by(User.surname).all()
    return render_template('admin/courses.html', courses=courses, academics=academics)

# ── Ders Ekleme Kısmı ────────────────────────────────────
@app.route('/admin/courses/add', methods=['POST'])
@login_required
@role_required('admin')
def admin_add_course():
    name = request.form.get('name', '').strip()
    code = request.form.get('code', '').strip().upper()
    credit = int(request.form.get('credit', 3))
    semester = request.form.get('semester', '').strip()
    academic_id = request.form.get('academic_id') or None
    if academic_id:
        academic_id = int(academic_id)

    if Course.query.filter_by(code=code).first():
        flash(f'"{code}" ders kodu zaten mevcut.', 'danger')
        return redirect(url_for('admin_courses'))

    course = Course(name=name, code=code, credit=credit,
                    semester=semester, academic_id=academic_id)
    db.session.add(course)
    db.session.commit()
    flash(f'"{code} - {name}" dersi başarıyla oluşturuldu.', 'success')
    return redirect(url_for('admin_courses'))


@app.route('/admin/courses/<int:course_id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def admin_delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    for enrollment in course.enrollments:
        if enrollment.grade:
            db.session.delete(enrollment.grade)
        db.session.delete(enrollment)
    db.session.delete(course)
    db.session.commit()
    flash(f'"{course.code} - {course.name}" dersi silindi.', 'success')
    return redirect(url_for('admin_courses'))


@app.route('/admin/courses/<int:course_id>/assign', methods=['POST'])
@login_required
@role_required('admin')
def admin_assign_academic(course_id):
    course = Course.query.get_or_404(course_id)
    academic_id = request.form.get('academic_id') or None
    course.academic_id = int(academic_id) if academic_id else None
    db.session.commit()
    flash('Ders ataması güncellendi.', 'success')
    return redirect(url_for('admin_courses'))


# ── Enrollments ───────────────────────────────
@app.route('/admin/enrollments')
@login_required
@role_required('admin')
def admin_enrollments():
    courses = Course.query.order_by(Course.semester.desc(), Course.code).all()
    students = User.query.filter_by(role='student').order_by(User.surname).all()
    selected_course_id = request.args.get('course_id', type=int)
    enrollments = []
    selected_course = None
    if selected_course_id:
        selected_course = Course.query.get(selected_course_id)
        enrollments = Enrollment.query.filter_by(course_id=selected_course_id).all()
    return render_template('admin/enrollments.html',
                           courses=courses, students=students,
                           enrollments=enrollments,
                           selected_course=selected_course,
                           selected_course_id=selected_course_id)


@app.route('/admin/enrollments/add', methods=['POST'])
@login_required
@role_required('admin')
def admin_add_enrollment():
    student_id = int(request.form.get('student_id'))
    course_id = int(request.form.get('course_id'))

    existing = Enrollment.query.filter_by(
        student_id=student_id, course_id=course_id
    ).first()
    if existing:
        flash('Öğrenci bu derse zaten kayıtlı.', 'warning')
    else:
        enrollment = Enrollment(student_id=student_id, course_id=course_id)
        db.session.add(enrollment)
        db.session.commit()
        flash('Öğrenci derse başarıyla kaydedildi.', 'success')

    return redirect(url_for('admin_enrollments', course_id=course_id))


@app.route('/admin/enrollments/<int:enrollment_id>/remove', methods=['POST'])
@login_required
@role_required('admin')
def admin_remove_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    course_id = enrollment.course_id
    if enrollment.grade:
        db.session.delete(enrollment.grade)
    db.session.delete(enrollment)
    db.session.commit()
    flash('Öğrencinin ders kaydı silindi.', 'success')
    return redirect(url_for('admin_enrollments', course_id=course_id))


# ──────────────────────────────────────────────
# Helper Functions
# ──────────────────────────────────────────────
def _safe_float(value):
    try:
        v = float(value)
        return max(0.0, min(100.0, v))
    except (TypeError, ValueError):
        return None


def _calculate_gno(enrollments):
    """Weighted GPA calculation across all enrollments."""
    total_credits = 0
    weighted_sum = 0.0
    for e in enrollments:
        if e.grade:
            gpa_point = e.grade.get_gpa_point()
            if gpa_point is not None:
                credit = e.course.credit
                weighted_sum += credit * gpa_point
                total_credits += credit
    if total_credits == 0:
        return None
    return round(weighted_sum / total_credits, 2)


# ──────────────────────────────────────────────
# Database Initialization + Seed Data
# ──────────────────────────────────────────────
def init_db():
    db.create_all()

    # Create default admin if none exists
    if not User.query.filter_by(role='admin').first():
        admin = User(
            username='admin',
            role='admin',
            name='Sistem',
            surname='Yöneticisi',
            email='admin@obs.edu.tr'
        )
        admin.set_password('admin123')
        db.session.add(admin)

        # Seed demo data
        _seed_demo_data()
        db.session.commit()
        print('Varsayılan admin oluşturuldu: admin / admin123')


def _seed_demo_data():
    """Demo öğrenci, akademisyen, ders ve notlar."""
    # Academic
    acad = User(username='prof.yilmaz', role='academic',
                name='Ahmet', surname='Yılmaz', email='a.yilmaz@obs.edu.tr',
                academic_no='AKD-001')
    acad.set_password('acad123')
    db.session.add(acad)
    db.session.flush()

    acad2 = User(username='dr.kaya', role='academic',
                 name='Zeynep', surname='Kaya', email='z.kaya@obs.edu.tr',
                 academic_no='AKD-002')
    acad2.set_password('acad123')
    db.session.add(acad2)
    db.session.flush()

    # Students
    s1 = User(username='ogr.001', role='student',
              name='Mehmet', surname='Çelik', email='m.celik@obs.edu.tr',
              student_no='2024001')
    s1.set_password('ogr123')
    db.session.add(s1)

    s2 = User(username='ogr.002', role='student',
              name='Ayşe', surname='Demir', email='a.demir@obs.edu.tr',
              student_no='2024002')
    s2.set_password('ogr123')
    db.session.add(s2)

    s3 = User(username='ogr.003', role='student',
              name='Fatih', surname='Arslan', email='f.arslan@obs.edu.tr',
              student_no='2024003')
    s3.set_password('ogr123')
    db.session.add(s3)

    db.session.flush()

    # Courses
    c1 = Course(name='Veri Yapıları ve Algoritmalar', code='CSE201',
                credit=4, semester='2024-2025 Güz', academic_id=acad.id)
    c2 = Course(name='Nesneye Yönelik Programlama', code='CSE202',
                credit=3, semester='2024-2025 Güz', academic_id=acad.id)
    c3 = Course(name='Veritabanı Yönetim Sistemleri', code='CSE301',
                credit=3, semester='2024-2025 Güz', academic_id=acad2.id)
    c4 = Course(name='Matematik I', code='MAT101',
                credit=4, semester='2024-2025 Güz', academic_id=acad2.id)
    db.session.add_all([c1, c2, c3, c4])
    db.session.flush()

    # Enrollments
    enrolls = [
        Enrollment(student_id=s1.id, course_id=c1.id, absent_count=2),
        Enrollment(student_id=s1.id, course_id=c2.id, absent_count=0),
        Enrollment(student_id=s1.id, course_id=c3.id, absent_count=1),
        Enrollment(student_id=s2.id, course_id=c1.id, absent_count=3),
        Enrollment(student_id=s2.id, course_id=c3.id, absent_count=0),
        Enrollment(student_id=s2.id, course_id=c4.id, absent_count=1),
        Enrollment(student_id=s3.id, course_id=c2.id, absent_count=4),
        Enrollment(student_id=s3.id, course_id=c4.id, absent_count=0),
    ]
    db.session.add_all(enrolls)
    db.session.flush()

    # Grades
    grades = [
        Grade(enrollment_id=enrolls[0].id, midterm=72, final=80, project=85, presentation=90),
        Grade(enrollment_id=enrolls[1].id, midterm=88, final=92, project=95, presentation=88),
        Grade(enrollment_id=enrolls[2].id, midterm=65, final=70, project=75, presentation=80),
        Grade(enrollment_id=enrolls[3].id, midterm=55, final=60, project=70, presentation=65),
        Grade(enrollment_id=enrolls[4].id, midterm=90, final=95, project=92, presentation=88),
        Grade(enrollment_id=enrolls[5].id, midterm=78, final=82, project=80, presentation=85),
        Grade(enrollment_id=enrolls[6].id, midterm=48, final=52, project=60, presentation=55),
        Grade(enrollment_id=enrolls[7].id, midterm=95, final=98, project=96, presentation=94),
    ]
    db.session.add_all(grades)


# ──────────────────────────────────────────────
# Run
# ──────────────────────────────────────────────
if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True, port=5000)
