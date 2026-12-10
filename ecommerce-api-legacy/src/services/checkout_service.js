const { hashPassword } = require('../models/password');

class CheckoutService {
    constructor(repository) { this.repository = repository; }

    async checkout({ name, email, password, courseId, card }) {
        const course = await this.repository.findActiveCourse(courseId);
        if (!course) return { status: 404, body: 'Curso não encontrado' };

        return this.repository.transaction(async () => {
            let user = await this.repository.findUserByEmail(email);
            let userId = user && user.id;
            if (!userId) {
                const created = await this.repository.createUser(name, email, hashPassword(password || require('crypto').randomBytes(24).toString('hex')));
                userId = created.lastID;
            }

            // Keep the challenge's deterministic card-brand payment behavior; never retain or log card data.
            const paymentStatus = String(card).startsWith('4') ? 'PAID' : 'DENIED';
            if (paymentStatus === 'DENIED') {
                const error = new Error('Pagamento recusado');
                error.httpStatus = 400;
                throw error;
            }
            const enrollment = await this.repository.createEnrollment(userId, courseId);
            await this.repository.createPayment(enrollment.lastID, course.price, paymentStatus);
            await this.repository.createAudit(`Checkout curso ${courseId} por ${userId}`);
            return { status: 200, body: { msg: 'Sucesso', enrollment_id: enrollment.lastID } };
        });
    }
}
module.exports = CheckoutService;
