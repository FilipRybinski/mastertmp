#!/usr/bin/env node

const {
  spawn,
} = require("child_process");
const fs = require("fs-extra");
const path = require("path");

class PrerequisitesChecker {
  constructor() {
    this.requiredTools =
      [
        {
          name: "Node.js",
          command:
            "node",
          args: [
            "--version",
          ],
          minVersion:
            "18.0.0",
        },
        {
          name: "npm",
          command:
            "npm",
          args: [
            "--version",
          ],
          minVersion:
            "8.0.0",
        },
        {
          name: "Python",
          command:
            "python",
          args: [
            "--version",
          ],
          minVersion:
            "3.8.0",
        },
        {
          name: "Chrome/Chromium",
          command:
            "chrome",
          args: [
            "--version",
          ],
          minVersion:
            "90.0.0",
        },
      ];

    this.optionalTools =
      [
        {
          name: "Artillery",
          command:
            "artillery",
          args: [
            "--version",
          ],
          description:
            "Load testing",
        },
        {
          name: "k6",
          command:
            "k6",
          args: [
            "version",
          ],
          description:
            "Performance testing",
        },
      ];

    this.requiredDirectories =
      [
        "../angular",
        "../angular-ssr",
        "../react",
        "../nextjs",
        "../api",
      ];
  }

  async runCommand(
    command,
    args = []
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
                "pipe",
              shell: true,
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
                stdout.trim()
              );
            } else {
              reject(
                new Error(
                  `Command failed with code ${code}: ${stderr}`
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

  parseVersion(
    versionString
  ) {
    const match =
      versionString.match(
        /(\d+)\.(\d+)\.(\d+)/
      );
    if (match) {
      return {
        major:
          parseInt(
            match[1]
          ),
        minor:
          parseInt(
            match[2]
          ),
        patch:
          parseInt(
            match[3]
          ),
      };
    }
    return null;
  }

  compareVersions(
    actual,
    required
  ) {
    if (
      !actual ||
      !required
    )
      return false;

    if (
      actual.major >
      required.major
    )
      return true;
    if (
      actual.major <
      required.major
    )
      return false;

    if (
      actual.minor >
      required.minor
    )
      return true;
    if (
      actual.minor <
      required.minor
    )
      return false;

    return (
      actual.patch >=
      required.patch
    );
  }

  async checkTool(
    tool
  ) {
    try {
      const output =
        await this.runCommand(
          tool.command,
          tool.args
        );
      const version =
        this.parseVersion(
          output
        );

      if (
        version &&
        tool.minVersion
      ) {
        const requiredVersion =
          this.parseVersion(
            tool.minVersion
          );
        const isCompatible =
          this.compareVersions(
            version,
            requiredVersion
          );

        if (
          isCompatible
        ) {

          return true;
        } else {

          return false;
        }
      } else {

        return true;
      }
    } catch (error) {

      return false;
    }
  }

  async checkDirectory(
    dirPath
  ) {
    const fullPath =
      path.join(
        __dirname,
        dirPath
      );
    const exists =
      await fs.pathExists(
        fullPath
      );

    if (exists) {

      return true;
    } else {

      return false;
    }
  }

  async checkPorts() {


    const ports = [
      {
        port: 3000,
        app: "Next.js",
      },
      {
        port: 4000,
        app: "Angular SSR",
      },
      {
        port: 4200,
        app: "Angular",
      },
      {
        port: 5173,
        app: "React",
      },
      {
        port: 3001,
        app: "API",
      },
    ];

    for (const {
      port,
      app,
    } of ports) {
      try {
        const net = require("net");
        const server =
          net.createServer();

        await new Promise(
          (
            resolve,
            reject
          ) => {
            server.listen(
              port,
              () => {
                server.close();
                resolve();
              }
            );

            server.on(
              "error",
              () => {
                reject(
                  new Error(
                    `Port ${port} jest zajęty`
                  )
                );
              }
            );
          }
        );


      } catch (error) {

      }
    }
  }

  async checkPythonPackages() {


    const requiredPackages =
      [
        "matplotlib",
        "numpy",
        "pandas",
      ];

    for (const packageName of requiredPackages) {
      try {
        await this.runCommand(
          "python",
          [
            "-c",
            `import ${packageName}`,
          ]
        );

      } catch (error) {

      }
    }
  }

  async checkAll() {


    let allRequiredToolsOk = true;
    let allDirectoriesOk = true;


    for (const tool of this
      .requiredTools) {
      const isOk =
        await this.checkTool(
          tool
        );
      if (!isOk)
        allRequiredToolsOk = false;
    }


    for (const tool of this
      .optionalTools) {
      try {
        await this.checkTool(
          tool
        );

      } catch (error) {

      }
    }


    for (const dir of this
      .requiredDirectories) {
      const isOk =
        await this.checkDirectory(
          dir
        );
      if (!isOk)
        allDirectoriesOk = false;
    }

    await this.checkPorts();

    await this.checkPythonPackages();



    if (
      allRequiredToolsOk &&
      allDirectoriesOk
    ) {

    } else {


      if (
        !allRequiredToolsOk
      ) {

      }

      if (
        !allDirectoriesOk
      ) {

      }

    }
  }
}

if (
  require.main ===
  module
) {
  const checker =
    new PrerequisitesChecker();
  checker
    .checkAll()
    .catch(
      (error) => {
        
        process.exit(
          1
        );
      }
    );
}

module.exports =
  PrerequisitesChecker;
