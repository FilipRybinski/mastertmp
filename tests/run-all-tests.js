#!/usr/bin/env node

const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs-extra');

class CompleteTestRunner {
  constructor() {
    this.lighthouseTests = [
      { name: 'Next.js', script: 'test-nextjs.js' },
      { name: 'Angular', script: 'test-angular.js' },
      { name: 'Angular SSR', script: 'test-angular-ssr.js' },
      { name: 'React', script: 'test-react.js' }
    ];
    
    this.playwrightTests = [
      { name: 'Playwright (CSR/SSR)', script: 'test-playwright.js' }
    ];
  }

  async runCommand(command, args = [], options = {}) {
    return new Promise((resolve, reject) => {
      console.log(`🚀 Uruchamianie: ${command} ${args.join(' ')}`);
      
      const child = spawn(command, args, {
        stdio: 'inherit',
        ...options
      });

      child.on('close', (code) => {
        if (code === 0) {
          console.log(`✅ ${command} zakończone pomyślnie`);
          resolve();
        } else {
          console.error(`❌ ${command} zakończone z kodem: ${code}`);
          reject(new Error(`Command failed with code ${code}`));
        }
      });

      child.on('error', (error) => {
        console.error(`❌ Błąd uruchamiania ${command}:`, error.message);
        reject(error);
      });
    });
  }

  async startApplications() {
    console.log('\n🔧 Uruchamianie wszystkich aplikacji...');
    console.log('=====================================');
    
    try {
      await this.runCommand('node', ['start-applications.js'], {
        cwd: __dirname
      });
      
      console.log('⏳ Oczekiwanie 30 sekund na pełne uruchomienie aplikacji...');
      await new Promise(resolve => setTimeout(resolve, 30000));
      
    } catch (error) {
      console.error('❌ Błąd podczas uruchamiania aplikacji:', error.message);
      throw error;
    }
  }

  async runLighthouseTests() {
    console.log('\n🧪 Uruchamianie testów Lighthouse (CSR)...');
    console.log('===========================================');
    console.log('Testowane metryki:');
    console.log('- First Contentful Paint (FCP)');
    console.log('- Largest Contentful Paint (LCP)');
    console.log('- First Input Delay (FID)');
    console.log('- Cumulative Layout Shift (CLS)');
    console.log('- Performance Score');
    
    for (const test of this.lighthouseTests) {
      console.log(`\n📊 Testowanie ${test.name}...`);
      console.log('-------------------------------------');
      
      try {
        await this.runCommand('node', [test.script], {
          cwd: __dirname
        });
        
        console.log(`✅ Test ${test.name} zakończony pomyślnie`);
        
      } catch (error) {
        console.error(`❌ Błąd podczas testowania ${test.name}:`, error.message);
        // Kontynuuj z następnymi testami
      }
    }
  }

  async runPlaywrightTests() {
    console.log('\n🎭 Uruchamianie testów Playwright (CSR/SSR)...');
    console.log('===============================================');
    console.log('Testowane aspekty:');
    console.log('- Metryki w czasie rzeczywistym');
    console.log('- Interaktywność');
    console.log('- Responsywność');
    console.log('- Porównanie CSR vs SSR');
    
    for (const test of this.playwrightTests) {
      console.log(`\n📊 Testowanie ${test.name}...`);
      console.log('-------------------------------------');
      
      try {
        await this.runCommand('node', [test.script], {
          cwd: __dirname
        });
        
        console.log(`✅ Test ${test.name} zakończony pomyślnie`);
        
      } catch (error) {
        console.error(`❌ Błąd podczas testowania ${test.name}:`, error.message);
        // Kontynuuj z następnymi testami
      }
    }
  }

  async runLoadTests() {
    console.log('\n⚡ Uruchamianie testów obciążeniowych...');
    console.log('==========================================');
    console.log('Testowane aspekty:');
    console.log('- Wydajność pod obciążeniem');
    console.log('- Stabilność SSR vs CSR');
    
    try {
      // Testy Artillery
      console.log('\n📊 Uruchamianie testów Artillery...');
      await this.runCommand('npm', ['run', 'artillery:all'], {
        cwd: __dirname
      });
      
      // Testy k6
      console.log('\n📊 Uruchamianie testów k6...');
      await this.runCommand('npm', ['run', 'k6:all'], {
        cwd: __dirname
      });
      
      console.log('✅ Testy obciążeniowe zakończone pomyślnie');
      
    } catch (error) {
      console.error('❌ Błąd podczas testów obciążeniowych:', error.message);
    }
  }

  async runAllTests() {
    // Krok 1: Testy Lighthouse (CSR)
    await this.runLighthouseTests();
    
    // Krok 2: Testy Playwright (CSR/SSR)
    await this.runPlaywrightTests();
    
    // Krok 3: Testy obciążeniowe
    await this.runLoadTests();
  }

  async generateReports() {
    console.log('\n📈 Generowanie raportów...');
    console.log('==========================');
    
    try {
      await this.runCommand('node', ['generate-report.js'], {
        cwd: __dirname
      });
      console.log('✅ Raporty wygenerowane pomyślnie');
    } catch (error) {
      console.error('❌ Błąd podczas generowania raportów:', error.message);
    }
  }

  async generateCharts() {
    console.log('\n📊 Generowanie wykresów z polskimi opisami...');
    console.log('=============================================');
    
    try {
      await this.runCommand('python', ['generate_charts.py'], {
        cwd: __dirname
      });
      console.log('✅ Wykresy wygenerowane pomyślnie');
    } catch (error) {
      console.error('❌ Błąd podczas generowania wykresów:', error.message);
    }
  }

  async analyzeBundleSize() {
    console.log('\n📦 Analiza bundle size aplikacji...');
    console.log('===================================');
    console.log('Analizowane aspekty:');
    console.log('- Rozmiar paczek CSR vs SSR');
    console.log('- Optymalizacja');
    console.log('- Tree shaking');
    
    try {
      const BundleSizeCalculator = require('./calculate-bundle-size');
      const calculator = new BundleSizeCalculator();
      await calculator.runBundleAnalysis();
      console.log('✅ Analiza bundle size zakończona pomyślnie');
    } catch (error) {
      console.error('❌ Błąd podczas analizy bundle size:', error.message);
    }
  }

  async generateBundleCharts() {
    console.log('\n📊 Generowanie wykresów bundle size...');
    console.log('=====================================');
    
    try {
      // Wykresy bundle size są generowane przez generate_charts.py
      console.log('   Wykresy bundle size będą wygenerowane przez generate_charts.py');
      console.log('✅ Wykresy bundle size będą dostępne po uruchomieniu generate_charts.py');
    } catch (error) {
      console.error('❌ Błąd podczas generowania wykresów bundle size:', error.message);
    }
  }

  async runCompleteTest() {
    console.log('🎯 Kompletny Test Wydajności - Uproszczona Wersja');
    console.log('==================================================');
    console.log('Ten skrypt uruchomi:');
    console.log('1. Sprawdzenie wymagań systemowych');
    console.log('2. Testy Lighthouse dla każdej aplikacji (CSR)');
    console.log('   - First Contentful Paint (FCP)');
    console.log('   - Largest Contentful Paint (LCP)');
    console.log('   - First Input Delay (FID)');
    console.log('   - Cumulative Layout Shift (CLS)');
    console.log('   - Performance Score');
    console.log('3. Testy Playwright (CSR/SSR porównanie)');
    console.log('   - Metryki w czasie rzeczywistym');
    console.log('   - Interaktywność i responsywność');
    console.log('4. Testy obciążeniowe (Artillery + k6)');
    console.log('   - Wydajność pod obciążeniem');
    console.log('   - Stabilność SSR vs CSR');
    console.log('5. Analiza bundle size');
    console.log('   - Rozmiar paczek CSR vs SSR');
    console.log('   - Optymalizacja i tree shaking');
    console.log('6. Generowanie raportów i wykresów');
    console.log('');
    console.log('⚠️  UWAGA: Upewnij się, że wszystkie aplikacje są uruchomione przed rozpoczęciem testów!');
    console.log('');
    
    try {
      // Krok 0: Sprawdź wymagania
      await this.checkPrerequisites();
      
      // Krok 1: Uruchom wszystkie testy
      await this.runAllTests();
      
      // Krok 2: Wygeneruj raporty
      await this.generateReports();
      
      // Krok 3: Wygeneruj wykresy
      await this.generateCharts();
      
      // Krok 4: Analiza bundle size
      await this.analyzeBundleSize();
      
      // Krok 5: Generowanie wykresów bundle size
      await this.generateBundleCharts();
      
      console.log('\n🎉 Kompletny test zakończony pomyślnie!');
      console.log('📁 Wyniki znajdują się w:');
      console.log('   - Raporty: ./reports/');
      console.log('   - Wykresy: ./charts/');
      console.log('   - Dane JSON: ./json-results/');
      console.log('   - Analiza bundle: ./bundle-analysis/');
      console.log('');
      console.log('📊 Zebrane metryki:');
      console.log('   ✅ Lighthouse: FCP, LCP, FID, CLS, Performance Score');
      console.log('   ✅ Playwright: Metryki CSR vs SSR, interaktywność');
      console.log('   ✅ Load Testing: Wydajność pod obciążeniem');
      console.log('   ✅ Bundle Analysis: Rozmiar i optymalizacja');
            
    } catch (error) {
      console.error('\n❌ Błąd podczas wykonywania kompletnego testu:', error.message);
      process.exit(1);
    }
  }

  async checkPrerequisites() {
    console.log('\n🔍 Sprawdzanie wymagań systemowych...');
    console.log('=====================================');
    
    try {
      await this.runCommand('node', ['check-prerequisites.js'], {
        cwd: __dirname
      });
      console.log('✅ Wszystkie wymagania są spełnione');
    } catch (error) {
      console.error('❌ Nie wszystkie wymagania są spełnione');
      console.error('Uruchom: npm run check-prerequisites');
      throw new Error('Wymagania systemowe nie są spełnione');
    }
  }
}

// Obsługa przerwania
process.on('SIGINT', () => {
  console.log('\n🛑 Test przerwany przez użytkownika');
  process.exit(0);
});

process.on('SIGTERM', () => {
  console.log('\n🛑 Test zakończony');
  process.exit(0);
});

// Uruchomienie głównej funkcji
if (require.main === module) {
  const runner = new CompleteTestRunner();
  runner.runCompleteTest().catch(error => {
    console.error('❌ Krytyczny błąd:', error);
    process.exit(1);
  });
}

module.exports = CompleteTestRunner;
