const { PAYMENT_STATUS } = require('../constants');

// Gateway simulado: aprova os cartões que começam com este prefixo.
const APPROVED_CARD_PREFIX = '4';
const VISIBLE_CARD_DIGITS = 4;

const authorize = (card) =>
    (card.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED);

const maskCard = (card) => `**** ${card.slice(-VISIBLE_CARD_DIGITS)}`;

module.exports = { authorize, maskCard };
