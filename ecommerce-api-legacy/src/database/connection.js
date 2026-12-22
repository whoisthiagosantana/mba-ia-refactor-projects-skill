const sqlite3 = require('sqlite3').verbose();

function createDatabase(path) {
    const connection = new sqlite3.Database(path);

    const raw = {
        run: (sql, params = []) => new Promise((resolve, reject) => {
            connection.run(sql, params, function onRun(error) {
                if (error) return reject(error);
                resolve({ lastID: this.lastID, changes: this.changes });
            });
        }),
        get: (sql, params = []) => new Promise((resolve, reject) => {
            connection.get(sql, params, (error, row) => (error ? reject(error) : resolve(row)));
        }),
        all: (sql, params = []) => new Promise((resolve, reject) => {
            connection.all(sql, params, (error, rows) => (error ? reject(error) : resolve(rows)));
        }),
    };

    // Há uma só conexão: tudo passa por uma fila para que nenhuma operação
    // entre no meio de uma transação alheia.
    let queue = Promise.resolve();
    const enqueue = (task) => {
        const result = queue.then(task);
        queue = result.catch(() => {});
        return result;
    };

    return {
        run: (sql, params) => enqueue(() => raw.run(sql, params)),
        get: (sql, params) => enqueue(() => raw.get(sql, params)),
        all: (sql, params) => enqueue(() => raw.all(sql, params)),
        // `work` recebe o executor da transação e não pode usar o banco por fora dele.
        transaction: (work) => enqueue(async () => {
            await raw.run('BEGIN IMMEDIATE');
            try {
                const result = await work(raw);
                await raw.run('COMMIT');
                return result;
            } catch (error) {
                await raw.run('ROLLBACK');
                throw error;
            }
        }),
    };
}

module.exports = { createDatabase };
