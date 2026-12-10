class ReportController {
    constructor(service) { this.service = service; }
    financial = async (_req, res, next) => {
        try { return res.json(await this.service.financialReport()); }
        catch (error) { return next(error); }
    };
}
module.exports = ReportController;
