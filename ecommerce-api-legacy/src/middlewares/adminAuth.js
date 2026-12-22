const { createHash, timingSafeEqual } = require('node:crypto');
const { DomainError } = require('../errors');

const digest = (value) => createHash('sha256').update(value).digest();

// Nega quando não há token configurado.
const requireAdmin = (adminToken) => (req, res, next) => {
    const sent = req.get('X-Admin-Token') || '';
    if (adminToken && timingSafeEqual(digest(sent), digest(adminToken))) return next();
    return next(new DomainError(401, 'Não autorizado'));
};

module.exports = { requireAdmin };
