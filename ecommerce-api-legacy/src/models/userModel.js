const userModel = (db) => ({
    findByEmail: (email, executor = db) => executor.get('SELECT id, pass FROM users WHERE email = ?', [email]),

    async create({ name, email, passwordHash }, executor = db) {
        const { lastID } = await executor.run(
            'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
            [name, email, passwordHash],
        );
        return lastID;
    },

    // Apaga os dados pessoais e mantém a linha, para o histórico financeiro não ficar órfão.
    async anonymize(userId, executor = db) {
        const { changes } = await executor.run(
            `UPDATE users SET name = NULL, email = NULL, pass = NULL, deleted_at = datetime('now')
             WHERE id = ? AND deleted_at IS NULL`,
            [userId],
        );
        return changes > 0;
    },
});

module.exports = userModel;
