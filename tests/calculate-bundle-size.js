#!/usr/bin/env node

const fs = require("fs-extra");
const path = require("path");
const config = require("./config");

class BundleSizeCalculator {
  constructor() {
    this.applications =
      [
        {
          name: "Next.js",
          path: "../nextjs/.next",
          type: "SSR",
          buildCommand:
            "npm run build",
          cwd: "../nextjs",
        },
        {
          name: "React",
          path: "../react/dist",
          type: "CSR",
          buildCommand:
            "npm run build",
          cwd: "../react",
        },
        {
          name: "Angular",
          path: "../angular/dist",
          type: "CSR",
          buildCommand:
            "ng build",
          cwd: "../angular",
        },
        {
          name: "Angular SSR",
          path: "../angular-ssr/dist",
          type: "SSR",
          buildCommand:
            "ng build",
          cwd: "../angular-ssr",
        },
      ];

    this.outputDir =
      "./bundle-analysis";
    this.results =
      {};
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
        const {
          spawn,
        } = require("child_process");
        const child =
          spawn(
            command,
            args,
            {
              stdio:
                "pipe",
              shell: true,
              ...options,
            }
          );

        let stdout =
          "";
        let stderr =
          "";

        child.stdout.on(
          "data",
          (
            data
          ) => {
            stdout +=
              data.toString();
          }
        );

        child.stderr.on(
          "data",
          (
            data
          ) => {
            stderr +=
              data.toString();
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
              resolve(
                stdout
              );
            } else {
              reject(
                new Error(
                  `Komenda nie powiodła się z kodem ${code}: ${stderr}`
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

  async buildApplication(
    app
  ) {


    try {
      await this.runCommand(
        app.buildCommand,
        [],
        {
          cwd: app.cwd,
        }
      );

      return true;
    } catch (error) {
     
      return false;
    }
  }

  async calculateDirectorySize(
    dirPath
  ) {
    if (
      !(await fs.pathExists(
        dirPath
      ))
    ) {
      return 0;
    }

    let totalSize = 0;
    const files =
      await fs.readdir(
        dirPath
      );

    for (const file of files) {
      const filePath =
        path.join(
          dirPath,
          file
        );
      const stats =
        await fs.stat(
          filePath
        );

      if (
        stats.isDirectory()
      ) {
        totalSize +=
          await this.calculateDirectorySize(
            filePath
          );
      } else {
        totalSize +=
          stats.size;
      }
    }

    return totalSize;
  }

  async analyzeBundle(
    app
  ) {


    const appPath =
      path.join(
        __dirname,
        app.path
      );

    if (
      !(await fs.pathExists(
        appPath
      ))
    ) {

      const buildSuccess =
        await this.buildApplication(
          app
        );
      if (
        !buildSuccess
      ) {
        return null;
      }
    }

    const totalSize =
      await this.calculateDirectorySize(
        appPath
      );
    const totalSizeMB =
      totalSize /
      (1024 * 1024);

    const jsFiles =
      await this.findFilesByExtension(
        appPath,
        ".js"
      );
    const jsSize =
      jsFiles.reduce(
        (
          sum,
          file
        ) =>
          sum +
          file.size,
        0
      );
    const jsSizeMB =
      jsSize /
      (1024 * 1024);

    const cssFiles =
      await this.findFilesByExtension(
        appPath,
        ".css"
      );
    const cssSize =
      cssFiles.reduce(
        (
          sum,
          file
        ) =>
          sum +
          file.size,
        0
      );
    const cssSizeMB =
      cssSize /
      (1024 * 1024);

    const htmlFiles =
      await this.findFilesByExtension(
        appPath,
        ".html"
      );
    const htmlSize =
      htmlFiles.reduce(
        (
          sum,
          file
        ) =>
          sum +
          file.size,
        0
      );
    const htmlSizeMB =
      htmlSize /
      (1024 * 1024);

    const otherSize =
      totalSize -
      jsSize -
      cssSize -
      htmlSize;
    const otherSizeMB =
      otherSize /
      (1024 * 1024);

    const analysis =
      {
        name: app.name,
        type: app.type,
        totalSize:
          totalSize,
        totalSizeMB:
          totalSizeMB,
        breakdown: {
          javascript:
            {
              size: jsSize,
              sizeMB:
                jsSizeMB,
              percentage:
                (jsSize /
                  totalSize) *
                100,
            },
          css: {
            size: cssSize,
            sizeMB:
              cssSizeMB,
            percentage:
              (cssSize /
                totalSize) *
              100,
          },
          html: {
            size: htmlSize,
            sizeMB:
              htmlSizeMB,
            percentage:
              (htmlSize /
                totalSize) *
              100,
          },
          other: {
            size: otherSize,
            sizeMB:
              otherSizeMB,
            percentage:
              (otherSize /
                totalSize) *
              100,
          },
        },
        files: {
          js: jsFiles.length,
          css: cssFiles.length,
          html: htmlFiles.length,
          total:
            jsFiles.length +
            cssFiles.length +
            htmlFiles.length,
        },
        timestamp:
          new Date().toISOString(),
      };

    return analysis;
  }

  async findFilesByExtension(
    dirPath,
    extension
  ) {
    const files =
      [];

    async function scanDirectory(
      currentPath
    ) {
      if (
        !(await fs.pathExists(
          currentPath
        ))
      )
        return;

      const items =
        await fs.readdir(
          currentPath
        );

      for (const item of items) {
        const itemPath =
          path.join(
            currentPath,
            item
          );
        const stats =
          await fs.stat(
            itemPath
          );

        if (
          stats.isDirectory()
        ) {
          await scanDirectory(
            itemPath
          );
        } else if (
          item.endsWith(
            extension
          )
        ) {
          files.push(
            {
              name: item,
              path: itemPath,
              size: stats.size,
              sizeMB:
                stats.size /
                (1024 *
                  1024),
            }
          );
        }
      }
    }

    await scanDirectory(
      dirPath
    );
    return files;
  }

  async runBundleAnalysis() {



    await fs.ensureDir(
      this.outputDir
    );

    const analyses =
      [];

    for (const app of this
      .applications) {
      try {
        const analysis =
          await this.analyzeBundle(
            app
          );
        if (
          analysis
        ) {
          analyses.push(
            analysis
          );
          this.results[
            app.name
          ] =
            analysis;
        }
      } catch (error) {

      }
    }

    const outputPath =
      path.join(
        this
          .outputDir,
        "bundle-analysis.json"
      );
    await fs.writeJson(
      outputPath,
      {
        applications:
          analyses,
        summary:
          this.generateSummary(
            analyses
          ),
        timestamp:
          new Date().toISOString(),
      },
      { spaces: 2 }
    );



    this.displaySummary(
      analyses
    );

    return analyses;
  }

  generateSummary(
    analyses
  ) {
    const csrApps =
      analyses.filter(
        (app) =>
          app.type ===
          "CSR"
      );
    const ssrApps =
      analyses.filter(
        (app) =>
          app.type ===
          "SSR"
      );

    const csrAvgSize =
      csrApps.length >
      0
        ? csrApps.reduce(
            (
              sum,
              app
            ) =>
              sum +
              app.totalSizeMB,
            0
          ) /
          csrApps.length
        : 0;

    const ssrAvgSize =
      ssrApps.length >
      0
        ? ssrApps.reduce(
            (
              sum,
              app
            ) =>
              sum +
              app.totalSizeMB,
            0
          ) /
          ssrApps.length
        : 0;

    return {
      totalApplications:
        analyses.length,
      csrApplications:
        csrApps.length,
      ssrApplications:
        ssrApps.length,
      averageCSRSize:
        csrAvgSize,
      averageSSRSize:
        ssrAvgSize,
      sizeDifference:
        ssrAvgSize -
        csrAvgSize,
      sizeDifferencePercentage:
        csrAvgSize >
        0
          ? ((ssrAvgSize -
              csrAvgSize) /
              csrAvgSize) *
            100
          : 0,
    };
  }

  displaySummary(
    analyses
  ) {


    const sortedApps =
      analyses.sort(
        (a, b) =>
          b.totalSizeMB -
          a.totalSizeMB
      );

    for (const app of sortedApps) {
    }

    const summary =
      this.generateSummary(
        analyses
      );




    if (
      summary.sizeDifference >
      0
    ) {
      
    } else {
      
    }
  }
}

if (
  require.main ===
  module
) {
  const calculator =
    new BundleSizeCalculator();
  calculator
    .runBundleAnalysis()
    .catch(
      (error) => {

        process.exit(
          1
        );
      }
    );
}

module.exports =
  BundleSizeCalculator;
