function requireAdminToken(configuredToken) {
    return (req, res, next) => {
        if (!configuredToken) return res.status(503).json({ error: 'Admin authentication is not configured' });
        if (req.get('authorization') !== `Bearer ${configuredToken}`) {
            return res.status(401).json({ error: 'Unauthorized' });
        }
        return next();
    };
}
module.exports = requireAdminToken;
