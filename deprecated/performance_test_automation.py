#!/usr/bin/env python3
"""
Performance Test Automation Script
Automates performance testing across different front-end frameworks
"""

import json
import time
import asyncio
import aiohttp
from datetime import datetime
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import psutil

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class TestResult:
    """Data class for storing test results"""
    application_name: str
    test_name: str
    execution_time: float
    timestamp: str
    additional_data: Dict[str, Any] = None
    success: bool = True
    error_message: str = None
    # New fields for multiple runs
    execution_times: List[float] = None
    average_execution_time: float = None
    min_execution_time: float = None
    max_execution_time: float = None
    standard_deviation: float = None
    run_count: int = 0
    successful_runs: int = 0

class PerformanceTestAutomation:
    """Main class for automated performance testing"""
    
    def __init__(self):
        self.results: List[TestResult] = []
        self.driver = None
        self.wait = None
        
        # Test configurations
        self.applications = {
            'react': {
                'url': 'http://localhost:5173',
                'name': 'React CSR',
                'port': 5173
            },
            'nextjs': {
                'url': 'http://localhost:3000',
                'name': 'Next.js SSR',
                'port': 3000
            },
            'angular': {
                'url': 'http://localhost:4200',
                'name': 'Angular CSR',
                'port': 4200
            },
            'angular-ssr': {
                'url': 'http://localhost:4000',
                'name': 'Angular SSR',
                'port': 4000
            }
        }
        
        # Test definitions - using ID selectors that were added to the applications
        self.tests = [
            # Basic DOM Tests
            {'name': 'Add Simple Elements', 'id': 'add-simple-elements', 'wait_time': 2},
            {'name': 'Remove Simple Elements', 'id': 'remove-simple-elements', 'wait_time': 1},
            {'name': 'Add Complex Elements', 'id': 'add-complex-elements', 'wait_time': 2},
            {'name': 'Remove Complex Elements', 'id': 'remove-complex-elements', 'wait_time': 1},
            
            # Advanced DOM Tests
            {'name': 'Add Deep Nested Elements', 'id': 'add-deep-nested-elements', 'wait_time': 2},
            {'name': 'Remove Deep Nested Elements', 'id': 'remove-deep-nested-elements', 'wait_time': 1},
            {'name': 'Add Dynamic Styled Elements', 'id': 'add-dynamic-styled-elements', 'wait_time': 2},
            {'name': 'Remove Dynamic Styled Elements', 'id': 'remove-dynamic-styled-elements', 'wait_time': 1},
            
            # CPU Tests
            {'name': 'Array Operations', 'id': 'test-array-operations', 'wait_time': 3},
            {'name': 'Mathematical Calculations', 'id': 'test-math-operations', 'wait_time': 3},
            
            # Memory Tests
            {'name': 'Memory Usage Check', 'id': 'check-memory', 'wait_time': 1},
            {'name': 'Object Creation', 'id': 'create-objects', 'wait_time': 2},
            
            # Network Tests
            {'name': 'API Calls', 'id': 'test-api-performance', 'wait_time': 3},
            {'name': 'Data Processing', 'id': 'process-large-dataset', 'wait_time': 3},
            
            # Animation Tests
            {'name': 'CSS Animations', 'id': 'test-css-animation', 'wait_time': 2},
            {'name': 'JavaScript Animations', 'id': 'test-js-animation', 'wait_time': 2},
            
            # Advanced Tests
            {'name': 'List Rendering', 'id': 'test-list-rendering', 'wait_time': 3},
            {'name': 'Filter and Sort', 'id': 'test-filter-sort', 'wait_time': 3},
            {'name': 'Memory Leak Test', 'id': 'simulate-memory-leak', 'wait_time': 2},
            {'name': 'Network Latency', 'id': 'test-network-latency', 'wait_time': 2},
            {'name': 'Data Compression', 'id': 'simulate-data-compression', 'wait_time': 2},
            {'name': 'JSON Parsing', 'id': 'test-json-parsing', 'wait_time': 2},
            {'name': 'XML Parsing', 'id': 'test-xml-parsing', 'wait_time': 2},
            {'name': 'String Operations', 'id': 'test-string-operations', 'wait_time': 2},
            {'name': 'Recursion Test', 'id': 'test-recursion', 'wait_time': 3},
            {'name': 'Promise Performance', 'id': 'test-promise-performance', 'wait_time': 2},
            {'name': 'Web Worker', 'id': 'simulate-web-worker', 'wait_time': 3},
            {'name': 'Canvas Rendering', 'id': 'test-canvas-rendering', 'wait_time': 2},
            {'name': 'WebGL', 'id': 'simulate-webgl', 'wait_time': 2},
            {'name': 'LocalStorage', 'id': 'test-localstorage', 'wait_time': 2},
            {'name': 'SessionStorage', 'id': 'test-sessionstorage', 'wait_time': 2},
            {'name': 'IndexedDB', 'id': 'simulate-indexeddb', 'wait_time': 3},
            
            # Additional tests
            {'name': 'Virtual Scrolling', 'id': 'test-virtual-scrolling', 'wait_time': 2},
            {'name': 'Canvas Operations', 'id': 'test-canvas', 'wait_time': 2},
            {'name': 'WebGL Operations', 'id': 'test-webgl', 'wait_time': 2},
            {'name': 'Image Processing', 'id': 'process-image', 'wait_time': 3},
            {'name': 'Audio Processing', 'id': 'test-audio', 'wait_time': 2},
            {'name': 'Video Processing', 'id': 'test-video', 'wait_time': 3},
            {'name': 'Geolocation Operations', 'id': 'test-geolocation', 'wait_time': 2},
            {'name': 'Drag and Drop Operations', 'id': 'test-drag-drop', 'wait_time': 2},
            {'name': 'File Operations', 'id': 'test-file-operations', 'wait_time': 2},
            {'name': 'WebSocket Operations', 'id': 'test-websocket', 'wait_time': 3},
            {'name': 'Service Worker Operations', 'id': 'test-service-workers', 'wait_time': 3},
            {'name': 'PWA Operations', 'id': 'test-pwa-features', 'wait_time': 2},
            {'name': 'Regex Operations', 'id': 'test-regex', 'wait_time': 2},
        ]

    def setup_driver(self):
        """Setup Chrome WebDriver with performance logging and memory management"""
        chrome_options = Options()
        # chrome_options.add_argument('--headless')  # Run in headless mode - temporarily disabled
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        # Memory management options to prevent OOM
        chrome_options.add_argument('--max_old_space_size=4096')  # 4GB memory limit
        chrome_options.add_argument('--disable-background-timer-throttling')
        chrome_options.add_argument('--disable-backgrounding-occluded-windows')
        chrome_options.add_argument('--disable-renderer-backgrounding')
        chrome_options.add_argument('--disable-features=TranslateUI')
        chrome_options.add_argument('--disable-ipc-flooding-protection')
        
        # Enable performance logging
        chrome_options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 10)
        
        # Force garbage collection on startup
        try:
            self.driver.execute_script("if (window.gc) window.gc();")
        except:
            pass
        
    def teardown_driver(self):
        """Clean up WebDriver"""
        if self.driver:
            self.driver.quit()

    def wait_for_page_load(self, url: str, timeout: int = 60):
        """Wait for page to load completely"""
        try:
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, timeout).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            
            # Additional wait for Angular/React apps to fully initialize
            time.sleep(5)  # Increased from 2 to 5 seconds
            
            # Wait for any loading indicators to disappear
            try:
                WebDriverWait(self.driver, 15).until_not(
                    lambda driver: len(driver.find_elements(By.CSS_SELECTOR, "[class*='loading'], [class*='spinner']")) > 0
                )
            except:
                pass  # Ignore if no loading indicators found
            
            # Wait for test buttons to be available
            try:
                WebDriverWait(self.driver, 10).until(
                    lambda driver: len(driver.find_elements(By.CSS_SELECTOR, "#add-simple-elements")) > 0
                )
                logger.info("Test buttons are available")
            except:
                logger.warning("Test buttons not found, but continuing...")
            
            # Hide navigation to prevent element interception during tests
            try:
                self.driver.execute_script("""
                    var style = document.createElement('style');
                    style.innerHTML = `
                        nav, .navbar, .navigation, header { 
                            display: none !important; 
                            visibility: hidden !important; 
                            opacity: 0 !important; 
                            position: absolute !important; 
                            z-index: -9999 !important; 
                        }
                    `;
                    document.head.appendChild(style);
                """)
                logger.info("Navigation hidden for testing")
            except Exception as e:
                logger.warning(f"Failed to hide navigation: {str(e)}")
            
            logger.info(f"Page loaded successfully: {url}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load page {url}: {str(e)}")
            return False

    def is_browser_responsive(self) -> bool:
        """Check if the browser is still responsive"""
        try:
            # Try to execute a simple script
            self.driver.execute_script("return document.readyState;")
            return True
        except Exception as e:
            logger.warning(f"Browser not responsive: {str(e)}")
            return False

    def handle_browser_crash(self) -> bool:
        """Handle browser crash by restarting the WebDriver"""
        try:
            logger.warning("🔄 Browser appears to have crashed, restarting WebDriver...")
            self.teardown_driver()
            time.sleep(3)  # Longer wait for crash recovery
            self.setup_driver()
            return True
        except Exception as e:
            logger.error(f"❌ Failed to restart WebDriver after crash: {str(e)}")
            return False

    def find_and_click_button(self, test_config: Dict) -> bool:
        """Find and click a button based on test configuration using ID selector"""
        try:
            # Check if browser is still responsive
            if not self.is_browser_responsive():
                logger.error("Browser is not responsive, cannot click button")
                return False
            
            # Use the ID selector that was added to the applications
            button_id = test_config.get('id')
            if not button_id:
                logger.error(f"No ID found for test: {test_config['name']}")
                return False
            
            # Try to find button by ID using CSS selector
            try:
                button = self.driver.find_element(By.CSS_SELECTOR, f"#{button_id}")
                logger.info(f"Found button with ID: {button_id}")
            except NoSuchElementException:
                logger.warning(f"Button with ID '{button_id}' not found for test: {test_config['name']}")
                return False
            
            # Scroll to button and ensure it's visible
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
            time.sleep(0.5)
            
            # Try JavaScript click first (avoids element interception)
            try:
                self.driver.execute_script("arguments[0].click();", button)
                logger.info(f"Clicked button using JavaScript: {button_id}")
            except Exception as js_error:
                logger.warning(f"JavaScript click failed, trying regular click: {str(js_error)}")
                try:
                    button.click()
                    logger.info(f"Clicked button using regular click: {button_id}")
                except Exception as click_error:
                    logger.error(f"Both JavaScript and regular click failed: {str(click_error)}")
                    return False
            
            # Wait for the test to complete based on wait_time
            wait_time = test_config.get('wait_time', 2)
            
            # For memory tests, add timeout protection
            if self.is_memory_test(test_config['name']):
                logger.info(f"⏰ Memory test detected, setting 3-minute timeout for: {test_config['name']}")
                start_time = time.time()
                timeout_seconds = 180  # 3 minutes for memory tests
                
                # Wait with timeout checking
                time.sleep(wait_time)
                
                # Check if test is taking too long
                elapsed_time = time.time() - start_time
                if elapsed_time > timeout_seconds:
                    logger.warning(f"⏰ Memory test timeout reached ({timeout_seconds}s) for: {test_config['name']}")
                    return False
            else:
                # Regular wait for non-memory tests
                time.sleep(wait_time)
            
            return True
            
        except Exception as e:
            logger.error(f"Error clicking button for test {test_config['name']}: {str(e)}")
            
            # Check if it's a frame detachment error
            if "target frame detached" in str(e).lower():
                logger.error("Target frame detached error detected")
                if self.handle_browser_crash():
                    logger.info("Browser restarted after frame detachment")
                return False
            
            return False

    def extract_performance_data(self) -> Dict[str, Any]:
        """Extract performance data from browser logs"""
        try:
            logs = self.driver.get_log('performance')
            performance_data = {
                'navigation_timing': {},
                'resource_timing': [],
                'memory_usage': {}
            }
            
            for log in logs:
                message = json.loads(log['message'])
                if 'message' in message:
                    method = message['message']['method']
                    params = message['message'].get('params', {})
                    
                    if method == 'Performance.getMetrics':
                        metrics = params.get('metrics', [])
                        for metric in metrics:
                            if metric['name'] == 'JSHeapUsedSize':
                                performance_data['memory_usage']['js_heap_used'] = metric['value']
                            elif metric['name'] == 'JSHeapTotalSize':
                                performance_data['memory_usage']['js_heap_total'] = metric['value']
            
            return performance_data
        except Exception as e:
            logger.error(f"Error extracting performance data: {str(e)}")
            return {}

    def run_single_test_multiple_times(self, app_name: str, app_config: Dict, test_config: Dict, num_runs: int = 5) -> TestResult:
        """Run a single test multiple times and calculate statistics"""
        logger.info(f"Running test: {test_config['name']} on {app_config['name']} ({num_runs} times)")
        
        execution_times = []
        successful_runs = 0
        error_messages = []
        all_performance_data = []
        
        # Set timeout for memory tests
        is_memory_test = self.is_memory_test(test_config['name'])
        memory_test_timeout = 180  # 3 minutes for memory tests
        
        for run in range(num_runs):
            try:
                logger.info(f"  Run {run + 1}/{num_runs}")
                
                # For memory tests, restart the entire WebDriver before each run
                if is_memory_test:
                    logger.info(f"    🔄 Restarting WebDriver for memory test: {test_config['name']}")
                    self.teardown_driver()
                    time.sleep(2)
                    self.setup_driver()
                
                # Navigate to application
                if not self.wait_for_page_load(app_config['url']):
                    raise Exception("Failed to load page")
                
                # Check memory usage before test
                if is_memory_test:
                    self.check_memory_usage()
                    # Prepare browser for memory test
                    if not self.prepare_for_memory_test(test_config):
                        logger.warning(f"    ⚠️  Failed to prepare browser for memory test, continuing anyway")
                
                # Run the test with timeout protection for memory tests
                start_time = time.time()
                
                if is_memory_test:
                    logger.info(f"    ⏰ Starting memory test with {memory_test_timeout}s timeout")
                
                success = self.find_and_click_button(test_config)
                execution_time = time.time() - start_time
                
                # Check timeout for memory tests
                if is_memory_test and execution_time > memory_test_timeout:
                    logger.warning(f"    ⏰ Memory test timeout reached ({memory_test_timeout}s) for run {run + 1}")
                    error_messages.append(f"Run {run + 1}: Memory test timeout ({memory_test_timeout}s)")
                    continue
                
                if success:
                    successful_runs += 1
                    execution_times.append(execution_time)
                    
                    # Extract performance data
                    performance_data = self.extract_performance_data()
                    all_performance_data.append(performance_data)
                    
                    # Collect real performance metrics
                    try:
                        from run_tests_only import collect_real_performance_metrics
                        real_metrics = collect_real_performance_metrics(self.driver, test_config['name'])
                        performance_data['real_metrics'] = real_metrics
                        logger.info(f"    📊 Real metrics collected for run {run + 1}")
                    except Exception as e:
                        logger.warning(f"    ⚠️  Could not collect real metrics for run {run + 1}: {str(e)}")
                    
                    logger.info(f"    Run {run + 1} completed in {execution_time:.3f}s")
                else:
                    error_messages.append(f"Run {run + 1}: Button click failed")
                    logger.warning(f"    Run {run + 1} failed")
                
                # Small delay between runs
                time.sleep(0.5)
                
                # For memory tests, completely restart WebDriver after each run
                if is_memory_test:
                    logger.info(f"    🔄 Restarting WebDriver after memory test run {run + 1}")
                    self.teardown_driver()
                    time.sleep(2)
                    self.setup_driver()
                    
                    # Additional delay after memory test restart
                    time.sleep(3)
                
            except Exception as e:
                error_messages.append(f"Run {run + 1}: {str(e)}")
                logger.error(f"    Run {run + 1} failed: {str(e)}")
                
                # For memory tests, restart WebDriver even on failure
                if is_memory_test:
                    logger.info(f"    🔄 Restarting WebDriver after memory test failure")
                    try:
                        self.teardown_driver()
                        time.sleep(2)
                        self.setup_driver()
                    except Exception as restart_error:
                        logger.error(f"    ❌ Failed to restart WebDriver: {str(restart_error)}")
                    
                    # Additional delay after failure restart
                    time.sleep(3)
        
        # Calculate statistics
        if execution_times:
            import statistics
            avg_time = statistics.mean(execution_times)
            min_time = min(execution_times)
            max_time = max(execution_times)
            std_dev = statistics.stdev(execution_times) if len(execution_times) > 1 else 0
        else:
            avg_time = 0
            min_time = 0
            max_time = 0
            std_dev = 0
        
        # Use the most recent performance data or combine them
        final_performance_data = all_performance_data[-1] if all_performance_data else {}
        
        # Calculate success rate
        overall_success = successful_runs > 0
        
        return TestResult(
            application_name=app_config['name'],
            test_name=test_config['name'],
            execution_time=avg_time,  # Use average as main execution time
            timestamp=datetime.now().isoformat(),
            additional_data=final_performance_data,
            success=overall_success,
            error_message="; ".join(error_messages) if error_messages else None,
            execution_times=execution_times,
            average_execution_time=avg_time,
            min_execution_time=min_time,
            max_execution_time=max_time,
            standard_deviation=std_dev,
            run_count=num_runs,
            successful_runs=successful_runs
        )

    def run_single_test(self, app_name: str, app_config: Dict, test_config: Dict) -> TestResult:
        """Run a single performance test (legacy method - now calls multiple runs with 1 iteration)"""
        return self.run_single_test_multiple_times(app_name, app_config, test_config, num_runs=1)

    def run_all_tests(self, runs_per_test: int = 5) -> List[TestResult]:
        """Run all tests across all applications with multiple runs per test"""
        logger.info(f"Starting automated performance testing with {runs_per_test} runs per test...")
        
        self.setup_driver()
        
        try:
            for app_key, app_config in self.applications.items():
                logger.info(f"Testing application: {app_config['name']}")
                
                for test_config in self.tests:
                    result = self.run_single_test_multiple_times(app_key, app_config, test_config, num_runs=runs_per_test)
                    self.results.append(result)
                    
                    # Log summary for this test
                    if result.successful_runs > 0:
                        logger.info(f"  {test_config['name']}: {result.successful_runs}/{result.run_count} successful runs")
                        logger.info(f"    Average: {result.average_execution_time:.3f}s, Std Dev: {result.standard_deviation:.3f}s")
                        logger.info(f"    Range: {result.min_execution_time:.3f}s - {result.max_execution_time:.3f}s")
                    else:
                        logger.warning(f"  {test_config['name']}: All runs failed")
                    
                    # Small delay between tests
                    time.sleep(1)
                    
                    # For memory tests, restart WebDriver between different tests to prevent cumulative issues
                    if self.is_memory_test(test_config['name']):
                        logger.info(f"  🔄 Restarting WebDriver between memory tests")
                        self.teardown_driver()
                        time.sleep(2)
                        self.setup_driver()
                        
                        # Additional delay between memory tests
                        time.sleep(3)
                    
        finally:
            self.teardown_driver()
        
        logger.info(f"Completed {len(self.results)} tests with multiple runs each")
        return self.results

    def is_memory_test(self, test_name: str) -> bool:
        """Check if a test is memory-related and might cause application instability"""
        memory_tests = [
            'Memory Usage Check',
            'Object Creation',
            'Memory Leak Test',
            'IndexedDB',
            'WebGL',
            'WebGL Operations',
            'WebSocket Operations',
            'Service Worker Operations',
            'Canvas Rendering',
            'Canvas Operations',
            'Image Processing',
            'Video Processing',
            'Audio Processing',
            'Data Processing',
            'Virtual Scrolling',
            'List Rendering'
        ]
        return test_name in memory_tests

    def check_memory_usage(self) -> Dict[str, Any]:
        """Check current memory usage and force garbage collection"""
        try:
            memory_info = self.driver.execute_script("""
                if (window.performance && window.performance.memory) {
                    return {
                        usedJSHeapSize: window.performance.memory.usedJSHeapSize,
                        totalJSHeapSize: window.performance.memory.totalJSHeapSize,
                        jsHeapSizeLimit: window.performance.memory.jsHeapSizeLimit
                    };
                }
                return null;
            """)
            
            if memory_info:
                used_mb = memory_info['usedJSHeapSize'] / (1024 * 1024)
                total_mb = memory_info['totalJSHeapSize'] / (1024 * 1024)
                limit_mb = memory_info['jsHeapSizeLimit'] / (1024 * 1024)
                
                logger.info(f"Memory usage: {used_mb:.1f}MB / {total_mb:.1f}MB (limit: {limit_mb:.1f}MB)")
                
                # Force garbage collection if memory usage is high
                if used_mb > total_mb * 0.8:  # If using more than 80% of heap
                    logger.warning(f"⚠️  High memory usage detected ({used_mb:.1f}MB), forcing garbage collection")
                    self.driver.execute_script("if (window.gc) window.gc();")
                    
                return {
                    'used_mb': used_mb,
                    'total_mb': total_mb,
                    'limit_mb': limit_mb,
                    'usage_percentage': (used_mb / total_mb) * 100 if total_mb > 0 else 0
                }
        except Exception as e:
            logger.warning(f"Could not check memory usage: {str(e)}")
        
        return {}

    def prepare_for_memory_test(self, test_config: Dict) -> bool:
        """Prepare the browser for memory-intensive tests"""
        try:
            logger.info(f"🔧 Preparing browser for memory test: {test_config['name']}")
            
            # Check current memory usage
            memory_info = self.check_memory_usage()
            
            # Force garbage collection
            self.driver.execute_script("if (window.gc) window.gc();")
            
            # Clear any existing memory-intensive operations
            self.driver.execute_script("""
                // Clear any existing WebGL contexts
                if (window.WebGLRenderingContext) {
                    var canvas = document.createElement('canvas');
                    var gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
                    if (gl) {
                        gl.getExtension('WEBGL_lose_context').loseContext();
                    }
                }
                
                // Clear any existing audio contexts
                if (window.AudioContext) {
                    try {
                        var audioContext = new AudioContext();
                        audioContext.close();
                    } catch(e) {}
                }
                
                // Clear any existing video elements
                var videos = document.querySelectorAll('video');
                videos.forEach(function(video) {
                    video.pause();
                    video.src = '';
                    video.load();
                });
                
                // Force garbage collection
                if (window.gc) window.gc();
            """)
            
            # Wait a moment for cleanup
            time.sleep(1)
            
            # Check memory again after cleanup
            memory_after = self.check_memory_usage()
            
            logger.info(f"✅ Browser prepared for memory test: {test_config['name']}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to prepare browser for memory test: {str(e)}")
            return False

    def reset_application(self, app_config: Dict) -> bool:
        """Reset the application by refreshing the page and waiting for it to be ready"""
        try:
            logger.info(f"🔄 Resetting application: {app_config['name']}")
            
            # Check memory usage before reset
            memory_before = self.check_memory_usage()
            
            # Clear browser cache and cookies to ensure clean state
            self.driver.delete_all_cookies()
            
            # Clear browser storage
            self.driver.execute_script("window.localStorage.clear();")
            self.driver.execute_script("window.sessionStorage.clear();")
            
            # Force garbage collection
            self.driver.execute_script("if (window.gc) window.gc();")
            
            # Navigate to a blank page first to clear any state
            self.driver.get("about:blank")
            time.sleep(3)  # Increased wait time
            
            # Force garbage collection again
            self.driver.execute_script("if (window.gc) window.gc();")
            
            # Navigate to the application URL
            self.driver.get(app_config['url'])
            
            # Wait for page to load
            if not self.wait_for_page_load(app_config['url']):
                logger.error(f"❌ Failed to load page after reset: {app_config['url']}")
                return False
            
            # Additional wait to ensure application is fully interactive
            time.sleep(5)
            
            # Check memory usage after reset
            memory_after = self.check_memory_usage()
            
            # Try to find a test button to confirm the page is interactive
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.ID, "add-simple-elements"))
                )
                logger.info(f"✅ Application reset successful: {app_config['name']}")
                return True
            except TimeoutException:
                logger.warning(f"⚠️  Test button not found after reset, but continuing: {app_config['name']}")
                return True  # Continue anyway as the page might be ready
                
        except Exception as e:
            logger.error(f"❌ Error resetting application {app_config['name']}: {str(e)}")
            return False

    def save_results(self, filename: str = None):
        """Save test results to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"performance_test_results_{timestamp}.json"
        
        # Convert results to dictionary format
        results_dict = [asdict(result) for result in self.results]
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results_dict, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Results saved to: {filename}")
        return filename

    def generate_report(self, results_file: str = None):
        """Generate comprehensive performance report"""
        if results_file:
            with open(results_file, 'r', encoding='utf-8') as f:
                results_data = json.load(f)
        else:
            results_data = [asdict(result) for result in self.results]
        
        # Convert to DataFrame for analysis
        df = pd.DataFrame(results_data)
        
        # Filter successful tests
        successful_tests = df[df['success'] == True].copy()
        
        if successful_tests.empty:
            logger.warning("No successful tests found for analysis")
            return
        
        # Group by application and test
        grouped = successful_tests.groupby(['application_name', 'test_name'])['execution_time'].agg(['mean', 'std', 'count']).reset_index()
        
        # Create visualizations
        self.create_performance_charts(successful_tests, grouped)
        
        # Generate summary statistics
        self.generate_summary_statistics(successful_tests, grouped)
        
        logger.info("Performance report generated successfully")

    def create_performance_charts(self, df: pd.DataFrame, grouped: pd.DataFrame):
        """Create performance visualization charts"""
        plt.style.use('seaborn-v0_8')
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Performance Test Results Analysis', fontsize=16, fontweight='bold')
        
        # 1. Execution time by application
        ax1 = axes[0, 0]
        app_means = df.groupby('application_name')['execution_time'].mean().sort_values(ascending=True)
        app_means.plot(kind='barh', ax=ax1, color='skyblue')
        ax1.set_title('Average Execution Time by Application')
        ax1.set_xlabel('Execution Time (seconds)')
        ax1.set_ylabel('Application')
        
        # 2. Test success rate by application
        ax2 = axes[0, 1]
        success_rates = df.groupby('application_name')['success'].agg(['count', 'sum']).apply(
            lambda x: (x['sum'] / x['count']) * 100, axis=1
        ).sort_values(ascending=True)
        success_rates.plot(kind='barh', ax=ax2, color='lightgreen')
        ax2.set_title('Test Success Rate by Application')
        ax2.set_xlabel('Success Rate (%)')
        ax2.set_ylabel('Application')
        
        # 3. Performance comparison heatmap
        ax3 = axes[1, 0]
        pivot_data = grouped.pivot(index='test_name', columns='application_name', values='mean')
        sns.heatmap(pivot_data, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax3)
        ax3.set_title('Performance Heatmap (Execution Time in seconds)')
        ax3.set_xlabel('Application')
        ax3.set_ylabel('Test Name')
        
        # 4. Test distribution by application
        ax4 = axes[1, 1]
        test_counts = df.groupby('application_name')['test_name'].nunique().sort_values(ascending=True)
        test_counts.plot(kind='barh', ax=ax4, color='orange')
        ax4.set_title('Number of Tests by Application')
        ax4.set_xlabel('Number of Tests')
        ax4.set_ylabel('Application')
        
        plt.tight_layout()
        
        # Save the plot
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plot_filename = f"performance_analysis_{timestamp}.png"
        plt.savefig(plot_filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Performance charts saved to: {plot_filename}")

    def generate_summary_statistics(self, df: pd.DataFrame, grouped: pd.DataFrame):
        """Generate summary statistics report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"performance_summary_{timestamp}.txt"
        
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write("PERFORMANCE TEST SUMMARY REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Overall statistics
            f.write("OVERALL STATISTICS:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Total tests executed: {len(df)}\n")
            f.write(f"Successful tests: {len(df[df['success'] == True])}\n")
            f.write(f"Failed tests: {len(df[df['success'] == False])}\n")
            f.write(f"Overall success rate: {(len(df[df['success'] == True]) / len(df) * 100):.1f}%\n\n")
            
            # Application performance summary
            f.write("APPLICATION PERFORMANCE SUMMARY:\n")
            f.write("-" * 35 + "\n")
            app_summary = df.groupby('application_name').agg({
                'execution_time': ['mean', 'std', 'min', 'max'],
                'success': ['count', 'sum']
            }).round(3)
            
            for app in app_summary.index:
                f.write(f"\n{app}:\n")
                f.write(f"  Average execution time: {app_summary.loc[app, ('execution_time', 'mean')]:.3f}s\n")
                f.write(f"  Standard deviation: {app_summary.loc[app, ('execution_time', 'std')]:.3f}s\n")
                f.write(f"  Min execution time: {app_summary.loc[app, ('execution_time', 'min')]:.3f}s\n")
                f.write(f"  Max execution time: {app_summary.loc[app, ('execution_time', 'max')]:.3f}s\n")
                f.write(f"  Tests executed: {app_summary.loc[app, ('success', 'count')]}\n")
                f.write(f"  Successful tests: {app_summary.loc[app, ('success', 'sum')]}\n")
                success_rate = (app_summary.loc[app, ('success', 'sum')] / app_summary.loc[app, ('success', 'count')]) * 100
                f.write(f"  Success rate: {success_rate:.1f}%\n")
            
            # Top performing tests
            f.write("\n\nTOP PERFORMING TESTS (by average execution time):\n")
            f.write("-" * 55 + "\n")
            top_tests = grouped.nsmallest(10, 'mean')[['test_name', 'application_name', 'mean']]
            for _, row in top_tests.iterrows():
                f.write(f"{row['test_name']} ({row['application_name']}): {row['mean']:.3f}s\n")
            
            # Slowest tests
            f.write("\n\nSLOWEST TESTS (by average execution time):\n")
            f.write("-" * 50 + "\n")
            slow_tests = grouped.nlargest(10, 'mean')[['test_name', 'application_name', 'mean']]
            for _, row in slow_tests.iterrows():
                f.write(f"{row['test_name']} ({row['application_name']}): {row['mean']:.3f}s\n")
        
        logger.info(f"Summary report saved to: {report_filename}")

def main():
    """Main function to run performance tests"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Run performance tests across front-end frameworks')
    parser.add_argument('--runs', type=int, default=5, 
                       help='Number of runs per test (default: 5)')
    parser.add_argument('--save-results', action='store_true', default=True,
                       help='Save results to JSON file')
    parser.add_argument('--generate-report', action='store_true', default=True,
                       help='Generate performance report')
    
    args = parser.parse_args()
    
    logger.info(f"Starting performance tests with {args.runs} runs per test")
    logger.info("Memory leak tests have 3-minute timeout protection enabled by default")
    
    # Create test automation instance
    test_automation = PerformanceTestAutomation()
    
    try:
        # Run all tests
        results = test_automation.run_all_tests(runs_per_test=args.runs)
        
        if args.save_results:
            # Save results
            results_file = test_automation.save_results()
            
            if args.generate_report:
                # Generate report
                test_automation.generate_report(results_file)
        
        logger.info("Performance testing completed successfully!")
        
    except KeyboardInterrupt:
        logger.info("Testing interrupted by user")
    except Exception as e:
        logger.error(f"Error during testing: {str(e)}")
        raise

if __name__ == "__main__":
    main() 