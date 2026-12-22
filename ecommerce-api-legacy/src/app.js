const express = require('express');
const config = require('./config');
const logger = require('./logger');
const { createDatabase } = require('./database/connection');
const { createSchema } = require('./database/schema');
const { seedDatabase } = require('./database/seed');
const { createCheckoutService } = require('./services/checkoutService');
const { createReportService } = require('./services/reportService');
const { createUserService } = require('./services/userService');
const { createCheckoutController } = require('./controllers/checkoutController');
const { createReportController } = require('./controllers/reportController');
const { createUserController } = require('./controllers/userController');
const { createRoutes } = require('./routes');
const { requireAdmin } = require('./middlewares/adminAuth');
const { errorHandler } = require('./middlewares/errorHandler');

function createApp(db) {
    const app = express();
    app.use(express.json());
    app.use(createRoutes({
        checkoutController: createCheckoutController(createCheckoutService(db)),
        reportController: createReportController(createReportService(db)),
        userController: createUserController(createUserService(db)),
        requireAdmin: requireAdmin(config.adminToken),
    }));
    app.use(errorHandler);
    return app;
}

async function start() {
    const db = createDatabase(config.databasePath);
    await createSchema(db);
    await seedDatabase(db, { userPassword: config.seedUserPassword });

    createApp(db).listen(config.port, () => {
        logger.info(`LMS API rodando na porta ${config.port}`);
    });
}

start().catch((error) => {
    logger.error(`Falha ao iniciar: ${error.stack || error}`);
    process.exit(1);
});
