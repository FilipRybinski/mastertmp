const path = require("path");

module.exports = {
  applications: {
    nextjs: {
      name: "Next.js SSR",
      description:
        "Next.js with Server-Side Rendering",
      url: "http://localhost:3000",
      port: 3000,
    },
    angular: {
      name: "Angular CSR",
      description:
        "Angular Client-Side Rendering",
      url: "http://localhost:4200",
      port: 4200,
    },
    angularSSR: {
      name: "Angular SSR",
      description:
        "Angular with Server-Side Rendering",
      url: "http://localhost:4000",
      port: 4000,
    },
    react: {
      name: "React CSR",
      description:
        "React Client-Side Rendering",
      url: "http://localhost:5173",
      port: 5173,
    },
  },

  testPages: {
    nextjs: [
      {
        name: "Home",
        path: "/",
      },
      {
        name: "Products",
        path: "/products",
      },
      {
        name: "Products SSR",
        path: "/products-ssr",
      },
      {
        name: "Products Table",
        path: "/products/table",
      },
      {
        name: "Product Detail (id=1)",
        path: "/product/1",
      },
      {
        name: "Product Detail (id=50)",
        path: "/product/50",
      },
      {
        name: "Product Detail (id=100)",
        path: "/product/100",
      },
      {
        name: "Product Detail (id=150)",
        path: "/product/150",
      },
      {
        name: "Product Detail (id=200)",
        path: "/product/200",
      },
      {
        name: "Contact",
        path: "/contact",
      },
      {
        name: "About",
        path: "/about",
      },
    ],
    angular: [
      {
        name: "Home",
        path: "/",
      },
      {
        name: "Products",
        path: "/products",
      },
      {
        name: "Products Table",
        path: "/products/table",
      },
      {
        name: "Product Detail (id=1)",
        path: "/product/1",
      },
      {
        name: "Product Detail (id=50)",
        path: "/product/50",
      },
      {
        name: "Product Detail (id=100)",
        path: "/product/100",
      },
      {
        name: "Product Detail (id=150)",
        path: "/product/150",
      },
      {
        name: "Product Detail (id=200)",
        path: "/product/200",
      },
      {
        name: "Contact",
        path: "/contact",
      },
      {
        name: "About",
        path: "/about",
      },
    ],
    angularSSR: [
      {
        name: "Home",
        path: "/",
      },
      {
        name: "Products",
        path: "/products",
      },
      {
        name: "Products Table",
        path: "/products/table",
      },
      {
        name: "Product Detail (id=1)",
        path: "/product/1",
      },
      {
        name: "Product Detail (id=50)",
        path: "/product/50",
      },
      {
        name: "Product Detail (id=100)",
        path: "/product/100",
      },
      {
        name: "Product Detail (id=150)",
        path: "/product/150",
      },
      {
        name: "Product Detail (id=200)",
        path: "/product/200",
      },
      {
        name: "Contact",
        path: "/contact",
      },
      {
        name: "About",
        path: "/about",
      },
    ],
    react: [
      {
        name: "Home",
        path: "/",
      },
      {
        name: "Products",
        path: "/products",
      },
      {
        name: "Products Virtualized",
        path: "/products-virtualized",
      },
      {
        name: "Products Table",
        path: "/products/table",
      },
      {
        name: "Product Detail (id=1)",
        path: "/product/1",
      },
      {
        name: "Product Detail (id=50)",
        path: "/product/50",
      },
      {
        name: "Product Detail (id=100)",
        path: "/product/100",
      },
      {
        name: "Product Detail (id=150)",
        path: "/product/150",
      },
      {
        name: "Product Detail (id=200)",
        path: "/product/200",
      },
      {
        name: "Contact",
        path: "/contact",
      },
      {
        name: "About",
        path: "/about",
      },
    ],
  },

  lighthouse: {
    onlyCategories:
      [
        "performance",
        "accessibility",
        "best-practices",
        "seo",
      ],

    formFactor:
      "desktop",
    screenEmulation:
      {
        mobile: false,
        width: 1350,
        height: 940,
        deviceScaleFactor: 1,
        disabled: false,
      },

    throttling: {
      rttMs: 40,
      throughputKbps: 10240,
      cpuSlowdownMultiplier: 1,
      requestLatencyMs: 0,
      downloadThroughputKbps: 0,
      uploadThroughputKbps: 0,
    },

    metrics: [
      "firstContentfulPaint",
      "largestContentfulPaint",
      "firstInputDelay",
      "cumulativeLayoutShift",
      "speedIndex",
      "totalBlockingTime",
      "timeToFirstByte",
      "interactive",
    ],
  },

  test: {
    runs: 3,
    timeout: 30000,
    waitForNetworkIdle: true,
  },

  output: {
    jsonDir:
      "./json-results",
    reportsDir:
      "./reports",
    chartsDir:
      "./charts",
    bundleAnalysisDir:
      "./bundle-analysis",
  },

  playwright: {
    headless: true,
    viewport: {
      width: 1350,
      height: 940,
    },
    timeout: 30000,
    waitForNetworkIdle: true,
  },

  loadTesting: {
    artillery: {
      duration: 60,
      arrivalRate: 10,
      maxVUs: 50,
    },
    k6: {
      duration:
        "60s",
      vus: 10,
      maxVUs: 50,
    },
  },
};
