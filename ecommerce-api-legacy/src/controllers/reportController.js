const reportController = (reports) => ({
    async financial(req, res) {
        res.json(await reports.financialReport());
    },
});

module.exports = reportController;
