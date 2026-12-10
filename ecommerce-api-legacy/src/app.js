const express = require('express');
const sqlite3 = require('sqlite3').verbose();
const settings = require('./config/settings');
const LmsRepository = require('./repositories/lms_repository');
const CheckoutService = require('./services/checkout_service');
const ReportService = require('./services/report_service');
const CheckoutController = require('./controllers/checkout_controller');
const ReportController = require('./controllers/report_controller');
const UserController = require('./controllers/user_controller');
const createApiRouter = require('./routes/api_routes');

async function createApp(options = {}) {
    const db = options.db || new sqlite3.Database(':memory:');
    const repository = new LmsRepository(db);
    await repository.initialize();
    const app = express();
    app.use(express.json({ limit: '32kb' }));
    app.use('/api', createApiRouter({
        checkoutController: new CheckoutController(new CheckoutService(repository)),
        reportController: new ReportController(new ReportService(repository)),
        userController: new UserController(repository),
        settings: options.settings || settings
    }));
    app.use((error, _req, res, _next) => {
        // Log only safe error context; request bodies can contain credentials or payment data.
        console.error('Request failed:', error.name);
        return res.status(500).json({ error: 'Internal server error' });
    });
    return { app, db };
}

if (require.main === module) {
    createApp().then(({ app }) => {
        app.listen(settings.port, () => console.log(`LMS API listening on port ${settings.port}`));
    }).catch((error) => {
        console.error('Application startup failed:', error.message);
        process.exitCode = 1;
    });
}

module.exports = { createApp };
