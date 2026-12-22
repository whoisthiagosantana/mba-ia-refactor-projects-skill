const { parseCheckout } = require('../validators/requestValidators');

const createCheckoutController = (checkoutService) => ({
    async create(req, res) {
        const { enrollmentId } = await checkoutService.checkout(parseCheckout(req.body));
        res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
    },
});

module.exports = { createCheckoutController };
