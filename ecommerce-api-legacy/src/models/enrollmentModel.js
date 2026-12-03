const enrollmentModel = (db) => ({
    async exists(userId, courseId, executor = db) {
        const row = await executor.get(
            'SELECT 1 FROM enrollments WHERE user_id = ? AND course_id = ?',
            [userId, courseId],
        );
        return Boolean(row);
    },

    async create(userId, courseId, executor = db) {
        const { lastID } = await executor.run(
            'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
            [userId, courseId],
        );
        return lastID;
    },
});

module.exports = enrollmentModel;
