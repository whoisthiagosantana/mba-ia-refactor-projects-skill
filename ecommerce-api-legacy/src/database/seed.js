const { randomBytes } = require('node:crypto');
const { PAYMENT_STATUS } = require('../constants');
const { hashPassword } = require('../services/passwordService');

async function seedDatabase(db, { userPassword }) {
    const passwordHash = await hashPassword(userPassword || randomBytes(32).toString('base64url'));

    await db.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
        ['Leonan', 'leonan@fullcycle.com.br', passwordHash]);
    await db.run('INSERT INTO courses (title, price, active) VALUES (?, ?, 1), (?, ?, 1)',
        ['Clean Architecture', 997.00, 'Docker', 497.00]);
    await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
    await db.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (1, ?, ?)',
        [997.00, PAYMENT_STATUS.PAID]);
}

module.exports = { seedDatabase };
