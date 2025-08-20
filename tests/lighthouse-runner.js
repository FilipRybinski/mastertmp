const chromeLauncher = require('chrome-launcher');
const fs = require('fs-extra');
const path = require('path');
const config = require('./config');

const lighthouseModule = require('lighthouse');
const lighthouse = lighthouseModule.default || lighthouseModule;

class LighthouseRunner {
  constructor() {
    this.results = {};
    this.chrome = null;
  }

  async launchChrome() {
    console.log('🚀 Uruchamianie Chrome...');
    this.chrome = await chromeLauncher.launch({
      chromeFlags: [
        '--headless',
        '--disable-gpu',
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--disable-web-security',
        '--disable-features=VizDisplayCompositor'
      ]
    });
    console.log(`✅ Chrome uruchomiony na porcie ${this.chrome.port}`);
  }

  async closeChrome() {
    if (this.chrome) {
      try {
        await this.chrome.kill();
        console.log('🔒 Chrome zamknięty');
      } catch (error) {
        console.log('⚠️ Chrome już zamknięty lub brak uprawnień');
      }
    }
  }

  async runLighthouse(url, options = {}) {
    const defaultOptions = {
      port: this.chrome.port,
      output: 'json',
      logLevel: 'info',
      ...config.lighthouse,
      ...options
    };

    try {
      console.log(`📊 Uruchamianie Lighthouse dla: ${url}`);
      
      if (typeof lighthouse !== 'function') {
        throw new Error('Lighthouse nie jest funkcją. Dostępne właściwości: ' + Object.keys(lighthouse));
      }
      
      const results = await lighthouse(url, defaultOptions);
      return results.lhr;
    } catch (error) {
      console.error(`❌ Błąd podczas uruchamiania Lighthouse dla ${url}:`, error.message);
      throw error;
    }
  }

  async testApplication(appKey, appConfig) {
    console.log(`\n🎯 Testowanie ${appConfig.name}...`);
    
    const appResults = {
      tool: 'lighthouse',
      application: appConfig.name,
      description: appConfig.description,
      timestamp: new Date().toISOString(),
      baseUrl: appConfig.url,
      pages: {},
      summary: {
        averagePerformance: 0,
        averageAccessibility: 0,
        averageBestPractices: 0,
        averageSEO: 0,
        totalPages: 0
      }
    };

    const testPages = config.testPages[appKey];
    let totalPerformance = 0;
    let totalAccessibility = 0;
    let totalBestPractices = 0;
    let totalSEO = 0;
    let pageCount = 0;

    for (const page of testPages) {
      console.log(`  📄 Testowanie strony: ${page.name} (${page.path})`);
      
      const pageUrl = `${appConfig.url}${page.path}`;
      const pageResults = {
        name: page.name,
        path: page.path,
        url: pageUrl,
        runs: []
      };

      for (let run = 1; run <= config.test.runs; run++) {
        console.log(`    🔄 Przebieg ${run}/${config.test.runs}`);
        
        try {
          const lighthouseResult = await this.runLighthouse(pageUrl);
          
          // Ekstrakcja metryk Core Web Vitals
          const metrics = {
            firstContentfulPaint: lighthouseResult.audits['first-contentful-paint']?.numericValue || 0,
            largestContentfulPaint: lighthouseResult.audits['largest-contentful-paint']?.numericValue || 0,
            firstInputDelay: lighthouseResult.audits['max-potential-fid']?.numericValue || 0,
            cumulativeLayoutShift: lighthouseResult.audits['cumulative-layout-shift']?.numericValue || 0,
            speedIndex: lighthouseResult.audits['speed-index']?.numericValue || 0,
            totalBlockingTime: lighthouseResult.audits['total-blocking-time']?.numericValue || 0,
            timeToFirstByte: lighthouseResult.audits['server-response-time']?.numericValue || 0,
            interactive: lighthouseResult.audits['interactive']?.numericValue || 0
          };

          // Ekstrakcja wyników kategorii
          const scores = {
            performance: Math.round(lighthouseResult.categories.performance.score * 100),
            accessibility: Math.round(lighthouseResult.categories.accessibility.score * 100),
            bestPractices: Math.round(lighthouseResult.categories['best-practices'].score * 100),
            seo: Math.round(lighthouseResult.categories.seo.score * 100)
          };

          const runResult = {
            run: run,
            metrics: metrics,
            scores: scores,
            timestamp: new Date().toISOString()
          };
          
          pageResults.runs.push(runResult);
          
          totalPerformance += scores.performance;
          totalAccessibility += scores.accessibility;
          totalBestPractices += scores.bestPractices;
          totalSEO += scores.seo;
          pageCount++;
          
        } catch (error) {
          console.error(`      ❌ Błąd w przebiegu ${run}:`, error.message);
          
          // Dodaj pusty wynik dla tego przebiegu
          pageResults.runs.push({
            run: run,
            error: error.message,
            timestamp: new Date().toISOString()
          });
        }
      }
      
      appResults.pages[page.name] = pageResults;
    }
    
    // Oblicz średnie
    if (pageCount > 0) {
      appResults.summary.averagePerformance = totalPerformance / pageCount;
      appResults.summary.averageAccessibility = totalAccessibility / pageCount;
      appResults.summary.averageBestPractices = totalBestPractices / pageCount;
      appResults.summary.averageSEO = totalSEO / pageCount;
      appResults.summary.totalPages = pageCount;
    }
    
    return appResults;
  }

  async saveResults(appKey, results) {
    const outputDir = config.output.jsonDir;
    await fs.ensureDir(outputDir);
    
    const filename = `${appKey}-lighthouse-${new Date().toISOString().replace(/[:.]/g, '-')}.json`;
    const filepath = path.join(outputDir, filename);
    
    await fs.writeJson(filepath, results, { spaces: 2 });
    console.log(`💾 Zapisano wyniki do: ${filepath}`);
  }

  async runAllTests() {
    console.log('🧪 Uruchamianie testów Lighthouse dla wszystkich aplikacji...');
    console.log('==========================================================');
    
    try {
      await this.launchChrome();
      
      for (const [appKey, appConfig] of Object.entries(config.applications)) {
        try {
          const results = await this.testApplication(appKey, appConfig);
          await this.saveResults(appKey, results);
          
          console.log(`\n✅ Testowanie ${appConfig.name} zakończone`);
          console.log(`   Średni wynik Performance: ${results.summary.averagePerformance.toFixed(1)}%`);
          console.log(`   Średni wynik Accessibility: ${results.summary.averageAccessibility.toFixed(1)}%`);
          console.log(`   Średni wynik Best Practices: ${results.summary.averageBestPractices.toFixed(1)}%`);
          console.log(`   Średni wynik SEO: ${results.summary.averageSEO.toFixed(1)}%`);
          
        } catch (error) {
          console.error(`❌ Błąd podczas testowania ${appConfig.name}:`, error.message);
        }
      }
      
    } finally {
      await this.closeChrome();
    }
  }
}

// Uruchomienie
if (require.main === module) {
  const runner = new LighthouseRunner();
  runner.runAllTests().catch(error => {
    console.error('❌ Błąd podczas testów Lighthouse:', error.message);
    process.exit(1);
  });
}

module.exports = LighthouseRunner; 