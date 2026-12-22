const { PAYMENT_STATUS } = require('../constants');
const enrollmentModel = require('../models/enrollmentModel');

function createReportService(db) {
    return {
        async financialReport() {
            const rows = await enrollmentModel.listByCourse(db);
            const courses = new Map();

            for (const row of rows) {
                if (!courses.has(row.courseId)) {
                    courses.set(row.courseId, { course: row.course, revenue: 0, students: [] });
                }
                if (row.enrollmentId === null) continue;

                const data = courses.get(row.courseId);
                if (row.status === PAYMENT_STATUS.PAID) data.revenue += row.amount;
                data.students.push({ student: row.student ?? 'Unknown', paid: row.amount ?? 0 });
            }

            return [...courses.values()];
        },
    };
}

module.exports = { createReportService };
