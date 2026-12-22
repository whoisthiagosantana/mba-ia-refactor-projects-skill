const findActiveById = (executor, id) =>
    executor.get('SELECT id, title, price FROM courses WHERE id = ? AND active = 1', [id]);

module.exports = { findActiveById };
