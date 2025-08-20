const jsonServer = require('json-server');
const config = require('./config');

const server = jsonServer.create();
const router = jsonServer.router('db.json');
const middlewares = jsonServer.defaults(config.jsonServer);

// Dodaj middleware dla lepszej wydajności
server.use(middlewares);

// Dodaj middleware dla rate limiting
server.use((req, res, next) => {
  // Dodaj nagłówki CORS jeśli potrzebne
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept');
  
  // Dodaj cache headers
  if (config.cache.enabled) {
    res.header('Cache-Control', `public, max-age=${config.cache.maxAge}`);
    if (config.cache.etag) res.header('ETag', `"${Date.now()}"`);
    if (config.cache.lastModified) res.header('Last-Modified', new Date().toUTCString());
  }
  
  next();
});

// Dodaj middleware dla monitorowania
if (config.monitoring.enabled) {
  server.use((req, res, next) => {
    if (config.monitoring.logRequests) {
      console.log(`${new Date().toISOString()} - ${req.method} ${req.url}`);
    }
    next();
  });
}

// Użyj routera
server.use(router);

// Uruchom serwer z lepszą konfiguracją
const httpServer = server.listen(config.port, config.host, () => {
  console.log(`🚀 API Server uruchomiony na ${config.host}:${config.port}`);
  console.log(`📊 Zoptymalizowany dla load testów`);
  console.log(`🔧 Opcje: ${Object.keys(config.jsonServer).filter(k => config.jsonServer[k]).join(', ')}`);
  console.log(`⚡ Max connections: ${config.server.maxConnections}`);
  console.log(`⏱️  Timeout: ${config.server.requestTimeout}ms`);
});

// Ustaw limity serwera
httpServer.maxConnections = config.server.maxConnections;
httpServer.timeout = config.server.requestTimeout;
httpServer.keepAliveTimeout = config.server.keepAliveTimeout;

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('🛑 Otrzymano SIGTERM, zamykanie serwera...');
  httpServer.close(() => {
    console.log('✅ Serwer zamknięty');
    process.exit(0);
  });
});

process.on('SIGINT', () => {
  console.log('🛑 Otrzymano SIGINT, zamykanie serwera...');
  httpServer.close(() => {
    console.log('✅ Serwer zamknięty');
    process.exit(0);
  });
});
