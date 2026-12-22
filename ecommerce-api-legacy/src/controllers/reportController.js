const createReportController = (reportService) => ({
    async financial(req, res) {
        res.json(await reportService.financialReport());
    },
});

module.exports = { createReportController };
