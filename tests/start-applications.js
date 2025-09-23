const {
  spawn,
} = require("child_process");
const path = require("path");
const fs = require("fs-extra");

class ApplicationStarter {
  constructor() {
    this.processes =
      [];
    this.apps = [
      {
        name: "Next.js",
        path: "../nextjs",
        command:
          "npm",
        args: [
          "run",
          "dev",
        ],
        port: 3000,
        url: "http://localhost:3000",
      },
      {
        name: "Angular",
        path: "../angular",
        command:
          "ng",
        args: [
          "serve",
        ],
        port: 4200,
        url: "http://localhost:4200",
      },
      {
        name: "Angular SSR",
        path: "../angular-ssr",
        command:
          "npm",
        args: [
          "run",
          "serve:ssr:angular-ssr",
        ],
        port: 4000,
        url: "http://localhost:4000",
      },
      {
        name: "React",
        path: "../react",
        command:
          "npm",
        args: [
          "run",
          "dev",
        ],
        port: 5173,
        url: "http://localhost:5173",
      },
    ];
  }

  async checkPort(
    port
  ) {
    return new Promise(
      (resolve) => {
        const net = require("net");
        const server =
          net.createServer();

        server.listen(
          port,
          () => {
            server.close();
            resolve(
              false
            );
          }
        );

        server.on(
          "error",
          () => {
            resolve(
              true
            );
          }
        );
      }
    );
  }

  async waitForApp(
    url,
    timeout = 60000
  ) {
    const startTime =
      Date.now();

    while (
      Date.now() -
        startTime <
      timeout
    ) {
      try {
        const response =
          await fetch(
            url
          );
        if (
          response.status ===
          200
        ) {
          return true;
        }
      } catch (error) {}

      await new Promise(
        (resolve) =>
          setTimeout(
            resolve,
            1000
          )
      );
    }

    return false;
  }

  async startApplication(
    app
  ) {


    const appPath =
      path.join(
        __dirname,
        app.path
      );
    if (
      !fs.existsSync(
        appPath
      )
    ) {

      return false;
    }

    const isPortInUse =
      await this.checkPort(
        app.port
      );
    if (
      isPortInUse
    ) {

      return false;
    }

    try {
      const child =
        spawn(
          app.command,
          app.args,
          {
            cwd: appPath,
            stdio:
              "pipe",
            shell: true,
          }
        );

      this.processes.push(
        {
          name: app.name,
          process:
            child,
          port: app.port,
        }
      );



      await new Promise(
        (resolve) =>
          setTimeout(
            resolve,
            5000
          )
      );

      return true;
    } catch (error) {

      return false;
    }
  }

  async startAllApplications() {


    const results =
      [];

    for (const app of this
      .apps) {
      const success =
        await this.startApplication(
          app
        );
      results.push({
        app: app.name,
        success,
      });

      if (success) {

        const isReady =
          await this.waitForApp(
            app.url,
            30000
          );
        if (
          isReady
        ) {

        } else {

        }
      }

      await new Promise(
        (resolve) =>
          setTimeout(
            resolve,
            2000
          )
      );
    }



    const successful =
      results.filter(
        (r) =>
          r.success
      );
    const failed =
      results.filter(
        (r) =>
          !r.success
      );

    if (
      successful.length >
      0
    ) {

    }

    if (
      failed.length >
      0
    ) {

    }



    if (
      successful.length >
      0
    ) {
     
    } else {
      
    }

    return results;
  }

  async stopAllApplications() {


    for (const proc of this
      .processes) {
      try {
        proc.process.kill(
          "SIGTERM"
        );

      } catch (error) {

      }
    }

    this.processes =
      [];

  }

  getApplicationStatus() {
    return this.processes.map(
      (proc) => ({
        name: proc.name,
        pid: proc
          .process
          .pid,
        port: proc.port,
        running:
          !proc
            .process
            .killed,
      })
    );
  }
}

process.on(
  "SIGINT",
  async () => {

    const starter =
      new ApplicationStarter();
    await starter.stopAllApplications();
    process.exit(0);
  }
);

process.on(
  "SIGTERM",
  async () => {

    const starter =
      new ApplicationStarter();
    await starter.stopAllApplications();
    process.exit(0);
  }
);

if (
  require.main ===
  module
) {
  const starter =
    new ApplicationStarter();
  starter
    .startAllApplications()
    .catch(
      (error) => {

        process.exit(
          1
        );
      }
    );
}

module.exports =
  ApplicationStarter;
