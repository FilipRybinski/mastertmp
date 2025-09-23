const LighthouseRunner = require('./lighthouse-runner');
const config = require('./config');

async function testNextJS() {

  
  const runner = new LighthouseRunner();
  
  try {
    await runner.launchChrome();
    
    const appKey = 'nextjs';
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
  testNextJS().catch(error => {
    process.exit(1);
  });
}

module.exports = testNextJS; 