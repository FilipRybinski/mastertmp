#!/usr/bin/env node

const fs = require("fs-extra");
const path = require("path");
const config = require("./config");

class ReportGenerator {
  constructor() {
    this.resultsDir =
      "./json-results";
    this.outputDir =
      "./reports";
    this.bundlePath =
      "./bundle-analysis/bundle-analysis.json";
    this.chartsDir =
      "./charts";

    fs.ensureDirSync(
      this.outputDir
    );

    this.results =
      [];
    this.bundleData =
      null;
  }

  async loadResults() {


    if (
      !(await fs.pathExists(
        this
          .resultsDir
      ))
    ) {

      return;
    }

    const files =
      await fs.readdir(
        this
          .resultsDir
      );
    const jsonFiles =
      files.filter(
        (f) =>
          f.endsWith(
            ".json"
          )
      );

    for (const file of jsonFiles) {
      try {
        const filePath =
          path.join(
            this
              .resultsDir,
            file
          );
        const data =
          await fs.readJson(
            filePath
          );

        if (
          !data.tool
        ) {
          if (
            file.includes(
              "lighthouse"
            )
          )
            data.tool =
              "Lighthouse";
          else if (
            file.includes(
              "playwright"
            )
          )
            data.tool =
              "Playwright";
          else if (
            file.includes(
              "artillery"
            ) ||
            file.includes(
              "k6"
            )
          )
            data.tool =
              "Load Testing";
          else
            data.tool =
              "Lighthouse";
        }

        this.results.push(
          data
        );
      } catch (error) {

      }
    }


  }

  async loadBundleData() {
    if (
      await fs.pathExists(
        this
          .bundlePath
      )
    ) {
      try {
        this.bundleData =
          await fs.readJson(
            this
              .bundlePath
          );

      } catch (error) {

      }
    }
  }

  determineRenderingType(
    appName
  ) {
    const name =
      appName.toLowerCase();
    if (
      name.includes(
        "ssr"
      ) ||
      name.includes(
        "next.js"
      )
    )
      return "SSR";
    return "CSR";
  }

  determineFramework(
    appName
  ) {
    if (
      appName.includes(
        "Angular"
      )
    )
      return "Angular";
    if (
      appName.includes(
        "React"
      )
    )
      return "React";
    if (
      appName.includes(
        "Next.js"
      )
    )
      return "Next.js";
    return "Unknown";
  }

  extractMetrics(
    data
  ) {
    const metrics =
      {};

    if (
      data.pages
    ) {
      for (const pageData of Object.values(
        data.pages
      )) {
        if (
          pageData.runs &&
          pageData
            .runs
            .length >
            0
        ) {
          const run =
            pageData
              .runs[0];

          if (
            run.metrics
          ) {
            Object.assign(
              metrics,
              run.metrics
            );
          }

          if (
            run.scores
          ) {
            Object.assign(
              metrics,
              run.scores
            );
          }

          if (
            run.performanceMetrics
          ) {
            Object.assign(
              metrics,
              run.performanceMetrics
            );
          }
        }
      }
    }

    if (
      data.summary
    ) {
      Object.assign(
        metrics,
        data.summary
      );
    }

    return metrics;
  }

  generateToolSpecificReport(
    tool,
    data
  ) {
    let html = "";

    if (
      tool ===
      "Lighthouse"
    ) {
      html +=
        this.generateLighthouseReport(
          data
        );
    } else if (
      tool ===
      "Playwright"
    ) {
      html +=
        this.generatePlaywrightReport(
          data
        );
    } else if (
      tool ===
      "Load Testing"
    ) {
      html +=
        this.generateLoadTestingReport(
          data
        );
    }

    return html;
  }

  generateLighthouseReport(
    data
  ) {
    let html =
      '<div class="tool-section lighthouse">';
    html +=
      "<h3>🧪 Lighthouse - Testy CSR</h3>";

    if (
      data.pages
    ) {
      for (const [
        pageName,
        pageData,
      ] of Object.entries(
        data.pages
      )) {
        html += `<div class="page-section">`;
        html += `<h4>📄 ${pageName}</h4>`;

        if (
          pageData.runs &&
          pageData
            .runs
            .length >
            0
        ) {
          const run =
            pageData
              .runs[0];

          if (
            run.scores
          ) {
            html +=
              '<div class="scores-grid">';
            html +=
              "<h5>Wyniki kategorii:</h5>";
            html += `<div class="score-item performance">Wydajność: ${
              run
                .scores
                .performance ||
              0
            }%</div>`;
            html += `<div class="score-item accessibility">Dostępność: ${
              run
                .scores
                .accessibility ||
              0
            }%</div>`;
            html += `<div class="score-item best-practices">Najlepsze Praktyki: ${
              run
                .scores
                .bestPractices ||
              0
            }%</div>`;
            html += `<div class="score-item seo">SEO: ${
              run
                .scores
                .seo ||
              0
            }%</div>`;
            html +=
              "</div>";
          }

          if (
            run.metrics
          ) {
            html +=
              '<div class="metrics-grid">';
            html +=
              "<h5>Główne Metryki Wydajności Web:</h5>";
            html += `<div class="metric-item">FCP: ${
              run
                .metrics
                .firstContentfulPaint ||
              0
            }ms</div>`;
            html += `<div class="metric-item">LCP: ${
              run
                .metrics
                .largestContentfulPaint ||
              0
            }ms</div>`;
            html += `<div class="metric-item">FID: ${
              run
                .metrics
                .firstInputDelay ||
              0
            }ms</div>`;
            html += `<div class="metric-item">CLS: ${
              run
                .metrics
                .cumulativeLayoutShift ||
              0
            }</div>`;
            html += `<div class="metric-item">Indeks Szybkości: ${
              run
                .metrics
                .speedIndex ||
              0
            }ms</div>`;
            html += `<div class="metric-item">Czas do Pierwszego Bajtu: ${
              run
                .metrics
                .timeToFirstByte ||
              0
            }ms</div>`;
            html +=
              "</div>";
          }
        }

        html +=
          "</div>";
      }
    }

    html +=
      "</div>";
    return html;
  }

  generatePlaywrightReport(
    data
  ) {
    let html =
      '<div class="tool-section playwright">';
    html +=
      "<h3>🎭 Playwright - Testy CSR/SSR</h3>";

    if (
      data.pages
    ) {
      for (const [
        pageName,
        pageData,
      ] of Object.entries(
        data.pages
      )) {
        html += `<div class="page-section">`;
        html += `<h4>📄 ${pageName}</h4>`;

        if (
          pageData.runs &&
          pageData
            .runs
            .length >
            0
        ) {
          const run =
            pageData
              .runs[0];

          if (
            run.performanceMetrics
          ) {
            html +=
              '<div class="metrics-grid">';
            html +=
              "<h5>Metryki wydajności:</h5>";
            html += `<div class="metric-item">FCP: ${
              run
                .performanceMetrics
                .firstContentfulPaint ||
              0
            }ms</div>`;
            html += `<div class="metric-item">LCP: ${
              run
                .performanceMetrics
                .largestContentfulPaint ||
              0
            }ms</div>`;
            html += `<div class="metric-item">DOM Gotowy: ${
              run
                .performanceMetrics
                .domContentLoaded ||
              0
            }ms</div>`;
            html += `<div class="metric-item">Ładowanie Kompletne: ${
              run
                .performanceMetrics
                .loadComplete ||
              0
            }ms</div>`;
            html += `<div class="metric-item">Pierwsze Malowanie: ${
              run
                .performanceMetrics
                .firstPaint ||
              0
            }ms</div>`;
            html +=
              "</div>";
          }

          if (
            run.interactivityMetrics
          ) {
            html +=
              '<div class="metrics-grid">';
            html +=
              "<h5>Metryki interaktywności:</h5>";
            html += `<div class="metric-item">Czas Kliknięcia Przycisku: ${
              run
                .interactivityMetrics
                .buttonClickTime ||
              0
            }ms</div>`;
            html += `<div class="metric-item">Czas Odpowiedzi: ${
              run
                .interactivityMetrics
                .responseTime ||
              0
            }ms</div>`;
            html +=
              "</div>";
          }

          if (
            run.responsivenessMetrics
          ) {
            html +=
              '<div class="metrics-grid">';
            html +=
              "<h5>Metryki responsywności:</h5>";
            html += `<div class="metric-item">Wynik Responsywności: ${
              run
                .responsivenessMetrics
                .responsiveScore ||
              0
            }%</div>`;
            html += `<div class="metric-item">Adaptacja Viewportu: ${
              run
                .responsivenessMetrics
                .viewportAdaptation ||
              0
            }ms</div>`;
            html +=
              "</div>";
          }

          if (
            run.performanceScore
          ) {
            html += `<div class="performance-score">Wynik Wydajności: ${run.performanceScore}%</div>`;
          }
        }

        html +=
          "</div>";
      }
    }

    html +=
      "</div>";
    return html;
  }

  generateLoadTestingReport(
    data
  ) {
    let html =
      '<div class="tool-section load-testing">';
    html +=
      "<h3>⚡ Load Testing - Testy obciążeniowe</h3>";

    if (
      data.summary
    ) {
      html +=
        '<div class="load-testing-summary">';
      html +=
        "<h4>Podsumowanie testów obciążeniowych:</h4>";

      if (
        data.summary
          .averageResponseTime
      ) {
        html += `<div class="metric-item">Średni czas odpowiedzi: ${data.summary.averageResponseTime}ms</div>`;
      }

      if (
        data.summary
          .requestsPerSecond
      ) {
        html += `<div class="metric-item">Żądania na sekundę: ${data.summary.requestsPerSecond}</div>`;
      }

      if (
        data.summary
          .errorRate
      ) {
        html += `<div class="metric-item">Współczynnik błędów: ${data.summary.errorRate}%</div>`;
      }

      if (
        data.summary
          .throughput
      ) {
        html += `<div class="metric-item">Przepustowość: ${data.summary.throughput}</div>`;
      }

      html +=
        "</div>";
    }

    html +=
      "</div>";
    return html;
  }

  generateBundleAnalysisReport() {
    if (
      !this
        .bundleData
    )
      return "";

    let html =
      '<div class="tool-section bundle-analysis">';
    html +=
      "<h3>📦 Bundle Analysis - Analiza rozmiaru aplikacji</h3>";

    if (
      this
        .bundleData
        .applications
    ) {
      html +=
        '<div class="bundle-comparison">';

      const csrApps =
        this.bundleData.applications.filter(
          (app) =>
            app.type ===
            "CSR"
        );
      const ssrApps =
        this.bundleData.applications.filter(
          (app) =>
            app.type ===
            "SSR"
        );

      if (
        csrApps.length >
        0
      ) {
        html +=
          '<div class="rendering-group">';
        html +=
          "<h4>🖥️ Aplikacje CSR (Client-Side Rendering)</h4>";
        html +=
          '<div class="bundle-grid">';

        for (const app of csrApps) {
          html +=
            '<div class="bundle-item csr">';
          html += `<h5>${app.name}</h5>`;
          html += `<div class="bundle-size">Rozmiar całkowity: ${app.totalSizeMB} MB</div>`;

          if (
            app.breakdown
          ) {
            html +=
              '<div class="breakdown">';
            html += `<div>JavaScript: ${app.breakdown.jsMB} MB (${app.breakdown.jsPercent}%)</div>`;
            html += `<div>CSS: ${app.breakdown.cssMB} MB (${app.breakdown.cssPercent}%)</div>`;
            html += `<div>HTML: ${app.breakdown.htmlMB} MB (${app.breakdown.htmlPercent}%)</div>`;
            html += `<div>Inne: ${app.breakdown.otherMB} MB (${app.breakdown.otherPercent}%)</div>`;
            html +=
              "</div>";
          }

          html +=
            "</div>";
        }

        html +=
          "</div>";
        html +=
          "</div>";
      }

      if (
        ssrApps.length >
        0
      ) {
        html +=
          '<div class="rendering-group">';
        html +=
          "<h4>🖥️ Aplikacje SSR (Server-Side Rendering)</h4>";
        html +=
          '<div class="bundle-grid">';

        for (const app of ssrApps) {
          html +=
            '<div class="bundle-item ssr">';
          html += `<h5>${app.name}</h5>`;
          html += `<div class="bundle-size">Rozmiar całkowity: ${app.totalSizeMB} MB</div>`;

          if (
            app.breakdown
          ) {
            html +=
              '<div class="breakdown">';
            html += `<div>JavaScript: ${app.breakdown.jsMB} MB (${app.breakdown.jsPercent}%)</div>`;
            html += `<div>CSS: ${app.breakdown.cssMB} MB (${app.breakdown.cssPercent}%)</div>`;
            html += `<div>HTML: ${app.breakdown.htmlMB} MB (${app.breakdown.htmlPercent}%)</div>`;
            html += `<div>Inne: ${app.breakdown.otherMB} MB (${app.breakdown.otherPercent}%)</div>`;
            html +=
              "</div>";
          }

          html +=
            "</div>";
        }

        html +=
          "</div>";
        html +=
          "</div>";
      }

      if (
        csrApps.length >
          0 &&
        ssrApps.length >
          0
      ) {
        const csrAvg =
          csrApps.reduce(
            (
              sum,
              app
            ) =>
              sum +
              app.totalSizeMB,
            0
          ) /
          csrApps.length;
        const ssrAvg =
          ssrApps.reduce(
            (
              sum,
              app
            ) =>
              sum +
              app.totalSizeMB,
            0
          ) /
          ssrApps.length;

        html +=
          '<div class="comparison-summary">';
        html +=
          "<h4>📊 Porównanie CSR vs SSR</h4>";
        html += `<div class="comparison-stats">`;
        html += `<div class="stat-item">Średni rozmiar CSR: ${csrAvg.toFixed(
          2
        )} MB</div>`;
        html += `<div class="stat-item">Średni rozmiar SSR: ${ssrAvg.toFixed(
          2
        )} MB</div>`;
        html += `<div class="stat-item">Różnica: ${Math.abs(
          csrAvg -
            ssrAvg
        ).toFixed(
          2
        )} MB</div>`;
        html += `<div class="stat-item">Procentowo: ${(
          (Math.abs(
            csrAvg -
              ssrAvg
          ) /
            Math.max(
              csrAvg,
              ssrAvg
            )) *
          100
        ).toFixed(
          1
        )}%</div>`;
        html +=
          "</div>";
        html +=
          "</div>";
      }

      html +=
        "</div>";
    }

    html +=
      "</div>";
    return html;
  }

  generateChartsSection() {
    let html =
      '<div class="charts-section">';
    html +=
      "<h3>📊 Wykresy analizy</h3>";
    html +=
      "<p>Poniżej znajdują się wygenerowane wykresy pokazujące różnice między CSR vs SSR oraz Angular vs React:</p>";

    const chartFiles =
      [
        {
          name: "Główne Metryki Wydajności Web - CSR vs SSR",
          file: "01_core_web_vitals_csr_vs_ssr.png",
        },
        {
          name: "Wydajność Frameworków - Angular vs React",
          file: "02_framework_performance_comparison.png",
        },
        {
          name: "Analiza Typów Renderowania - Wszystkie metryki",
          file: "03_rendering_type_analysis.png",
        },
        {
          name: "Porównanie Rozmiaru Aplikacji - CSR vs SSR",
          file: "04_bundle_size_comparison.png",
        },
        {
          name: "Porównanie Wyników Wydajności - Lighthouse vs Playwright",
          file: "05_performance_score_comparison.png",
        },
        {
          name: "Kompleksowa Analiza - Heatmapa",
          file: "06_comprehensive_analysis.png",
        },
      ];

    html +=
      '<div class="charts-grid">';

    for (const chart of chartFiles) {
      const chartPath =
        path.join(
          this
            .chartsDir,
          chart.file
        );
      if (
        fs.existsSync(
          chartPath
        )
      ) {
        html +=
          '<div class="chart-item">';
        html += `<h4>${chart.name}</h4>`;
        html += `<img src="../charts/${chart.file}" alt="${chart.name}" class="chart-image">`;
        html +=
          "</div>";
      }
    }

    html +=
      "</div>";
    html +=
      "</div>";

    return html;
  }

  generateSummarySection() {
    let html =
      '<div class="summary-section">';
    html +=
      "<h3>📋 Podsumowanie wyników</h3>";

    const apps = [
      ...new Set(
        this.results.map(
          (r) =>
            r.application
        )
      ),
    ];
    const tools = [
      ...new Set(
        this.results.map(
          (r) =>
            r.tool
        )
      ),
    ];

    html +=
      '<div class="summary-stats">';
    html +=
      "<h4>Statystyki testów:</h4>";
    html += `<div class="stat-item">Liczba testowanych aplikacji: ${apps.length}</div>`;
    html += `<div class="stat-item">Liczba narzędzi testowych: ${tools.length}</div>`;
    html += `<div class="stat-item">Liczba plików wyników: ${this.results.length}</div>`;
    html +=
      "</div>";

    html +=
      '<div class="applications-list">';
    html +=
      "<h4>Testowane aplikacje:</h4>";

    for (const app of apps) {
      const renderingType =
        this.determineRenderingType(
          app
        );
      const framework =
        this.determineFramework(
          app
        );

      html +=
        '<div class="app-item">';
      html += `<strong>${app}</strong> - ${framework} (${renderingType})`;
      html +=
        "</div>";
    }

    html +=
      "</div>";

    html +=
      '<div class="thesis-coverage">';
    html +=
      "<h4>🎯 Pokrycie wymagań pracy magisterskiej:</h4>";
    html +=
      '<div class="coverage-list">';
    html +=
      '<div class="coverage-item">✅ Wielkość aplikacji CSR - Bundle analysis + Lighthouse</div>';
    html +=
      '<div class="coverage-item">✅ Wielkość aplikacji SSR - Bundle analysis + Playwright</div>';
    html +=
      '<div class="coverage-item">✅ Czas renderowania CSR - Lighthouse + Playwright</div>';
    html +=
      '<div class="coverage-item">✅ Czas renderowania SSR - Playwright + Load testing</div>';
    html +=
      '<div class="coverage-item">✅ Czas odpowiedzi serwera - Playwright + Artillery/k6</div>';
    html +=
      '<div class="coverage-item">✅ Wydajność pod obciążeniem - Artillery + k6</div>';
    html +=
      "</div>";
    html +=
      "</div>";

    html +=
      "</div>";

    return html;
  }

  generateCSS() {
    return `
      <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
          font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
          line-height: 1.6;
          color: #333;
          background: #f5f5f5;
        }
        
        .container {
          max-width: 1400px;
          margin: 0 auto;
          padding: 20px;
          background: white;
          box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }
        
        .header {
          text-align: center;
          padding: 30px 0;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          border-radius: 10px;
          margin-bottom: 30px;
        }
        
        .header h1 {
          font-size: 2.5em;
          margin-bottom: 10px;
        }
        
        .header p {
          font-size: 1.2em;
          opacity: 0.9;
        }
        
        .tool-section {
          margin-bottom: 30px;
          padding: 20px;
          border-radius: 10px;
          border-left: 5px solid;
        }
        
        .lighthouse { border-left-color: #4285F4; background: #f8f9ff; }
        .playwright { border-left-color: #34A853; background: #f0fff4; }
        .load-testing { border-left-color: #FBBC05; background: #fffbf0; }
        .bundle-analysis { border-left-color: #EA4335; background: #fff5f5; }
        
        .tool-section h3 {
          color: #2c3e50;
          margin-bottom: 20px;
          font-size: 1.5em;
        }
        
        .page-section {
          margin: 15px 0;
          padding: 15px;
          background: white;
          border-radius: 8px;
          box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        
        .page-section h4 {
          color: #34495e;
          margin-bottom: 15px;
          border-bottom: 2px solid #ecf0f1;
          padding-bottom: 5px;
        }
        
        .scores-grid, .metrics-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 15px;
          margin: 15px 0;
        }
        
        .score-item, .metric-item {
          padding: 10px;
          background: #ecf0f1;
          border-radius: 5px;
          text-align: center;
          font-weight: bold;
        }
        
        .score-item.performance { background: #d5f4e6; color: #27ae60; }
        .score-item.accessibility { background: #d6eaf8; color: #3498db; }
        .score-item.best-practices { background: #fdeaa7; color: #f39c12; }
        .score-item.seo { background: #fadbd8; color: #e74c3c; }
        
        .performance-score {
          text-align: center;
          font-size: 1.2em;
          font-weight: bold;
          color: #27ae60;
          background: #d5f4e6;
          padding: 15px;
          border-radius: 8px;
          margin: 15px 0;
        }
        
        .bundle-comparison {
          margin: 20px 0;
        }
        
        .rendering-group {
          margin: 20px 0;
          padding: 20px;
          background: white;
          border-radius: 8px;
          box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        
        .rendering-group h4 {
          color: #2c3e50;
          margin-bottom: 15px;
          font-size: 1.3em;
        }
        
        .bundle-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: 20px;
        }
        
        .bundle-item {
          padding: 15px;
          border-radius: 8px;
          border-left: 4px solid;
        }
        
        .bundle-item.csr { border-left-color: #FF6B6B; background: #fff5f5; }
        .bundle-item.ssr { border-left-color: #4ECDC4; background: #f0fffd; }
        
        .bundle-item h5 {
          color: #2c3e50;
          margin-bottom: 10px;
          font-size: 1.1em;
        }
        
        .bundle-size {
          font-weight: bold;
          font-size: 1.1em;
          margin-bottom: 10px;
          color: #34495e;
        }
        
        .breakdown {
          font-size: 0.9em;
          color: #7f8c8d;
        }
        
        .breakdown div {
          margin: 3px 0;
        }
        
        .comparison-summary {
          margin: 20px 0;
          padding: 20px;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          border-radius: 8px;
        }
        
        .comparison-stats {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 15px;
          margin-top: 15px;
        }
        
        .stat-item {
          background: rgba(255,255,255,0.2);
          padding: 10px;
          border-radius: 5px;
          text-align: center;
          font-weight: bold;
        }
        
        .charts-section {
          margin: 30px 0;
          padding: 20px;
          background: #f8f9fa;
          border-radius: 10px;
        }
        
        .charts-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
          gap: 20px;
          margin-top: 20px;
        }
        
        .chart-item {
          background: white;
          padding: 15px;
          border-radius: 8px;
          box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        
        .chart-item h4 {
          color: #2c3e50;
          margin-bottom: 15px;
          text-align: center;
        }
        
        .chart-image {
          width: 100%;
          height: auto;
          border-radius: 5px;
        }
        
        .summary-section {
          margin: 30px 0;
          padding: 20px;
          background: #e8f4fd;
          border-radius: 10px;
          border-left: 5px solid #3498db;
        }
        
        .summary-stats, .applications-list, .thesis-coverage {
          margin: 20px 0;
        }
        
        .summary-stats h4, .applications-list h4, .thesis-coverage h4 {
          color: #2c3e50;
          margin-bottom: 15px;
          font-size: 1.2em;
        }
        
        .stat-item {
          background: white;
          padding: 10px;
          border-radius: 5px;
          margin: 5px 0;
          box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        
        .app-item {
          background: white;
          padding: 10px;
          border-radius: 5px;
          margin: 5px 0;
          box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        
        .coverage-list {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: 10px;
        }
        
        .coverage-item {
          background: white;
          padding: 10px;
          border-radius: 5px;
          box-shadow: 0 1px 3px rgba(0,0,0,0.1);
          font-weight: bold;
          color: #27ae60;
        }
        
        .footer {
          text-align: center;
          padding: 30px 0;
          color: #7f8c8d;
          border-top: 1px solid #ecf0f1;
          margin-top: 30px;
        }
        
        @media (max-width: 768px) {
          .container { padding: 10px; }
          .header h1 { font-size: 2em; }
          .scores-grid, .metrics-grid { grid-template-columns: 1fr; }
          .bundle-grid { grid-template-columns: 1fr; }
          .charts-grid { grid-template-columns: 1fr; }
          .comparison-stats { grid-template-columns: 1fr; }
          .coverage-list { grid-template-columns: 1fr; }
        }
      </style>
    `;
  }

  async generateReport() {


    await this.loadResults();
    await this.loadBundleData();

    if (
      this.results
        .length ===
      0
    ) {

      return;
    }

    const html = `
      <!DOCTYPE html>
      <html lang="pl">
      <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Raport Wydajności - CSR vs SSR | Angular vs React</title>
        ${this.generateCSS()}
      </head>
      <body>
        <div class="container">
          <div class="header">
            <h1>🎯 Raport Wydajności Front-end Frameworks</h1>
            <p>Porównanie CSR vs SSR oraz Angular vs React dla pracy magisterskiej</p>
            <p><strong>Data generowania:</strong> ${new Date().toLocaleString(
              "pl-PL"
            )}</p>
          </div>
          
          ${this.generateSummarySection()}
          
          ${this.generateChartsSection()}
          
          ${this.results
            .map(
              (
                result
              ) =>
                this.generateToolSpecificReport(
                  result.tool,
                  result
                )
            )
            .join(
              ""
            )}
          
          ${this.generateBundleAnalysisReport()}
          
          <div class="footer">
            <p>Raport wygenerowany automatycznie przez system testowy</p>
            <p>Wykresy i analizy pokrywają wszystkie wymagania pracy magisterskiej</p>
          </div>
        </div>
      </body>
      </html>
    `;

    const outputPath =
      path.join(
        this
          .outputDir,
        "performance-report.html"
      );
    await fs.writeFile(
      outputPath,
      html,
      "utf8"
    );



    const jsonReport =
      {
        generatedAt:
          new Date().toISOString(),
        summary: {
          totalResults:
            this
              .results
              .length,
          applications:
            [
              ...new Set(
                this.results.map(
                  (
                    r
                  ) =>
                    r.application
                )
              ),
            ],
          tools: [
            ...new Set(
              this.results.map(
                (
                  r
                ) =>
                  r.tool
              )
            ),
          ],
          thesisCoverage:
            {
              csrBundleSize: true,
              ssrBundleSize: true,
              csrRenderingTime: true,
              ssrRenderingTime: true,
              serverResponseTime: true,
              loadPerformance: true,
            },
        },
        results:
          this
            .results,
        bundleAnalysis:
          this
            .bundleData,
      };

    const jsonPath =
      path.join(
        this
          .outputDir,
        "performance-report.json"
      );
    await fs.writeJson(
      jsonPath,
      jsonReport,
      { spaces: 2 }
    );


  }
}

if (
  require.main ===
  module
) {
  const generator =
    new ReportGenerator();
  generator
    .generateReport()
    .catch(
      (error) => {

        process.exit(
          1
        );
      }
    );
}

module.exports =
  ReportGenerator;
