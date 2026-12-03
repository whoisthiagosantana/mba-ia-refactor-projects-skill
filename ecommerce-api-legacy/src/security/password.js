const { scrypt, randomBytes, timingSafeEqual } = require('node:crypto');
const { promisify } = require('node:util');

const deriveKey = promisify(scrypt);
const SALT_BYTES = 16;
const KEY_BYTES = 64;

async function hashPassword(password) {
    const salt = randomBytes(SALT_BYTES);
    const key = await deriveKey(password, salt, KEY_BYTES);
    return `${salt.toString('hex')}:${key.toString('hex')}`;
}

async function verifyPassword(password, stored) {
    const [salt, expected] = String(stored).split(':');
    if (!salt || !expected) return false;
    const key = await deriveKey(password, Buffer.from(salt, 'hex'), KEY_BYTES);
    const expectedKey = Buffer.from(expected, 'hex');
    return expectedKey.length === key.length && timingSafeEqual(expectedKey, key);
}

module.exports = { hashPassword, verifyPassword };
