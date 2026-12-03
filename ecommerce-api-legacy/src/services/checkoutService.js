const { DomainError } = require('../errors');
const { PAYMENT_STATUS } = require('../models/paymentStatus');
const { hashPassword, verifyPassword } = require('../security/password');

async function assertPassword(password, storedHash) {
    if (!(await verifyPassword(password, storedHash))) {
        throw new DomainError(401, 'Credenciais inválidas');
    }
}

const checkoutService = ({ db, users, courses, enrollments, payments, auditLogs, paymentGateway }) => ({
    async checkout({ userName, email, password, courseId, cardNumber }) {
        const course = await courses.findActiveById(courseId);
        if (!course) throw new DomainError(404, 'Curso não encontrado');

        // O hash é calculado fora da transação para não segurar a fila do banco.
        const knownUser = await users.findByEmail(email);
        if (knownUser) await assertPassword(password, knownUser.pass);
        const newPasswordHash = knownUser ? null : await hashPassword(password);

        return db.transaction(async (tx) => {
            const currentUser = await users.findByEmail(email, tx);
            // A conta pode ter mudado entre a primeira consulta e a transação.
            if (currentUser && currentUser.pass !== knownUser?.pass) {
                await assertPassword(password, currentUser.pass);
            }
            if (currentUser && await enrollments.exists(currentUser.id, course.id, tx)) {
                throw new DomainError(409, 'Usuário já matriculado neste curso');
            }

            // A cobrança é decidida antes de qualquer escrita.
            const status = paymentGateway.authorize(cardNumber);
            if (status === PAYMENT_STATUS.DENIED) throw new DomainError(400, 'Pagamento recusado');

            const userId = currentUser
                ? currentUser.id
                : await users.create(
                    { name: userName, email, passwordHash: newPasswordHash ?? await hashPassword(password) },
                    tx,
                );
            const enrollmentId = await enrollments.create(userId, course.id, tx);
            await payments.create({ enrollmentId, amount: course.price, status }, tx);
            await auditLogs.record(`Checkout curso ${course.id} por ${userId}`, tx);

            return { enrollmentId };
        });
    },
});

module.exports = checkoutService;
