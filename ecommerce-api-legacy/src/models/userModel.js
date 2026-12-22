// `executor` é o banco ou a transação em andamento.
const findByEmail = (executor, email) =>
    executor.get('SELECT id, pass AS passwordHash FROM users WHERE email = ?', [email]);

const create = async (executor, { name, email, passwordHash }) => {
    const { lastID } = await executor.run(
        'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]);
    return lastID;
};

const findById = (executor, id) => executor.get('SELECT id FROM users WHERE id = ?', [id]);

const remove = (executor, id) => executor.run('DELETE FROM users WHERE id = ?', [id]);

module.exports = { findByEmail, findById, create, remove };
