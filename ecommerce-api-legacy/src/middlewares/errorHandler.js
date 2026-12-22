const logger = require('../logger');
const { DomainError } = require('../errors');

const asyncHandler = (handler) => (req, res, next) => {
    Promise.resolve(handler(req, res, next)).catch(next);
};

// Respostas de erro em texto, como no contrato original.
function errorHandler(error, req, res, next) {
    if (res.headersSent) return next(error);
    if (error instanceof DomainError) return res.status(error.status).send(error.message);

    // Erros do express.json (corpo malformado ou grande demais).
    if (error.status >= 400 && error.status < 500) return res.status(error.status).send('Bad Request');

    logger.error(error.stack || String(error));
    return res.status(500).send('Erro interno');
}

module.exports = { asyncHandler, errorHandler };
