const SqliteRepository = require('./sqlite');
const { hashPassword } = require('../models/password');

class LmsRepository extends SqliteRepository {
    async initialize() {
        const statements = [
            'CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pass TEXT)',
            'CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)',
            'CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)',
            'CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)',
            'CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)'
        ];
        for (const statement of statements) await this.run(statement);
        const existing = await this.get('SELECT id FROM courses LIMIT 1');
        if (!existing) {
            await this.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', ['Leonan', 'leonan@fullcycle.com.br', hashPassword('123')]);
            await this.run('INSERT INTO courses (title, price, active) VALUES (?, ?, ?), (?, ?, ?)', ['Clean Architecture', 997, 1, 'Docker', 497, 1]);
            await this.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [1, 1]);
            await this.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [1, 997, 'PAID']);
        }
    }

    findActiveCourse(id) { return this.get('SELECT * FROM courses WHERE id = ? AND active = 1', [id]); }
    findUserByEmail(email) { return this.get('SELECT id FROM users WHERE email = ?', [email]); }
    createUser(name, email, passwordHash) { return this.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]); }
    createEnrollment(userId, courseId) { return this.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]); }
    createPayment(enrollmentId, amount, status) { return this.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollmentId, amount, status]); }
    createAudit(action) { return this.run("INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [action]); }

    financialReport() {
        return this.all(`SELECT c.title AS course, COALESCE(SUM(CASE WHEN p.status = 'PAID' THEN p.amount ELSE 0 END), 0) AS revenue,
            u.name AS student, p.amount AS paid
            FROM courses c LEFT JOIN enrollments e ON e.course_id = c.id
            LEFT JOIN users u ON u.id = e.user_id LEFT JOIN payments p ON p.enrollment_id = e.id
            GROUP BY c.id, e.id ORDER BY c.id, e.id`);
    }

    async deleteUser(id) {
        return this.transaction(async () => {
            await this.run('DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)', [id]);
            await this.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
            return this.run('DELETE FROM users WHERE id = ?', [id]);
        });
    }
}

module.exports = LmsRepository;
