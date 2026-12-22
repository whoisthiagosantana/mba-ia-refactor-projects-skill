const create = (executor, { enrollmentId, amount, status }) => executor.run(
    'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollmentId, amount, status]);

const removeByUser = (executor, userId) => executor.run(
    'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)', [userId]);

module.exports = { create, removeByUser };
