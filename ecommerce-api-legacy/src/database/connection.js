const sqlite3 = require('sqlite3');
const logger = require('../logger');

function open(filename) {
    return new Promise((resolve, reject) => {
        const handle = new sqlite3.Database(filename, (error) => (error ? reject(error) : resolve(handle)));
    });
}

function promisifyHandle(handle) {
    const call = (method, sql, params) => new Promise((resolve, reject) => {
        handle[method](sql, params, (error, result) => (error ? reject(error) : resolve(result)));
    });

    return {
        get: (sql, params = []) => call('get', sql, params),
        all: (sql, params = []) => call('all', sql, params),
        run: (sql, params = []) => new Promise((resolve, reject) => {
            handle.run(sql, params, function onRun(error) {
                if (error) return reject(error);
                return resolve({ lastID: this.lastID, changes: this.changes });
            });
        }),
        close: () => new Promise((resolve, reject) => {
            handle.close((error) => (error ? reject(error) : resolve()));
        }),
    };
}

// A conexão é única (obrigatório para ':memory:'), então toda operação passa por uma fila:
// nada se intercala com uma transação em andamento.
async function createDatabase(filename) {
    const raw = promisifyHandle(await open(filename));
    await raw.run('PRAGMA foreign_keys = ON');

    let queue = Promise.resolve();
    const exclusive = (task) => {
        const result = queue.then(task);
        queue = result.catch(() => {});
        return result;
    };

    return {
        get: (sql, params) => exclusive(() => raw.get(sql, params)),
        all: (sql, params) => exclusive(() => raw.all(sql, params)),
        run: (sql, params) => exclusive(() => raw.run(sql, params)),
        close: () => exclusive(() => raw.close()),
        // Dentro de `work`, use somente o executor recebido; usar o objeto externo travaria a fila.
        transaction: (work) => exclusive(async () => {
            await raw.run('BEGIN IMMEDIATE');
            try {
                const result = await work(raw);
                await raw.run('COMMIT');
                return result;
            } catch (error) {
                await raw.run('ROLLBACK').catch((rollbackError) => logger.error('Falha no rollback', rollbackError));
                throw error;
            }
        }),
    };
}

module.exports = { createDatabase };
