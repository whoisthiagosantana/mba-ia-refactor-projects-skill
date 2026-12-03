const DEFAULT_PORT = 3000;
const IN_MEMORY_DATABASE = ':memory:';

function loadConfig(env = process.env) {
    const config = {
        environment: env.NODE_ENV || 'development',
        port: Number(env.PORT) || DEFAULT_PORT,
        databasePath: env.DB_PATH || IN_MEMORY_DATABASE,
        adminToken: env.ADMIN_TOKEN || null,
        seedUserPassword: env.SEED_USER_PASSWORD || null,
    };

    if (config.environment === 'production' && !config.adminToken) {
        throw new Error('ADMIN_TOKEN é obrigatório quando NODE_ENV=production');
    }

    return Object.freeze(config);
}

module.exports = { loadConfig };
