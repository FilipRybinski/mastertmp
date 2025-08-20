#!/usr/bin/env node

const CompleteTestRunner = require('./run-all-tests');

console.log('🎯 System Testowy Wydajności - Uproszczona Wersja');
console.log('==================================================');
console.log('');
console.log('Dostępne komendy:');
console.log('  npm run run-complete-test  - Kompletny workflow testowy');
console.log('  npm run test:lighthouse    - Testy Lighthouse (CSR)');
console.log('  npm run test:playwright    - Testy Playwright (CSR/SSR)');
console.log('  npm run load-testing       - Testy obciążeniowe');
console.log('  npm run analyze-bundle-size - Analiza bundle size');
console.log('  npm run generate-report    - Generowanie raportów');
console.log('  npm run generate-charts    - Generowanie wykresów');
console.log('');
console.log('📖 Więcej informacji: README.md');
console.log('');

// Uruchom kompletny test jeśli nie podano argumentów
if (process.argv.length === 2) {
  console.log('🚀 Uruchamianie kompletnego workflow testowego...');
  const runner = new CompleteTestRunner();
  runner.runCompleteTest().catch(error => {
    console.error('❌ Błąd:', error.message);
    process.exit(1);
  });
} else {
  console.log('Użyj: npm run run-complete-test');
} 