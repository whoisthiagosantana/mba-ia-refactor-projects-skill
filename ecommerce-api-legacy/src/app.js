const express = require('express');
const { loadConfig } = require('./config');
const logger = require('./logger');
const { createDatabase } = require('./database/connection');
const { createSchema } = require('./database/schema');
const { seedDatabase } = require('./database/seed');
const userModel = require('./models/userModel');
const courseModel = require('./models/courseModel');
const enrollmentModel = require('./models/enrollmentModel');
const paymentModel = require('./models/paymentModel');
const auditLogModel = require('./models/auditLogModel');
const paymentService = require('./services/paymentService');
const checkoutService = require('./services/checkoutService');
const reportService = require('./services/reportService');
const checkoutController = require('./controllers/checkoutController');
const reportController = require('./controllers/reportController');
const userController = require('./controllers/userController');
const adminAuth = require('./middlewares/adminAuth');
const errorHandler = require('./middlewares/errorHandler');
const createRoutes = require('./routes');

async function createApp(config) {
    const db = await createDatabase(config.databasePath);
    await createSchema(db);
    await seedDatabase(db, config);

    const users = userModel(db);
    const courses = courseModel(db);
    const checkout = checkoutService({
        db,
        users,
        courses,
        enrollments: enrollmentModel(db),
        payments: paymentModel(db),
        auditLogs: auditLogModel(db),
        paymentGateway: paymentService(),
    });

    const app = express();
    app.use(express.json());
    app.use(createRoutes({
        checkoutController: checkoutController(checkout),
        reportController: reportController(reportService({ courses })),
        userController: userController(users),
        requireAdmin: adminAuth(config.adminToken),
    }));
    app.use(errorHandler);

    return { app, db };
}

async function start() {
    const config = loadConfig();
    const { app } = await createApp(config);
    const server = app.listen(config.port, () => {
        logger.info(`Frankenstein LMS rodando na porta ${config.port}...`);
    });
    server.on('error', (error) => {
        logger.error('Falha ao abrir a porta', error);
        process.exit(1);
    });
}

if (require.main === module) {
    start().catch((error) => {
        logger.error('Falha ao iniciar a aplicação', error);
        process.exit(1);
    });
}

module.exports = { createApp };
