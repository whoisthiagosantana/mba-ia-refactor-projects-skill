const { PAYMENT_STATUS } = require('../constants');
const { DomainError } = require('../errors');
const logger = require('../logger');
const userModel = require('../models/userModel');
const courseModel = require('../models/courseModel');
const enrollmentModel = require('../models/enrollmentModel');
const paymentModel = require('../models/paymentModel');
const auditLogModel = require('../models/auditLogModel');
const { hashPassword, verifyPassword } = require('./passwordService');
const paymentService = require('./paymentService');

async function assertOwner(user, password) {
    if (!(await verifyPassword(password, user.passwordHash))) {
        throw new DomainError(401, 'Credenciais inválidas');
    }
    return user.id;
}

function createCheckoutService(db) {
    return {
        async checkout({ name, email, password, courseId, card }) {
            const course = await courseModel.findActiveById(db, courseId);
            if (!course) throw new DomainError(404, 'Curso não encontrado');

            // Conta existente só é usada com a senha correta.
            const existing = await userModel.findByEmail(db, email);
            const existingId = existing ? await assertOwner(existing, password) : null;

            const status = paymentService.authorize(card);
            logger.info(`Pagamento ${status} no cartão ${paymentService.maskCard(card)}`);
            if (status === PAYMENT_STATUS.DENIED) throw new DomainError(400, 'Pagamento recusado');

            const passwordHash = existingId ? null : await hashPassword(password);

            return db.transaction(async (tx) => {
                let userId = existingId;
                if (!userId) {
                    // Outra requisição pode ter criado o mesmo e-mail nesse intervalo.
                    const created = await userModel.findByEmail(tx, email);
                    userId = created
                        ? await assertOwner(created, password)
                        : await userModel.create(tx, { name, email, passwordHash });
                }

                const enrollmentId = await enrollmentModel.create(tx, { userId, courseId: course.id });
                await paymentModel.create(tx, { enrollmentId, amount: course.price, status });
                await auditLogModel.record(tx, `Checkout curso ${course.id} por ${userId}`);
                return { enrollmentId };
            });
        },
    };
}

module.exports = { createCheckoutService };
