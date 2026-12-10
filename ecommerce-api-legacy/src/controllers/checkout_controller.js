class CheckoutController {
    constructor(service) { this.service = service; }
    create = async (req, res, next) => {
        const { usr, eml, pwd, c_id: courseId, card } = req.body || {};
        if (!usr || !eml || !courseId || !card) return res.status(400).send('Bad Request');
        try {
            const result = await this.service.checkout({ name: usr, email: eml, password: pwd, courseId, card });
            return res.status(result.status).send(result.body);
        } catch (error) {
            if (error.httpStatus) return res.status(error.httpStatus).send(error.message);
            return next(error);
        }
    };
}
module.exports = CheckoutController;
