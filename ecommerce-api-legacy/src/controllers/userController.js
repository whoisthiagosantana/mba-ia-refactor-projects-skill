const { parseUserId } = require('../validators/requestValidators');

const createUserController = (userService) => ({
    async remove(req, res) {
        await userService.remove(parseUserId(req.params.id));
        res.send('Usuário deletado junto com suas matrículas e pagamentos.');
    },
});

module.exports = { createUserController };
