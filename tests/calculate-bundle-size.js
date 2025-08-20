#!/usr/bin/env node

const fs = require('fs-extra');
const path = require('path');
const config = require('./config');

class BundleSizeCalculator {
  constructor() {
    this.applications = [
      {
        name: 'Next.js',
        path: '../nextjs/.next',
        type: 'SSR',
        buildCommand: 'npm run build',
        cwd: '../nextjs'
      },
      {
        name: 'React',
        path: '../react/dist',
        type: 'CSR',
        buildCommand: 'npm run build',
        cwd: '../react'
      },
      {
        name: 'Angular',
        path: '../angular/dist',
        type: 'CSR',
        buildCommand: 'ng build',
        cwd: '../angular'
      },
      {
        name: 'Angular SSR',
        path: '../angular-ssr/dist',
        type: 'SSR',
        buildCommand: 'ng build',
        cwd: '../angular-ssr'
      }
    ];
    
    this.outputDir = './bundle-analysis';
    this.results = {};
  }

  async runCommand(command, args = [], options = {}) {
    return new Promise((resolve, reject) => {
      const { spawn } = require('child_process');
      const child = spawn(command, args, {
        stdio: 'pipe',
        shell: true,
        ...options
      });

      let stdout = '';
      let stderr = '';

      child.stdout.on('data', (data) => {
        stdout += data.toString();
      });

      child.stderr.on('data', (data) => {
        stderr += data.toString();
      });

      child.on('close', (code) => {
        if (code === 0) {
          resolve(stdout);
        } else {
          reject(new Error(`Komenda nie powiodła się z kodem ${code}: ${stderr}`));
        }
      });

      child.on('error', (error) => {
        reject(error);
      });
    });
  }

  async buildApplication(app) {
    console.log(`🔨 Budowanie ${app.name}...`);
    
    try {
      await this.runCommand(app.buildCommand, [], { cwd: app.cwd });
      console.log(`✅ ${app.name} zbudowany pomyślnie`);
      return true;
    } catch (error) {
      console.error(`❌ Błąd podczas budowania ${app.name}:`, error.message);
      return false;
    }
  }

  async calculateDirectorySize(dirPath) {
    if (!await fs.pathExists(dirPath)) {
      return 0;
    }

    let totalSize = 0;
    const files = await fs.readdir(dirPath);

    for (const file of files) {
      const filePath = path.join(dirPath, file);
      const stats = await fs.stat(filePath);
      
      if (stats.isDirectory()) {
        totalSize += await this.calculateDirectorySize(filePath);
      } else {
        totalSize += stats.size;
      }
    }

    return totalSize;
  }

  async analyzeBundle(app) {
    console.log(`📦 Analizowanie bundle dla ${app.name}...`);
    
    const appPath = path.join(__dirname, app.path);
    
    if (!await fs.pathExists(appPath)) {
      console.log(`⚠️  Katalog build nie istnieje dla ${app.name}, próbuję zbudować...`);
      const buildSuccess = await this.buildApplication(app);
      if (!buildSuccess) {
        return null;
      }
    }
    
    const totalSize = await this.calculateDirectorySize(appPath);
    const totalSizeMB = totalSize / (1024 * 1024);
    
    // Analiza plików JavaScript
    const jsFiles = await this.findFilesByExtension(appPath, '.js');
    const jsSize = jsFiles.reduce((sum, file) => sum + file.size, 0);
    const jsSizeMB = jsSize / (1024 * 1024);
    
    // Analiza plików CSS
    const cssFiles = await this.findFilesByExtension(appPath, '.css');
    const cssSize = cssFiles.reduce((sum, file) => sum + file.size, 0);
    const cssSizeMB = cssSize / (1024 * 1024);
    
    // Analiza plików HTML
    const htmlFiles = await this.findFilesByExtension(appPath, '.html');
    const htmlSize = htmlFiles.reduce((sum, file) => sum + file.size, 0);
    const htmlSizeMB = htmlSize / (1024 * 1024);
    
    // Analiza pozostałych plików
    const otherSize = totalSize - jsSize - cssSize - htmlSize;
    const otherSizeMB = otherSize / (1024 * 1024);
    
    const analysis = {
      name: app.name,
      type: app.type,
      totalSize: totalSize,
      totalSizeMB: totalSizeMB,
      breakdown: {
        javascript: {
          size: jsSize,
          sizeMB: jsSizeMB,
          percentage: (jsSize / totalSize) * 100
        },
        css: {
          size: cssSize,
          sizeMB: cssSizeMB,
          percentage: (cssSize / totalSize) * 100
        },
        html: {
          size: htmlSize,
          sizeMB: htmlSizeMB,
          percentage: (htmlSize / totalSize) * 100
        },
        other: {
          size: otherSize,
          sizeMB: otherSizeMB,
          percentage: (otherSize / totalSize) * 100
        }
      },
      files: {
        js: jsFiles.length,
        css: cssFiles.length,
        html: htmlFiles.length,
        total: jsFiles.length + cssFiles.length + htmlFiles.length
      },
      timestamp: new Date().toISOString()
    };
    
    console.log(`   📊 Rozmiar całkowity: ${totalSizeMB.toFixed(2)} MB`);
    console.log(`   📄 Pliki JS: ${jsFiles.length} (${jsSizeMB.toFixed(2)} MB)`);
    console.log(`   🎨 Pliki CSS: ${cssFiles.length} (${cssSizeMB.toFixed(2)} MB)`);
    console.log(`   📝 Pliki HTML: ${htmlFiles.length} (${htmlSizeMB.toFixed(2)} MB)`);
    
    return analysis;
  }

  async findFilesByExtension(dirPath, extension) {
    const files = [];
    
    async function scanDirectory(currentPath) {
      if (!await fs.pathExists(currentPath)) return;
      
      const items = await fs.readdir(currentPath);
      
      for (const item of items) {
        const itemPath = path.join(currentPath, item);
        const stats = await fs.stat(itemPath);
        
        if (stats.isDirectory()) {
          await scanDirectory(itemPath);
        } else if (item.endsWith(extension)) {
          files.push({
            name: item,
            path: itemPath,
            size: stats.size,
            sizeMB: stats.size / (1024 * 1024)
          });
        }
      }
    }
    
    await scanDirectory(dirPath);
    return files;
  }

  async runBundleAnalysis() {
    console.log('📦 Uruchamianie analizy bundle size...');
    console.log('=====================================');
    
    await fs.ensureDir(this.outputDir);
    
    const analyses = [];
    
    for (const app of this.applications) {
      try {
        const analysis = await this.analyzeBundle(app);
        if (analysis) {
          analyses.push(analysis);
          this.results[app.name] = analysis;
        }
      } catch (error) {
        console.error(`❌ Błąd podczas analizy ${app.name}:`, error.message);
      }
    }
    
    // Zapisz wyniki
    const outputPath = path.join(this.outputDir, 'bundle-analysis.json');
    await fs.writeJson(outputPath, {
      applications: analyses,
      summary: this.generateSummary(analyses),
      timestamp: new Date().toISOString()
    }, { spaces: 2 });
    
    console.log(`\n💾 Wyniki zapisane do: ${outputPath}`);
    
    // Wyświetl podsumowanie
    this.displaySummary(analyses);
    
    return analyses;
  }

  generateSummary(analyses) {
    const csrApps = analyses.filter(app => app.type === 'CSR');
    const ssrApps = analyses.filter(app => app.type === 'SSR');
    
    const csrAvgSize = csrApps.length > 0 
      ? csrApps.reduce((sum, app) => sum + app.totalSizeMB, 0) / csrApps.length 
      : 0;
    
    const ssrAvgSize = ssrApps.length > 0 
      ? ssrApps.reduce((sum, app) => sum + app.totalSizeMB, 0) / ssrApps.length 
      : 0;
    
    return {
      totalApplications: analyses.length,
      csrApplications: csrApps.length,
      ssrApplications: ssrApps.length,
      averageCSRSize: csrAvgSize,
      averageSSRSize: ssrAvgSize,
      sizeDifference: ssrAvgSize - csrAvgSize,
      sizeDifferencePercentage: csrAvgSize > 0 ? ((ssrAvgSize - csrAvgSize) / csrAvgSize) * 100 : 0
    };
  }

  displaySummary(analyses) {
    console.log('\n📊 PODSUMOWANIE ANALIZY BUNDLE SIZE:');
    console.log('=====================================');
    
    // Sortuj według rozmiaru
    const sortedApps = analyses.sort((a, b) => b.totalSizeMB - a.totalSizeMB);
    
    for (const app of sortedApps) {
      console.log(`\n🎯 ${app.name} (${app.type}):`);
      console.log(`   📦 Rozmiar całkowity: ${app.totalSizeMB.toFixed(2)} MB`);
      console.log(`   📄 JavaScript: ${app.breakdown.javascript.sizeMB.toFixed(2)} MB (${app.breakdown.javascript.percentage.toFixed(1)}%)`);
      console.log(`   🎨 CSS: ${app.breakdown.css.sizeMB.toFixed(2)} MB (${app.breakdown.css.percentage.toFixed(1)}%)`);
      console.log(`   📝 HTML: ${app.breakdown.html.sizeMB.toFixed(2)} MB (${app.breakdown.html.percentage.toFixed(1)}%)`);
      console.log(`   🔧 Inne: ${app.breakdown.other.sizeMB.toFixed(2)} MB (${app.breakdown.other.percentage.toFixed(1)}%)`);
    }
    
    // Porównanie CSR vs SSR
    const summary = this.generateSummary(analyses);
    
    console.log('\n🌐 PORÓWNANIE CSR vs SSR:');
    console.log('==========================');
    console.log(`   CSR (${summary.csrApplications} aplikacje): ${summary.averageCSRSize.toFixed(2)} MB średnio`);
    console.log(`   SSR (${summary.ssrApplications} aplikacje): ${summary.averageSSRSize.toFixed(2)} MB średnio`);
    
    if (summary.sizeDifference > 0) {
      console.log(`   📈 SSR jest większy o ${summary.sizeDifference.toFixed(2)} MB (${summary.sizeDifferencePercentage.toFixed(1)}%)`);
    } else {
      console.log(`   📉 CSR jest większy o ${Math.abs(summary.sizeDifference).toFixed(2)} MB (${Math.abs(summary.sizeDifferencePercentage).toFixed(1)}%)`);
    }
  }


}

// Uruchomienie
if (require.main === module) {
  const calculator = new BundleSizeCalculator();
  calculator.runBundleAnalysis().catch(error => {
    console.error('❌ Błąd podczas analizy bundle size:', error.message);
    process.exit(1);
  });
}

module.exports = BundleSizeCalculator;
