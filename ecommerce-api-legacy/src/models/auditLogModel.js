const auditLogModel = (db) => ({
    record: (action, executor = db) => executor.run(
        "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
        [action],
    ),
});

module.exports = auditLogModel;
