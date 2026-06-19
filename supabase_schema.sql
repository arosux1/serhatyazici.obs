-- Supabase (PostgreSQL) Database Schema
-- You can run this directly in the Supabase SQL Editor

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL, -- 'student' | 'academic' | 'admin'
    name VARCHAR(100) NOT NULL,
    surname VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    student_no VARCHAR(20),
    academic_no VARCHAR(20),
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (now() AT TIME ZONE 'utc')
);

CREATE TABLE courses (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    code VARCHAR(20) UNIQUE NOT NULL,
    credit INTEGER NOT NULL DEFAULT 3,
    semester VARCHAR(30) NOT NULL,
    academic_id INTEGER REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE enrollments (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    absent_count INTEGER DEFAULT 0,
    total_weeks INTEGER DEFAULT 14,
    enrolled_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (now() AT TIME ZONE 'utc')
);

CREATE TABLE grades (
    id SERIAL PRIMARY KEY,
    enrollment_id INTEGER NOT NULL REFERENCES enrollments(id) ON DELETE CASCADE,
    midterm DOUBLE PRECISION,
    final DOUBLE PRECISION,
    project DOUBLE PRECISION,
    presentation DOUBLE PRECISION,
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (now() AT TIME ZONE 'utc')
);

-- Note: SQLAlchemy's db.create_all() method in app.py will automatically create these tables
-- if they don't exist, but you can run this script if you prefer to set up your tables 
-- manually in the Supabase SQL Editor.
