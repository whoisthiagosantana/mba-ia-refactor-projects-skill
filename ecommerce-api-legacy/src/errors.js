class DomainError extends Error {
    constructor(status, message) {
        super(message);
        this.name = 'DomainError';
        this.status = status;
    }
}

module.exports = { DomainError };
