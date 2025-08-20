const LighthouseRunner = require('./lighthouse-runner');
const config = require('./config');

async function testNextJS() {
  console.log('🎯 Testowanie aplikacji Next.js SSR');
  console.log('==================================');
  
  const runner = new LighthouseRunner();
  
  try {
    await runner.launchChrome();
    
    const appKey = 'nextjs';
    const appConfig = config.applications[appKey];
    
    console.log(`Testowanie ${appConfig.name} na ${appConfig.url}`);
    
    const results = await runner.testApplication(appKey, appConfig);
    await runner.saveResults(appKey, results);
    
    console.log(`\n✅ Testowanie ${appConfig.name} zakończone`);
    console.log(`📊 Podsumowanie dla ${appConfig.name}:`);
    console.log(`   Performance: ${results.summary.averagePerformance.toFixed(1)}%`);
    console.log(`   Accessibility: ${results.summary.averageAccessibility.toFixed(1)}%`);
    console.log(`   Best Practices: ${results.summary.averageBestPractices.toFixed(1)}%`);
    console.log(`   SEO: ${results.summary.averageSEO.toFixed(1)}%`);
    
  } catch (error) {
    console.error('❌ Błąd podczas testowania Next.js:', error.message);
    process.exit(1);
  } finally {
    await runner.closeChrome();
  }
}

if (require.main === module) {
  testNextJS().catch(error => {
    console.error('❌ Test Next.js nie powiódł się:', error);
    process.exit(1);
  });
}

module.exports = testNextJS; 