const express = require('express');
const requireAdminToken = require('../middleware/admin_auth');

function createApiRouter({ checkoutController, reportController, userController, settings }) {
    const router = express.Router();
    router.post('/checkout', checkoutController.create);
    router.get('/admin/financial-report', requireAdminToken(settings.adminApiToken), reportController.financial);
    router.delete('/users/:id', userController.remove);
    return router;
}
module.exports = createApiRouter;
