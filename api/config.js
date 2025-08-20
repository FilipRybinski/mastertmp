module.exports = {
  // Podstawowa konfiguracja
  port: process.env.PORT || 3001,
  host: process.env.HOST || 'localhost',
  
  // Opcje json-server
  jsonServer: {
    noCors: true,
    noGzip: true,
    noCompression: true,
    noLogs: true,
    noStatic: true,
    noReadOnly: false,
    delay: 0
  },
  
  // Opcje serwera
  server: {
    maxConnections: 1000,
    requestTimeout: 30000,
    responseTimeout: 30000,
    keepAlive: true,
    keepAliveTimeout: 5000
  },
  
  // Opcje cache
  cache: {
    enabled: true,
    maxAge: 300,
    etag: true,
    lastModified: true
  },
  
  // Opcje rate limiting
  rateLimit: {
    enabled: false, // Wyłączone dla load testów
    windowMs: 15 * 60 * 1000, // 15 minut
    max: 1000 // max 1000 requestów na okno
  },
  
  // Opcje monitorowania
  monitoring: {
    enabled: true,
    logRequests: true,
    logErrors: true,
    logPerformance: true
  }
};
