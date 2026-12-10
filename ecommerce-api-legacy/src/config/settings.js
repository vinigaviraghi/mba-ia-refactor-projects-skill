function integerSetting(name, fallback) {
    const value = process.env[name];
    if (value === undefined || value === '') return fallback;
    const parsed = Number.parseInt(value, 10);
    return Number.isInteger(parsed) && parsed > 0 ? parsed : fallback;
}

module.exports = {
    port: integerSetting('PORT', 3000),
    adminApiToken: process.env.ADMIN_API_TOKEN || ''
};
