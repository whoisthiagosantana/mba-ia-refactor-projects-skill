const { DomainError } = require('../errors');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const CARD_PATTERN = /^\d{13,19}$/;
const CARD_SEPARATORS = /[\s-]/g;
const ID_PATTERN = /^[1-9]\d*$/;

const badRequest = () => new DomainError(400, 'Bad Request');
const isFilledString = (value) => typeof value === 'string' && value.trim().length > 0;

function parseId(value) {
    const isValidType = typeof value === 'string' || typeof value === 'number';
    if (!isValidType || !ID_PATTERN.test(String(value)) || !Number.isSafeInteger(Number(value))) {
        throw badRequest();
    }
    return Number(value);
}

// Traduz os nomes públicos (usr, eml, pwd, c_id, card) para os nomes do domínio.
function parseCheckout(body) {
    const { usr, eml, pwd, c_id: courseId, card } = body || {};
    if (![usr, eml, pwd, card].every(isFilledString) || !EMAIL_PATTERN.test(eml)) throw badRequest();

    const cardNumber = card.replace(CARD_SEPARATORS, '');
    if (!CARD_PATTERN.test(cardNumber)) throw badRequest();

    return { userName: usr, email: eml, password: pwd, courseId: parseId(courseId), cardNumber };
}

module.exports = { parseCheckout, parseId };
