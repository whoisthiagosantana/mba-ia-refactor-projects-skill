const { DomainError } = require('../errors');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const CARD_PATTERN = /^\d{13,19}$/;
const ID_PATTERN = /^[1-9]\d{0,14}$/;
const MAX_TEXT_LENGTH = 200;

const isText = (value) =>
    typeof value === 'string' && value.trim() !== '' && value.length <= MAX_TEXT_LENGTH;

// Aceita número ou texto numérico, como o contrato original.
const toId = (value) =>
    ((typeof value === 'number' || typeof value === 'string') && ID_PATTERN.test(String(value))
        ? Number(value)
        : null);

function parseCheckout(body = {}) {
    const { usr: name, eml: email, pwd: password, c_id: rawCourseId, card } = body;
    const courseId = toId(rawCourseId);

    const valid = isText(name)
        && isText(email) && EMAIL_PATTERN.test(email)
        && isText(password)
        && courseId !== null
        && typeof card === 'string' && CARD_PATTERN.test(card);
    if (!valid) throw new DomainError(400, 'Bad Request');

    return { name, email, password, courseId, card };
}

function parseUserId(value) {
    const userId = toId(value);
    if (userId === null) throw new DomainError(400, 'Bad Request');
    return userId;
}

module.exports = { parseCheckout, parseUserId };
