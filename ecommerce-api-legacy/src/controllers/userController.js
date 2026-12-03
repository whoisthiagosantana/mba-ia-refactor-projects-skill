const { DomainError } = require('../errors');
const { parseId } = require('../validators/requestValidators');

const userController = (users) => ({
    async remove(req, res) {
        const removed = await users.anonymize(parseId(req.params.id));
        if (!removed) throw new DomainError(404, 'Usuário não encontrado');
        res.send('Usuário deletado. O histórico de matrículas e pagamentos foi preservado sem dados pessoais.');
    },
});

module.exports = userController;
