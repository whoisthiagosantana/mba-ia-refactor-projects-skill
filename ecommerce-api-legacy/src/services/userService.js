const { DomainError } = require('../errors');
const userModel = require('../models/userModel');
const enrollmentModel = require('../models/enrollmentModel');
const paymentModel = require('../models/paymentModel');

function createUserService(db) {
    return {
        remove(userId) {
            return db.transaction(async (tx) => {
                if (!(await userModel.findById(tx, userId))) {
                    throw new DomainError(404, 'Usuário não encontrado');
                }
                await paymentModel.removeByUser(tx, userId);
                await enrollmentModel.removeByUser(tx, userId);
                await userModel.remove(tx, userId);
            });
        },
    };
}

module.exports = { createUserService };
