#!/usr/bin/env node

const {
  spawn,
} = require("child_process");
const path = require("path");
const fs = require("fs-extra");

class CompleteTestRunner {
  constructor() {
    this.lighthouseTests =
      [
        {
          name: "Next.js",
          script:
            "test-nextjs.js",
        },
        {
          name: "Angular",
          script:
            "test-angular.js",
        },
        {
          name: "Angular SSR",
          script:
            "test-angular-ssr.js",
        },
        {
          name: "React",
          script:
            "test-react.js",
        },
      ];

    this.playwrightTests =
      [
        {
          name: "Playwright (CSR/SSR)",
          script:
            "test-playwright.js",
        },
      ];
  }

  async runCommand(
    command,
    args = [],
    options = {}
  ) {
    return new Promise(
      (
        resolve,
        reject
      ) => {


        const child =
          spawn(
            command,
            args,
            {
              stdio:
                "inherit",
              ...options,
            }
          );

        child.on(
          "close",
          (
            code
          ) => {
            if (
              code ===
              0
            ) {

              resolve();
            } else {

              reject(
                new Error(
                  `Command failed with code ${code}`
                )
              );
            }
          }
        );

        child.on(
          "error",
          (
            error
          ) => {

            reject(
              error
            );
          }
        );
      }
    );
  }

  async startApplications() {

    try {
      await this.runCommand(
        "node",
        [
          "start-applications.js",
        ],
        {
          cwd: __dirname,
        }
      );
      await new Promise(
        (resolve) =>
          setTimeout(
            resolve,
            30000
          )
      );
    } catch (error) {

      throw error;
    }
  }

  async runLighthouseTests() {
   
    for (const test of this
      .lighthouseTests) {

      try {
        await this.runCommand(
          "node",
          [
            test.script,
          ],
          {
            cwd: __dirname,
          }
        );

      } catch (error) {

      }
    }
  }

  async runPlaywrightTests() {

    for (const test of this
      .playwrightTests) {
      

      try {
        await this.runCommand(
          "node",
          [
            test.script,
          ],
          {
            cwd: __dirname,
          }
        );

        
      } catch (error) {

      }
    }
  }

  async runLoadTests() {
    

    try {
      
      await this.runCommand(
        "npm",
        [
          "run",
          "artillery:all",
        ],
        {
          cwd: __dirname,
        }
      );

      
      await this.runCommand(
        "npm",
        [
          "run",
          "k6:all",
        ],
        {
          cwd: __dirname,
        }
      );

      
    } catch (error) {

    }
  }

  async runAllTests() {
    await this.runLighthouseTests();

    await this.runPlaywrightTests();

    await this.runLoadTests();
  }

  async generateReports() {
    

    try {
      await this.runCommand(
        "node",
        [
          "generate-report.js",
        ],
        {
          cwd: __dirname,
        }
      );

    } catch (error) {

    }
  }

  async generateCharts() {
    

    try {
      await this.runCommand(
        "python",
        [
          "generate_charts.py",
        ],
        {
          cwd: __dirname,
        }
      );

    } catch (error) {

    }
  }

  async analyzeBundleSize() {
    

    try {
      const BundleSizeCalculator = require("./calculate-bundle-size");
      const calculator =
        new BundleSizeCalculator();
      await calculator.runBundleAnalysis();

    } catch (error) {

    }
  }

  async generateBundleCharts() {


    try {

    } catch (error) {

    }
  }

  async runCompleteTest() {
   

    try {
      await this.checkPrerequisites();

      await this.runAllTests();

      await this.generateReports();

      await this.generateCharts();

      await this.analyzeBundleSize();

      await this.generateBundleCharts();

      
    } catch (error) {

      process.exit(
        1
      );
    }
  }

  async checkPrerequisites() {


    try {
      await this.runCommand(
        "node",
        [
          "check-prerequisites.js",
        ],
        {
          cwd: __dirname,
        }
      );
    
    } catch (error) {

      throw new Error(
        "Wymagania systemowe nie są spełnione"
      );
    }
  }
}

process.on(
  "SIGINT",
  () => {

    process.exit(0);
  }
);

process.on(
  "SIGTERM",
  () => {

    process.exit(0);
  }
);

if (
  require.main ===
  module
) {
  const runner =
    new CompleteTestRunner();
  runner
    .runCompleteTest()
    .catch(
      (error) => {
       
        process.exit(
          1
        );
      }
    );
}

module.exports =
  CompleteTestRunner;
