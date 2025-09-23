module.exports = {
  port:
    process.env
      .PORT || 3001,
  host:
    process.env
      .HOST ||
    "localhost",

  jsonServer: {
    noCors: true,
    noGzip: true,
    noCompression: true,
    noLogs: true,
    noStatic: true,
    noReadOnly: false,
    delay: 0,
  },

  server: {
    maxConnections: 1000,
    requestTimeout: 30000,
    responseTimeout: 30000,
    keepAlive: true,
    keepAliveTimeout: 5000,
  },

  cache: {
    enabled: true,
    maxAge: 300,
    etag: true,
    lastModified: true,
  },

  rateLimit: {
    enabled: false,
    windowMs:
      15 *
      60 *
      1000,
    max: 1000,
  },

  monitoring: {
    enabled: true,
    logRequests: true,
    logErrors: true,
    logPerformance: true,
  },
};
