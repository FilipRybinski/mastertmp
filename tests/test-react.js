const LighthouseRunner = require('./lighthouse-runner');
const config = require('./config');

async function testReact() {
  
  const runner = new LighthouseRunner();
  
  try {
    await runner.launchChrome();
    
    const appKey = 'react';
    const appConfig = config.applications[appKey];
    
    
    const results = await runner.testApplication(appKey, appConfig);
    await runner.saveResults(appKey, results);
    
    
  } catch (error) {
    process.exit(1);
  } finally {
    await runner.closeChrome();
  }
}

if (require.main === module) {
  testReact().catch(error => {
    process.exit(1);
  });
}

module.exports = testReact; 