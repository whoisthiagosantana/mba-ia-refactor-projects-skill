const DEFAULT_PORT = 3000;

const config = Object.freeze({
    port: Number(process.env.PORT) || DEFAULT_PORT,
    databasePath: ':memory:',
    // Sem ADMIN_TOKEN as rotas administrativas negam qualquer chamador.
    adminToken: process.env.ADMIN_TOKEN || null,
    // Sem SEED_USER_PASSWORD a conta de seed recebe uma senha aleatória.
    seedUserPassword: process.env.SEED_USER_PASSWORD || null,
});

module.exports = config;
