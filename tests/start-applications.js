const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs-extra');

class ApplicationStarter {
  constructor() {
    this.processes = [];
    this.apps = [
      {
        name: 'Next.js',
        path: '../nextjs',
        command: 'npm',
        args: ['run', 'dev'],
        port: 3000,
        url: 'http://localhost:3000'
      },
      {
        name: 'Angular',
        path: '../angular',
        command: 'ng',
        args: ['serve'],
        port: 4200,
        url: 'http://localhost:4200'
      },
      {
        name: 'Angular SSR',
        path: '../angular-ssr',
        command: 'npm',
        args: ['run', 'serve:ssr:angular-ssr'],
        port: 4000,
        url: 'http://localhost:4000'
      },
      {
        name: 'React',
        path: '../react',
        command: 'npm',
        args: ['run', 'dev'],
        port: 5173,
        url: 'http://localhost:5173'
      }
    ];
  }

  async checkPort(port) {
    return new Promise((resolve) => {
      const net = require('net');
      const server = net.createServer();
      
      server.listen(port, () => {
        server.close();
        resolve(false); // Port wolny
      });
      
      server.on('error', () => {
        resolve(true); // Port zajęty
      });
    });
  }

  async waitForApp(url, timeout = 60000) {
    const startTime = Date.now();
    
    while (Date.now() - startTime < timeout) {
      try {
        const response = await fetch(url);
        if (response.status === 200) {
          return true;
        }
      } catch (error) {
        // App not ready yet
      }
      
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
    
    return false;
  }

  async startApplication(app) {
    console.log(`🚀 Uruchamianie ${app.name}...`);
    
    // Sprawdź czy katalog aplikacji istnieje
    const appPath = path.join(__dirname, app.path);
    if (!fs.existsSync(appPath)) {
      console.error(`❌ Katalog aplikacji nie istnieje: ${appPath}`);
      return false;
    }

    // Sprawdź czy port jest zajęty
    const isPortInUse = await this.checkPort(app.port);
    if (isPortInUse) {
      console.log(`⚠️  Port ${app.port} jest już zajęty dla ${app.name}`);
      console.log(`   Aplikacja może być już uruchomiona na ${app.url}`);
      return false;
    }

    try {
      const child = spawn(app.command, app.args, {
        cwd: appPath,
        stdio: 'pipe',
        shell: true
      });

      // Zapisz proces
      this.processes.push({
        name: app.name,
        process: child,
        port: app.port
      });

      console.log(`✅ ${app.name} uruchomiony (PID: ${child.pid})`);
      
      // Poczekaj chwilę na uruchomienie
      await new Promise(resolve => setTimeout(resolve, 5000));
      
      return true;
    } catch (error) {
      console.error(`❌ Błąd podczas uruchamiania ${app.name}:`, error.message);
      return false;
    }
  }

  async startAllApplications() {
    console.log('🔧 Uruchamianie wszystkich aplikacji...');
    console.log('=====================================');
    
    const results = [];
    
    for (const app of this.apps) {
      const success = await this.startApplication(app);
      results.push({ app: app.name, success });
      
      if (success) {
        console.log(`⏳ Oczekiwanie na uruchomienie ${app.name}...`);
        // Poczekaj na uruchomienie aplikacji
        const isReady = await this.waitForApp(app.url, 30000);
        if (isReady) {
          console.log(`✅ ${app.name} jest gotowy na ${app.url}`);
        } else {
          console.log(`⚠️  ${app.name} może nie być w pełni uruchomiony`);
        }
      }
      
      // Krótka przerwa między uruchamianiem aplikacji
      await new Promise(resolve => setTimeout(resolve, 2000));
    }
    
    // Podsumowanie
    console.log('\n📋 PODSUMOWANIE URUCHAMIANIA:');
    console.log('===============================');
    
    const successful = results.filter(r => r.success);
    const failed = results.filter(r => !r.success);
    
    if (successful.length > 0) {
      console.log(`✅ Uruchomiono pomyślnie: ${successful.map(r => r.app).join(', ')}`);
    }
    
    if (failed.length > 0) {
      console.log(`❌ Nie udało się uruchomić: ${failed.map(r => r.app).join(', ')}`);
    }
    
    console.log(`\n📊 Status: ${successful.length}/${this.apps.length} aplikacji uruchomionych`);
    
    if (successful.length > 0) {
      console.log('\n🚀 Aplikacje są gotowe do testowania!');
      console.log('   Uruchom testy: npm run run-complete-test');
    } else {
      console.log('\n❌ Żadna aplikacja nie została uruchomiona');
      console.log('   Sprawdź logi i spróbuj ponownie');
    }
    
    return results;
  }

  async stopAllApplications() {
    console.log('\n🛑 Zatrzymywanie wszystkich aplikacji...');
    
    for (const proc of this.processes) {
      try {
        proc.process.kill('SIGTERM');
        console.log(`✅ Zatrzymano ${proc.name}`);
      } catch (error) {
        console.log(`⚠️  Nie udało się zatrzymać ${proc.name}:`, error.message);
      }
    }
    
    this.processes = [];
    console.log('✅ Wszystkie aplikacje zostały zatrzymane');
  }

  getApplicationStatus() {
    return this.processes.map(proc => ({
      name: proc.name,
      pid: proc.process.pid,
      port: proc.port,
      running: !proc.process.killed
    }));
  }
}

// Obsługa przerwania
process.on('SIGINT', async () => {
  console.log('\n🛑 Przerwanie przez użytkownika');
  const starter = new ApplicationStarter();
  await starter.stopAllApplications();
  process.exit(0);
});

process.on('SIGTERM', async () => {
  console.log('\n🛑 Zatrzymanie');
  const starter = new ApplicationStarter();
  await starter.stopAllApplications();
  process.exit(0);
});

// Uruchomienie
if (require.main === module) {
  const starter = new ApplicationStarter();
  starter.startAllApplications().catch(error => {
    console.error('❌ Błąd podczas uruchamiania aplikacji:', error.message);
    process.exit(1);
  });
}

module.exports = ApplicationStarter; 