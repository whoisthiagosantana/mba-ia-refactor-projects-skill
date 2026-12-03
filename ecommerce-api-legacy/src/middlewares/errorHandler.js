const { STATUS_CODES } = require('node:http');
const { DomainError } = require('../errors');
const logger = require('../logger');

const INTERNAL_ERROR = 500;

// O Express identifica o handler de erro pelos quatro parâmetros.
// eslint-disable-next-line no-unused-vars
function errorHandler(error, req, res, next) {
    if (error instanceof DomainError) return res.status(error.status).send(error.message);

    // Erros de parsing do corpo trazem o status 4xx; a mensagem interna não é devolvida.
    if (error.status >= 400 && error.status < INTERNAL_ERROR) {
        return res.status(error.status).send(STATUS_CODES[error.status]);
    }

    logger.error(`Erro não tratado em ${req.method} ${req.path}`, error);
    return res.status(INTERNAL_ERROR).send('Erro interno');
}

module.exports = errorHandler;
