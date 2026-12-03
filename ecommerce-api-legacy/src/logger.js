const write = (stream, level, message) => stream.write(`${new Date().toISOString()} ${level} ${message}\n`);

module.exports = {
    info: (message) => write(process.stdout, 'INFO', message),
    warn: (message) => write(process.stderr, 'WARN', message),
    error: (message, error) => write(process.stderr, 'ERROR', error ? `${message}: ${error.stack || error}` : message),
};
