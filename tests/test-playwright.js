#!/usr/bin/env node

const {
  chromium,
} = require("playwright");
const fs = require("fs-extra");
const path = require("path");
const config = require("./config");

class PlaywrightRunner {
  constructor() {
    this.results =
      {};
    this.browser =
      null;
  }

  async launchBrowser() {
    
    this.browser =
      await chromium.launch(
        {
          headless: true,
          args: [
            "--no-sandbox",
            "--disable-dev-shm-usage",
          ],
        }
      );
    
  }

  async closeBrowser() {
    if (
      this.browser
    ) {
      try {
        await this.browser.close();
        
      } catch (error) {
        
      }
    }
  }

  async runPlaywright(
    url,
    options = {}
  ) {
    const defaultOptions =
      {
        ...config.playwright,
        ...options,
      };

    try {
      

      const context =
        await this.browser.newContext();
      const page =
        await context.newPage();

      await page.goto(
        url,
        {
          waitUntil:
            "networkidle",
        }
      );

      const performanceMetrics =
        await page.evaluate(
          () => {
            const navigation =
              performance.getEntriesByType(
                "navigation"
              )[0];
            const paint =
              performance.getEntriesByType(
                "paint"
              );
            const lcp =
              performance.getEntriesByType(
                "largest-contentful-paint"
              );

            return {
              domContentLoaded:
                navigation.domContentLoadedEventEnd ||
                0,
              loadComplete:
                navigation.loadEventEnd ||
                0,
              firstPaint:
                paint.find(
                  (
                    p
                  ) =>
                    p.name ===
                    "first-paint"
                )
                  ?.startTime ||
                0,
              firstContentfulPaint:
                paint.find(
                  (
                    p
                  ) =>
                    p.name ===
                    "first-contentful-paint"
                )
                  ?.startTime ||
                0,
              largestContentfulPaint:
                lcp[
                  lcp.length -
                    1
                ]
                  ?.startTime ||
                0,
              domInteractive:
                navigation.domInteractive ||
                0,
              domComplete:
                navigation.domComplete ||
                0,
              loadEventStart:
                navigation.loadEventStart ||
                0,
              loadEventEnd:
                navigation.loadEventEnd ||
                0,
              responseStart:
                navigation.responseStart ||
                0,
              requestStart:
                navigation.requestStart ||
                0,
            };
          }
        );

      const interactivityMetrics =
        await this.testInteractivity(
          page
        );

      const responsivenessMetrics =
        await this.testResponsiveness(
          page
        );

      await context.close();

      return {
        performanceMetrics,
        interactivityMetrics,
        responsivenessMetrics,
      };
    } catch (error) {
      (`Błąd podczas uruchamiania Playwright dla ${url}:`, error.message);
      throw error;
    }
  }

  async testInteractivity(
    page
  ) {
    try {
      const button =
        await page
          .locator(
            "button"
          )
          .first();
      if (
        (await button.count()) >
        0
      ) {
        const startTime =
          Date.now();
        await button.click();
        const clickTime =
          Date.now() -
          startTime;

        return {
          buttonClickTime:
            clickTime,
          hasInteractiveElements: true,
        };
      }

      return {
        buttonClickTime: 0,
        hasInteractiveElements: false,
      };
    } catch (error) {
      return {
        buttonClickTime: 0,
        hasInteractiveElements: false,
        error:
          error.message,
      };
    }
  }

  async testResponsiveness(
    page
  ) {
    try {
      const viewports =
        [
          {
            width: 1920,
            height: 1080,
          },
          {
            width: 1366,
            height: 768,
          },
          {
            width: 768,
            height: 1024,
          },
          {
            width: 375,
            height: 667,
          },
        ];

      const responsivenessResults =
        [];

      for (const viewport of viewports) {
        await page.setViewportSize(
          viewport
        );

        const isResponsive =
          await page.evaluate(
            () => {
              return (
                document.body &&
                document
                  .body
                  .offsetWidth >
                  0
              );
            }
          );

        responsivenessResults.push(
          {
            viewport: `${viewport.width}x${viewport.height}`,
            isResponsive,
            width:
              viewport.width,
            height:
              viewport.height,
          }
        );
      }

      await page.setViewportSize(
        config
          .playwright
          .viewport
      );

      return {
        viewports:
          responsivenessResults,
        responsiveScore:
          (responsivenessResults.filter(
            (r) =>
              r.isResponsive
          ).length /
            responsivenessResults.length) *
          100,
      };
    } catch (error) {
      return {
        viewports:
          [],
        responsiveScore: 0,
        error:
          error.message,
      };
    }
  }

  async testApplication(
    appKey,
    appConfig
  ) {
    

    const appResults =
      {
        tool: "playwright",
        application:
          appConfig.name,
        description:
          appConfig.description,
        timestamp:
          new Date().toISOString(),
        baseUrl:
          appConfig.url,
        pages: {},
        summary: {
          averagePerformance: 0,
          averageInteractivity: 0,
          averageResponsiveness: 0,
          totalPages: 0,
        },
      };

    const testPages =
      config
        .testPages[
        appKey
      ];
    let totalPerformance = 0;
    let totalInteractivity = 0;
    let totalResponsiveness = 0;
    let pageCount = 0;

    for (const page of testPages) {
      

      const pageUrl = `${appConfig.url}${page.path}`;
      const pageResults =
        {
          name: page.name,
          path: page.path,
          url: pageUrl,
          runs: [],
        };

      for (
        let run = 1;
        run <=
        config.test
          .runs;
        run++
      ) {
        

        try {
          const result =
            await this.runPlaywright(
              pageUrl
            );

          const perfScore =
            this.calculatePerformanceScore(
              result.performanceMetrics
            );

          const runResult =
            {
              run: run,
              performanceMetrics:
                result.performanceMetrics,
              interactivityMetrics:
                result.interactivityMetrics,
              responsivenessMetrics:
                result.responsivenessMetrics,
              performanceScore:
                perfScore,
            };

          pageResults.runs.push(
            runResult
          );

          totalPerformance +=
            perfScore;
          totalInteractivity +=
            result
              .interactivityMetrics
              .buttonClickTime ||
            0;
          totalResponsiveness +=
            result
              .responsivenessMetrics
              .responsiveScore ||
            0;
          pageCount++;
        } catch (error) {

          pageResults.runs.push(
            {
              run: run,
              error:
                error.message,
              performanceScore: 0,
            }
          );
        }
      }

      appResults.pages[
        page.name
      ] =
        pageResults;
    }

    if (
      pageCount > 0
    ) {
      appResults.summary.averagePerformance =
        totalPerformance /
        pageCount;
      appResults.summary.averageInteractivity =
        totalInteractivity /
        pageCount;
      appResults.summary.averageResponsiveness =
        totalResponsiveness /
        pageCount;
      appResults.summary.totalPages =
        pageCount;
    }

    return appResults;
  }

  calculatePerformanceScore(
    metrics
  ) {
    let score = 100;

    if (
      metrics.firstContentfulPaint >
      2000
    )
      score -= 20;
    else if (
      metrics.firstContentfulPaint >
      1500
    )
      score -= 10;

    if (
      metrics.largestContentfulPaint >
      4000
    )
      score -= 25;
    else if (
      metrics.largestContentfulPaint >
      2500
    )
      score -= 15;

    if (
      metrics.domContentLoaded >
      3000
    )
      score -= 15;
    else if (
      metrics.domContentLoaded >
      2000
    )
      score -= 8;

    if (
      metrics.loadComplete >
      5000
    )
      score -= 10;
    else if (
      metrics.loadComplete >
      3000
    )
      score -= 5;

    return Math.max(
      0,
      score
    );
  }

  async saveResults(
    appKey,
    results
  ) {
    const outputDir =
      config.output
        .jsonDir;
    await fs.ensureDir(
      outputDir
    );

    const filename = `${appKey}-playwright-${new Date()
      .toISOString()
      .replace(
        /[:.]/g,
        "-"
      )}.json`;
    const filepath =
      path.join(
        outputDir,
        filename
      );

    await fs.writeJson(
      filepath,
      results,
      { spaces: 2 }
    );
    
  }

  async runAllTests() {
    

    try {
      await this.launchBrowser();

      for (const [
        appKey,
        appConfig,
      ] of Object.entries(
        config.applications
      )) {
        try {
          const results =
            await this.testApplication(
              appKey,
              appConfig
            );
          await this.saveResults(
            appKey,
            results
          );

          
        } catch (error) {
        }
      }
    } finally {
      await this.closeBrowser();
    }
  }
}

if (
  require.main ===
  module
) {
  const runner =
    new PlaywrightRunner();
  runner
    .runAllTests()
    .catch(
      (error) => {
        process.exit(1);
      }
    );
}

module.exports =
  PlaywrightRunner;
