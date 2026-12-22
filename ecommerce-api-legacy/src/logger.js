const write = (stream, level, message) => {
    stream.write(`${new Date().toISOString()} ${level} ${message}\n`);
};

module.exports = {
    info: (message) => write(process.stdout, 'INFO', message),
    error: (message) => write(process.stderr, 'ERROR', message),
};
