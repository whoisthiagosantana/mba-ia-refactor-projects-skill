const { parseCheckout } = require('../validators/requestValidators');

const checkoutController = (checkout) => ({
    async create(req, res) {
        const { enrollmentId } = await checkout.checkout(parseCheckout(req.body));
        res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
    },
});

module.exports = checkoutController;
