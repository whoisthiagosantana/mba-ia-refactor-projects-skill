const { createHash, timingSafeEqual } = require('node:crypto');
const { DomainError } = require('../errors');
const logger = require('../logger');

const ADMIN_TOKEN_HEADER = 'X-Admin-Token';

const digest = (value) => createHash('sha256').update(value).digest();

// Sem ADMIN_TOKEN o comportamento original (acesso livre) é mantido, com aviso no boot.
function adminAuth(adminToken) {
    if (!adminToken) {
        logger.warn('ADMIN_TOKEN não definido: rotas administrativas estão abertas');
        return (req, res, next) => next();
    }
    const expected = digest(adminToken);

    return (req, res, next) => {
        const sent = req.get(ADMIN_TOKEN_HEADER) || '';
        if (timingSafeEqual(digest(sent), expected)) return next();
        return next(new DomainError(401, 'Não autorizado'));
    };
}

module.exports = adminAuth;
