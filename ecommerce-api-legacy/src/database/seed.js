const { randomBytes } = require('node:crypto');
const { hashPassword } = require('../security/password');
const { PAYMENT_STATUS } = require('../models/paymentStatus');
const logger = require('../logger');

const SEED_USER = { name: 'Leonan', email: 'leonan@fullcycle.com.br' };
const SEED_COURSES = [
    { title: 'Clean Architecture', price: 997.0 },
    { title: 'Docker', price: 497.0 },
];
const RANDOM_PASSWORD_BYTES = 24;

// Popula somente um banco vazio, para que um DB_PATH persistente não duplique os dados.
async function seedDatabase(db, { seedUserPassword }) {
    const existing = await db.get('SELECT COUNT(*) AS total FROM courses');
    if (existing.total > 0) return;

    if (!seedUserPassword) {
        logger.warn('SEED_USER_PASSWORD não definida: o usuário de seed recebeu uma senha aleatória');
    }
    const passwordHash = await hashPassword(seedUserPassword || randomBytes(RANDOM_PASSWORD_BYTES).toString('hex'));

    await db.transaction(async (tx) => {
        const user = await tx.run(
            'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
            [SEED_USER.name, SEED_USER.email, passwordHash],
        );
        const courseIds = [];
        for (const course of SEED_COURSES) {
            const inserted = await tx.run(
                'INSERT INTO courses (title, price, active) VALUES (?, ?, 1)',
                [course.title, course.price],
            );
            courseIds.push(inserted.lastID);
        }
        const enrollment = await tx.run(
            'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
            [user.lastID, courseIds[0]],
        );
        await tx.run(
            'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
            [enrollment.lastID, SEED_COURSES[0].price, PAYMENT_STATUS.PAID],
        );
    });
}

module.exports = { seedDatabase };
