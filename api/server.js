const jsonServer = require('json-server');
const config = require('./config');

const server = jsonServer.create();
const router = jsonServer.router('db.json');
const middlewares = jsonServer.defaults(config.jsonServer);

server.use(middlewares);

server.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept');
  
  if (config.cache.enabled) {
    res.header('Cache-Control', `public, max-age=${config.cache.maxAge}`);
    if (config.cache.etag) res.header('ETag', `"${Date.now()}"`);
    if (config.cache.lastModified) res.header('Last-Modified', new Date().toUTCString());
  }
  
  next();
});

if (config.monitoring.enabled) {
  server.use((req, res, next) => {
    if (config.monitoring.logRequests) {
      console.log(`${new Date().toISOString()} - ${req.method} ${req.url}`);
    }
    next();
  });
}

server.use(router);

const httpServer = server.listen(config.port, config.host, () => {
  
});

httpServer.maxConnections = config.server.maxConnections;
httpServer.timeout = config.server.requestTimeout;
httpServer.keepAliveTimeout = config.server.keepAliveTimeout;

process.on('SIGTERM', () => {
  httpServer.close(() => {
    process.exit(0);
  });
});

process.on('SIGINT', () => {
  httpServer.close(() => {
    process.exit(0);
  });
});
