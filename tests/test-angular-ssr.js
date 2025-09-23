const LighthouseRunner = require('./lighthouse-runner');
const config = require('./config');

async function testAngularSSR() {

  
  const runner = new LighthouseRunner();
  
  try {
    await runner.launchChrome();
    
    const appKey = 'angularSSR';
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
  testAngularSSR().catch(error => {
    process.exit(1);
  });
}

module.exports = testAngularSSR; 