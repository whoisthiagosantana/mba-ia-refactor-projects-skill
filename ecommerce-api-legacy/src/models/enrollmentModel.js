const create = async (executor, { userId, courseId }) => {
    const { lastID } = await executor.run(
        'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
    return lastID;
};

const removeByUser = (executor, userId) =>
    executor.run('DELETE FROM enrollments WHERE user_id = ?', [userId]);

// Uma única consulta; LEFT JOIN mantém os cursos sem matrícula.
const listByCourse = (executor) => executor.all(`
    SELECT c.id AS courseId, c.title AS course, e.id AS enrollmentId,
           u.name AS student, p.amount, p.status
      FROM courses c
      LEFT JOIN enrollments e ON e.course_id = c.id
      LEFT JOIN users u ON u.id = e.user_id
      LEFT JOIN payments p ON p.enrollment_id = e.id
     ORDER BY c.id, e.id
`);

module.exports = { create, removeByUser, listByCourse };
