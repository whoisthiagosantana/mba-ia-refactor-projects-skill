const { PAYMENT_STATUS } = require('../models/paymentStatus');
const logger = require('../logger');

// Gateway simulado: aprova cartões com este prefixo.
const APPROVED_CARD_PREFIX = '4';
const VISIBLE_CARD_DIGITS = 4;

const maskCard = (cardNumber) => `**** ${cardNumber.slice(-VISIBLE_CARD_DIGITS)}`;

const paymentService = () => ({
    authorize(cardNumber) {
        const status = cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
        logger.info(`Pagamento processado: cartão ${maskCard(cardNumber)}, status ${status}`);
        return status;
    },
});

module.exports = paymentService;
