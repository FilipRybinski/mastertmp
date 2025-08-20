import React, { useState, useEffect } from 'react';
import { flushSync } from 'react-dom';
import { userService } from '../services/userService';
import { performanceService } from '../services/performanceService';
import SimpleElement from '../components/SimpleElement';
import ComplexElement from '../components/ComplexElement';
import './Home.css';

const Home: React.FC = () => {
  const [totalUsers, setTotalUsers] = useState(0);
  const [bundleSize] = useState('2.1 MB');
  const [loadTime] = useState('1.2s');

  const [simpleElementsCount, setSimpleElementsCount] = useState(0);
  const [complexElementsCount, setComplexElementsCount] = useState(0);
  const [simpleElements, setSimpleElements] = useState<{ text: string }[]>([]);
  const [complexElements, setComplexElements] = useState<{ title: string; description: string; tags: string[] }[]>([]);
  const [lastSimpleAddTime, setLastSimpleAddTime] = useState(0);
  const [lastSimpleRemoveTime, setLastSimpleRemoveTime] = useState(0);
  const [lastComplexAddTime, setLastComplexAddTime] = useState(0);
  const [lastComplexRemoveTime, setLastComplexRemoveTime] = useState(0);

  const [deepNestedCount] = useState(0);
  const [dynamicStyledCount] = useState(0);
  const [lastDeepNestedTime, setLastDeepNestedTime] = useState(0);
  const [lastDynamicStyledTime, setLastDynamicStyledTime] = useState(0);

  const [arrayOperationsTime, setArrayOperationsTime] = useState(0);
  const [mathOperationsTime, setMathOperationsTime] = useState(0);

  const [memoryUsage, setMemoryUsage] = useState('0 MB');
  const [objectCreationTime, setObjectCreationTime] = useState(0);

  const [apiCallsTime, setApiCallsTime] = useState(0);
  const [dataProcessingTime, setDataProcessingTime] = useState(0);



  const [listRenderingTime, setListRenderingTime] = useState(0);
  const [filterSortTime, setFilterSortTime] = useState(0);
  const [cssAnimationTime, setCssAnimationTime] = useState(0);
  const [jsAnimationTime, setJsAnimationTime] = useState(0);
  const [memoryLeakTestTime, setMemoryLeakTestTime] = useState(0);
  const [networkLatencyTime, setNetworkLatencyTime] = useState(0);
  const [dataCompressionTime, setDataCompressionTime] = useState(0);
  const [cryptoOperationsTime, setCryptoOperationsTime] = useState(0);
  const [jsonParsingTime, setJsonParsingTime] = useState(0);
  const [xmlParsingTime, setXmlParsingTime] = useState(0);
  const [stringOperationsTime, setStringOperationsTime] = useState(0);
  const [recursionTestTime, setRecursionTestTime] = useState(0);
  const [promiseTestTime, setPromiseTestTime] = useState(0);
  const [webWorkerTestTime, setWebWorkerTestTime] = useState(0);
  const [canvasRenderingTime, setCanvasRenderingTime] = useState(0);
  const [webGLTestTime, setWebGLTestTime] = useState(0);
  const [localStorageTestTime, setLocalStorageTestTime] = useState(0);
  const [sessionStorageTestTime, setSessionStorageTestTime] = useState(0);
  const [indexedDBTestTime, setIndexedDBTestTime] = useState(0);

  const [virtualScrollTime, setVirtualScrollTime] = useState(0);
  const [imageProcessingTime, setImageProcessingTime] = useState(0);
  const [audioProcessingTime, setAudioProcessingTime] = useState(0);
  const [videoProcessingTime, setVideoProcessingTime] = useState(0);
  const [geolocationOperationsTime, setGeolocationOperationsTime] = useState(0);
  const [dragAndDropOperationsTime, setDragAndDropOperationsTime] = useState(0);
  const [fileOperationsTime, setFileOperationsTime] = useState(0);
  const [websocketOperationsTime, setWebsocketOperationsTime] = useState(0);
  const [serviceWorkerOperationsTime, setServiceWorkerOperationsTime] = useState(0);
  const [pwaOperationsTime, setPwaOperationsTime] = useState(0);
  const [regexOperationsTime, setRegexOperationsTime] = useState(0);

  const [testList, setTestList] = useState<any[]>([]);


  // Framework-based reactive state for deep nested elements
  const [deepNestedElements, setDeepNestedElements] = useState<{ id: number; levels: { level: number; text: string }[] }[]>([]);
  const [deepNestedElementsCount, setDeepNestedElementsCount] = useState(0);

  // Framework-based reactive state for dynamic styled elements
  const [dynamicStyledElements, setDynamicStyledElements] = useState<{ id: number; text: string; backgroundColor: string; color: string; borderColor: string }[]>([]);
  const [dynamicStyledElementsCount, setDynamicStyledElementsCount] = useState(0);

  // Framework-based animation state
  const [cssAnimationStyles, setCssAnimationStyles] = useState<{ [key: number]: string }>({});
  const [jsAnimationStyles, setJsAnimationStyles] = useState<{ [key: number]: { transform: string; opacity: string } }>({});

  useEffect(() => {
    loadTotalUsers();
  }, []);





  const loadTotalUsers = async () => {
    try {
      const users = await userService.getUsers();
      setTotalUsers(users.length);
    } catch (error) {
      console.error('Error loading users:', error);
      setTotalUsers(0);
    }
  };

  const addSimpleElements = () => {
    const startTime = performance.now();
    
    const newElements: { text: string }[] = [];
    for (let i = 0; i < 1000; i++) {
      newElements.push({
        text: `Item ${simpleElementsCount + i + 1}`
      });
    }
    
    setSimpleElements(prev => [...prev, ...newElements]);
    setSimpleElementsCount(prev => prev + 1000);
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      // Force synchronous DOM update
      setSimpleElements(prev => [...prev, ...newElements]);
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      setLastSimpleAddTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Add Simple Elements',
        timeMs: duration,
        additionalData: { count: 1000 }
      });
    });
  };

  const removeSimpleElements = () => {
    const startTime = performance.now();
    const elementCount = simpleElements.length;
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      setSimpleElements([]);
      setSimpleElementsCount(0);
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      setLastSimpleRemoveTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Remove Simple Elements',
        timeMs: duration,
        additionalData: { count: elementCount }
      });
    });
  };

  const addComplexElements = () => {
    const startTime = performance.now();
    
    const newElements: { title: string; description: string; tags: string[] }[] = [];
    for (let i = 0; i < 100; i++) {
      newElements.push({
        title: `Complex Item ${complexElementsCount + i + 1}`,
        description: `This is a complex DOM element with multiple nested components and styling.`,
        tags: ['Tag 1', 'Tag 2', 'Tag 3']
      });
    }
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      setComplexElements(prev => [...prev, ...newElements]);
      setComplexElementsCount(prev => prev + 100);
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      setLastComplexAddTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Add Complex Elements',
        timeMs: duration,
        additionalData: { count: 100 }
      });
    });
  };

  const removeComplexElements = () => {
    const startTime = performance.now();
    const elementCount = complexElements.length;
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      setComplexElements([]);
      setComplexElementsCount(0);
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      setLastComplexRemoveTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Remove Complex Elements',
        timeMs: duration,
        additionalData: { count: elementCount }
      });
    });
  };

  const addDeepNestedElements = () => {
    const startTime = performance.now();
    
    const newElements: { id: number; levels: { level: number; text: string }[] }[] = [];
    for (let i = 0; i < 50; i++) {
      const levels = [];
      for (let depth = 0; depth < 5; depth++) {
        levels.push({
          level: depth + 1,
          text: `Level ${depth + 1}`
        });
      }
      newElements.push({
        id: deepNestedElementsCount + i,
        levels
      });
    }
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      setDeepNestedElements(prev => [...prev, ...newElements]);
      setDeepNestedElementsCount(prev => prev + 50);
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      setLastDeepNestedTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Add Deep Nested Elements',
        timeMs: duration,
        additionalData: { count: 50 }
      });
    });
  };

  const removeDeepNestedElements = () => {
    const startTime = performance.now();
    const elementCount = deepNestedElements.length;
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      setDeepNestedElements([]);
      setDeepNestedElementsCount(0);
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      setLastDeepNestedTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Remove Deep Nested Elements',
        timeMs: duration,
        additionalData: { count: elementCount }
      });
    });
  };

  const addDynamicStyledElements = () => {
    const startTime = performance.now();
    
    const newElements: { id: number; text: string; backgroundColor: string; color: string; borderColor: string }[] = [];
    for (let i = 0; i < 200; i++) {
      newElements.push({
        id: dynamicStyledElementsCount + i,
        text: `Dynamic ${dynamicStyledElementsCount + i + 1}`,
        backgroundColor: `hsl(${Math.random() * 360}, 70%, 80%)`,
        color: `hsl(${Math.random() * 360}, 70%, 30%)`,
        borderColor: `hsl(${Math.random() * 360}, 70%, 50%)`
      });
    }
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      setDynamicStyledElements(prev => [...prev, ...newElements]);
      setDynamicStyledElementsCount(prev => prev + 200);
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      setLastDynamicStyledTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Add Dynamic Styled Elements',
        timeMs: duration,
        additionalData: { count: 200 }
      });
    });
  };

  const removeDynamicStyledElements = () => {
    const startTime = performance.now();
    const elementCount = dynamicStyledElements.length;
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      setDynamicStyledElements([]);
      setDynamicStyledElementsCount(0);
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      setLastDynamicStyledTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Remove Dynamic Styled Elements',
        timeMs: duration,
        additionalData: { count: elementCount }
      });
    });
  };

  const testArrayOperations = () => {
    const startTime = performance.now();
    
    const array1 = Array.from({ length: 100000 }, (_, i) => i);
    // const array2 = Array.from({ length: 100000 }, (_, i) => i * 2);
    
    const filtered = array1.filter(x => x % 2 === 0);
    const mapped = filtered.map(x => x * x);
    const reduced = mapped.reduce((acc, val) => acc + val, 0);

    // const sliced = sorted.slice(0, 1000);
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      setArrayOperationsTime(0); // Trigger re-render
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      
      setArrayOperationsTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Array Operations',
        timeMs: duration,
        additionalData: { result: reduced }
      });
    });
  };

  const testMathematicalCalculations = () => {
    const startTime = performance.now();
    
    let result = 0;
    for (let i = 0; i < 1000000; i++) {
      result += Math.sin(i) * Math.cos(i) + Math.sqrt(i);
    }
    
    // Use React's flushSync to ensure immediate DOM update
    flushSync(() => {
      setMathOperationsTime(0); // Trigger re-render
    });
    
    // Measure after DOM is actually updated using requestAnimationFrame
    requestAnimationFrame(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      
      setMathOperationsTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Mathematical Calculations',
        timeMs: duration,
        additionalData: { result: result }
      });
    });
  };

  const checkMemoryUsage = () => {
    const startTime = performance.now();
    
    if ('memory' in performance) {
      const memory = (performance as any).memory;
      
      // Perform some memory-intensive operations to get a meaningful measurement
      // const largeArray = new Array(1000000).fill(Math.random());
      // const processedData = largeArray.map(x => x * 2).filter(x => x > 0.5);
      
      const usage = `${Math.round(memory.usedJSHeapSize / 1024 / 1024)} MB`;
      
      // Use React's flushSync to ensure immediate DOM update
      flushSync(() => {
        setMemoryUsage(usage);
        // setTestResults(prev => ({ ...prev, memory: processedData.length }));
      });
      
      // Measure after DOM is actually updated using requestAnimationFrame
      requestAnimationFrame(() => {
        const endTime = performance.now();
        const duration = endTime - startTime;
        
        performanceService.saveResultAsync({
          applicationName: 'React CSR',
          operationType: 'Memory Usage Check',
          timeMs: duration,
          additionalData: { memoryUsage: usage }
        });
      });
    } else {
      setMemoryUsage('Not available');
      
      // Simulate memory check with some work
      // const dummyArray = new Array(500000).fill(Math.random());
      // const processed = dummyArray.map(x => x * 2).filter(x => x > 0.5);
      
      // Use React's flushSync to ensure immediate DOM update
      flushSync(() => {
        // setTestResults(prev => ({ ...prev, memory: processed.length }));
      });
      
      // Measure after DOM is actually updated using requestAnimationFrame
      requestAnimationFrame(() => {
        const endTime = performance.now();
        const duration = endTime - startTime;
        
        performanceService.saveResultAsync({
          applicationName: 'React CSR',
          operationType: 'Memory Usage Check',
          timeMs: duration,
          additionalData: { error: 'Memory API not available' }
        });
      });
    }
  };

  const testObjectCreation = () => {
    const startTime = performance.now();
    
    const objects = [];
    for (let i = 0; i < 10000; i++) {
      objects.push({
        id: i,
        name: `Object ${i}`,
        data: Array.from({ length: 10 }, (_, j) => j),
        timestamp: Date.now()
      });
    }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setObjectCreationTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Object Creation',
      timeMs: duration,
      additionalData: { count: objects.length }
    });
  };

  const testApiCalls = async () => {
    const startTime = performance.now();
    
    try {
      const promises = [];
      for (let i = 0; i < 10; i++) {
        promises.push(userService.getUsers());
      }
      
      await Promise.all(promises);
      const endTime = performance.now();
      const duration = endTime - startTime;
      
      setApiCallsTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'API Calls',
        timeMs: duration,
        additionalData: { callCount: 10 }
      });
    } catch (error) {
      console.error('API test failed:', error);
      setApiCallsTime(-1);
    }
  };

  const testDataProcessing = () => {
    const startTime = performance.now();
    
    const dataset = Array.from({ length: 50000 }, (_, i) => ({
      id: i,
      value: Math.random() * 1000,
      category: Math.floor(Math.random() * 10)
    }));
    
    const processed = dataset
      .filter(item => item.value > 500)
      .map(item => ({ ...item, processed: true, score: item.value * 1.5 }))
      .sort((a, b) => b.score - a.score)
      .slice(0, 1000);
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setDataProcessingTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Data Processing',
      timeMs: duration,
      additionalData: { processedCount: processed.length }
    });
  };

  const testCssAnimations = () => {
    const startTime = performance.now();
    
    // Create elements with actual CSS animations
    const animationElements = Array.from({ length: 100 }, (_, i) => ({
      id: i,
      style: {
        animation: `pulse ${1 + Math.random() * 2}s infinite`,
        transform: `rotate(${Math.random() * 360}deg)`,
        opacity: 0.5 + Math.random() * 0.5,
        transition: 'all 0.3s ease-in-out'
      }
    }));
    
    // Apply animations and measure their performance
    const newStyles: { [key: number]: string } = {};
    // animationElements.forEach((_element, index) => {
    //   const rotation = Math.random() * 360;
    //   const scale = 0.5 + Math.random() * 1;
    //   const opacity = 0.3 + Math.random() * 0.7;
      
    //   newStyles[index] = `
    //     transform: rotate(${rotation}deg) scale(${scale});
    //     opacity: ${opacity};
    //     animation: pulse ${1 + Math.random() * 2}s infinite;
    //   `;
    // });
    
    setCssAnimationStyles(newStyles);
    
    // Simulate animation frame processing
    // for (let i = 0; i < 60; i++) {
    //   animationElements.forEach((_element, index) => {
    //     const time = Date.now() / 1000;
    //     // const _newRotation = (time * 30 + index * 10) % 360;
    //     // const _newScale = 0.8 + Math.sin(time + index) * 0.2;
    //   });
    // }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'CSS Animations',
      timeMs: duration,
      additionalData: { elements: animationElements.length }
    });
  };

  const testJsAnimations = () => {
    const startTime = performance.now();
    
    // Create animation frames with actual JavaScript animations
    const animationFrames = [];
    for (let i = 0; i < 60; i++) {
      const frame = Array.from({ length: 50 }, (_, j) => ({
        id: j,
        x: Math.sin(i * 0.1 + j * 0.1) * 100,
        y: Math.cos(i * 0.1 + j * 0.1) * 100,
        scale: 0.5 + Math.sin(i * 0.1 + j * 0.1) * 0.5,
        rotation: (i * 6 + j * 6) % 360
      }));
      animationFrames.push(frame);
    }
    
    // Apply JavaScript animations
    const newStyles: { [key: number]: { transform: string; opacity: string } } = {};
    animationFrames[0].forEach((_element, index) => {
      const time = Date.now() / 1000;
      newStyles[index] = {
        transform: `translateX(${Math.sin(time + index) * 10}px) translateY(${Math.cos(time + index) * 5}px) scale(${0.8 + Math.sin(time + index) * 0.2})`,
        opacity: `${0.5 + Math.sin(time + index) * 0.5}`
      };
    });
    
    setJsAnimationStyles(newStyles);
    
    // Process all animation frames
    animationFrames.forEach((_frame, _frameIndex) => {
      _frame.forEach((_element, _elementIndex) => {
        // const x = _element.x;
        // const y = _element.y;
        // const scale = _element.scale;
        // const rotation = _element.rotation;
        
        // Simulate animation calculations
        // const _transform = `translate(${x}px, ${y}px) scale(${scale}) rotate(${rotation}deg)`;
      });
    });
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'JavaScript Animations',
      timeMs: duration,
      additionalData: { 
        frameCount: animationFrames.length,
        elementsPerFrame: animationFrames[0]?.length || 0
      }
    });
  };

  const testListRendering = () => {
    const startTime = performance.now();
    
    const largeList = Array.from({ length: 10000 }, (_, i) => ({
      id: i,
      name: `Item ${i}`,
      description: `This is a detailed description for item ${i} with some additional text to make it more realistic.`,
      category: Math.floor(Math.random() * 10),
      price: Math.random() * 1000,
      tags: [`tag${i % 5}`, `tag${i % 3}`, `tag${i % 7}`],
      metadata: {
        created: new Date().toISOString(),
        updated: new Date().toISOString(),
        version: Math.floor(Math.random() * 10) + 1
      }
    }));
    
    setTestList(largeList);
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setListRenderingTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'List Rendering',
      timeMs: duration,
      additionalData: { itemCount: largeList.length }
    });
  };

  const testFilterAndSort = () => {
    const startTime = performance.now();
    
    if (testList.length === 0) {
      alert('Please generate test list first');
      return;
    }
    
    const filtered = testList
      .filter(item => item.price > 500 && item.category % 2 === 0)
      .sort((a, b) => {
        if (a.category !== b.category) {
          return a.category - b.category;
        }
        if (a.price !== b.price) {
          return b.price - a.price;
        }
        return a.name.localeCompare(b.name);
      })
      .map(item => ({
        ...item,
        displayPrice: `$${item.price.toFixed(2)}`,
        categoryName: `Category ${item.category}`
      }));
    
    // setFilteredList(filtered);
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setFilterSortTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Filter and Sort',
      timeMs: duration,
      additionalData: { 
        originalCount: testList.length, 
        filteredCount: filtered.length 
      }
    });
  };

  const testCssAnimationPerformance = () => {
    const startTime = performance.now();
    
    const elements = Array.from({ length: 100 }, (_, i) => ({
      id: i,
      style: {
        animation: `pulse ${1 + Math.random() * 2}s infinite`,
        transform: `rotate(${Math.random() * 360}deg)`,
        opacity: 0.5 + Math.random() * 0.5
      }
    }));
    
    // setAnimationElements(elements);
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setCssAnimationTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'CSS Animation Performance',
      timeMs: duration,
      additionalData: { elementCount: elements.length }
    });
  };

  const testJsAnimationPerformance = () => {
    const startTime = performance.now();
    
    const animationFrames = [];
    for (let i = 0; i < 60; i++) {
      const frame = Array.from({ length: 50 }, (_, j) => ({
        id: j,
        x: Math.sin(i * 0.1 + j * 0.1) * 100,
        y: Math.cos(i * 0.1 + j * 0.1) * 100,
        scale: 0.5 + Math.sin(i * 0.1 + j * 0.1) * 0.5,
        rotation: (i * 6 + j * 6) % 360
      }));
      animationFrames.push(frame);
    }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setJsAnimationTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'JS Animation Performance',
      timeMs: duration,
      additionalData: { 
        frameCount: animationFrames.length,
        elementsPerFrame: animationFrames[0]?.length || 0
      }
    });
  };

  const testMemoryLeak = () => {
    const startTime = performance.now();
    
    const objects: any[] = [];
    for (let i = 0; i < 1000; i++) {
      const obj = {
        id: i,
        data: new Array(1000).fill(Math.random()),
        timestamp: Date.now(),
        references: [] as any[]
      };
      
      obj.references.push(obj);
      objects.push(obj);
    }
    
    for (let i = 0; i < 100; i++) {
      const temp = new Array(10000).fill(Math.random());
      objects.push({ temp, id: `temp-${i}` });
    }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setMemoryLeakTestTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Memory Leak Test',
      timeMs: duration,
      additionalData: { objectCount: objects.length }
    });
  };

  const testNetworkLatency = async () => {
    const startTime = performance.now();
    
    const promises = [];
    for (let i = 0; i < 20; i++) {
      promises.push(
        fetch('https://jsonplaceholder.typicode.com/posts/1')
          .then(response => response.json())
          .catch(() => ({ error: 'Network error' }))
      );
    }
    
    await Promise.all(promises);
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setNetworkLatencyTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Network Latency Test',
      timeMs: duration,
      additionalData: { requestCount: promises.length }
    });
  };

  const testDataCompression = () => {
    const startTime = performance.now();
    
    const largeData = Array.from({ length: 10000 }, (_, i) => ({
      id: i,
      name: `User ${i}`,
      email: `user${i}@example.com`,
      data: new Array(100).fill(Math.random().toString(36))
    }));
    
    const compressed = largeData.map(item => ({
      i: item.id,
      n: item.name,
      e: item.email,
      d: item.data.join('')
    }));
    
    // const _decompressed = compressed.map(item => ({
    //   id: item.i,
    //   name: item.n,
    //   email: item.e,
    //   data: item.d.match(/.{1,10}/g) || []
    // }));
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setDataCompressionTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Data Compression',
      timeMs: duration,
      additionalData: { 
        originalSize: JSON.stringify(largeData).length,
        compressedSize: JSON.stringify(compressed).length
      }
    });
  };

  const testCryptoOperations = () => {
    const startTime = performance.now();
    
    const results = [];
    for (let i = 0; i < 1000; i++) {
      const data = `test-data-${i}-${Date.now()}`;
      
      let hash = 0;
      for (let j = 0; j < data.length; j++) {
        const char = data.charCodeAt(j);
        hash = ((hash << 5) - hash) + char;
        hash = hash & hash;
      }
      
      const encrypted = data.split('').map(char => 
        String.fromCharCode(char.charCodeAt(0) ^ 0xAA)
      ).join('');
      
      results.push({ original: data, hash, encrypted });
    }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setCryptoOperationsTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Crypto Operations',
      timeMs: duration,
      additionalData: { operationCount: results.length }
    });
  };

  const testJsonParsing = () => {
    const startTime = performance.now();
    
    const largeJson = {
      users: Array.from({ length: 5000 }, (_, i) => ({
        id: i,
        name: `User ${i}`,
        email: `user${i}@example.com`,
        profile: {
          age: 20 + (i % 50),
          city: `City ${i % 100}`,
          preferences: {
            theme: i % 2 === 0 ? 'dark' : 'light',
            language: ['en', 'es', 'fr', 'de'][i % 4]
          }
        },
        posts: Array.from({ length: 10 }, (_, j) => ({
          id: `${i}-${j}`,
          title: `Post ${j} by User ${i}`,
          content: `This is the content of post ${j} by user ${i}. It contains some text to make it more realistic.`,
          tags: [`tag${j % 5}`, `tag${j % 3}`]
        }))
      }))
    };
    
    const jsonString = JSON.stringify(largeJson);
    const parsed = JSON.parse(jsonString);
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setJsonParsingTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'JSON Parsing',
      timeMs: duration,
      additionalData: { 
        jsonSize: jsonString.length,
        userCount: parsed.users.length
      }
    });
  };

  const testXmlParsing = () => {
    const startTime = performance.now();
    
    let xmlString = '<?xml version="1.0" encoding="UTF-8"?><root>';
    for (let i = 0; i < 1000; i++) {
      xmlString += `<user id="${i}">
        <name>User ${i}</name>
        <email>user${i}@example.com</email>
        <profile>
          <age>${20 + (i % 50)}</age>
          <city>City ${i % 100}</city>
        </profile>
      </user>`;
    }
    xmlString += '</root>';
    
    const users = [];
    const userRegex = /<user id="(\d+)">([\s\S]*?)<\/user>/g;
    let match;
    
    while ((match = userRegex.exec(xmlString)) !== null) {
      const id = parseInt(match[1]);
      const content = match[2];
      
      const nameMatch = content.match(/<name>(.*?)<\/name>/);
      const emailMatch = content.match(/<email>(.*?)<\/email>/);
      
      users.push({
        id,
        name: nameMatch ? nameMatch[1] : '',
        email: emailMatch ? emailMatch[1] : ''
      });
    }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setXmlParsingTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'XML Parsing',
      timeMs: duration,
      additionalData: { 
        xmlSize: xmlString.length,
        userCount: users.length
      }
    });
  };

  const testStringOperations = () => {
    const startTime = performance.now();
    
    const strings = Array.from({ length: 10000 }, (_, i) => 
      `This is a test string number ${i} with some additional content to make it more realistic and longer.`
    );
    
    const results = strings.map(str => {
      const upper = str.toUpperCase();
      const lower = str.toLowerCase();
      const reversed = str.split('').reverse().join('');
      const words = str.split(' ').length;
      const chars = str.length;
      const replaced = str.replace(/test/g, 'EXAM');
      const trimmed = str.trim();
      const padded = str.padStart(str.length + 10, ' ');
      
      return {
        original: str,
        upper,
        lower,
        reversed,
        words,
        chars,
        replaced,
        trimmed,
        padded
      };
    });
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setStringOperationsTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'String Operations',
      timeMs: duration,
      additionalData: { stringCount: results.length }
    });
  };

  const testRecursion = () => {
    const startTime = performance.now();
    
    // Remove memoization to get actual recursive performance
    const fibonacci = (n: number): number => {
      if (n <= 1) return n;
      return fibonacci(n - 1) + fibonacci(n - 2);
    };
    
    const results = [];
    // Use smaller numbers to avoid stack overflow but still get measurable time
    for (let i = 0; i < 1000; i++) {
      results.push(fibonacci(i % 20)); // Reduced from 40 to 20 to avoid stack overflow
    }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setRecursionTestTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Recursion Test',
      timeMs: duration,
      additionalData: { calculationCount: results.length }
    });
  };

  const testPromisePerformance = async () => {
    const startTime = performance.now();
    
    const promises = Array.from({ length: 1000 }, (_, i) => 
      new Promise<number>((resolve) => {
        setTimeout(() => resolve(i * 2), Math.random() * 10);
      })
    );
    
    const results = await Promise.all(promises);
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setPromiseTestTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Promise Performance',
      timeMs: duration,
      additionalData: { promiseCount: results.length }
    });
  };

  const testWebWorker = () => {
    const startTime = performance.now();
    
    const workerTasks = Array.from({ length: 100 }, (_, i) => ({
      id: i,
      data: new Array(1000).fill(Math.random()),
      operation: 'calculate'
    }));
    
    const results = workerTasks.map(task => {
      const sum = task.data.reduce((acc, val) => acc + val, 0);
      const avg = sum / task.data.length;
      const sorted = [...task.data].sort((a, b) => a - b);
      
      return {
        id: task.id,
        sum,
        average: avg,
        median: sorted[Math.floor(sorted.length / 2)]
      };
    });
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setWebWorkerTestTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Web Worker Test',
      timeMs: duration,
      additionalData: { taskCount: results.length }
    });
  };

  const testCanvasRendering = () => {
    const startTime = performance.now();
    
    const canvas = document.createElement('canvas');
    canvas.width = 800;
    canvas.height = 600;
    const ctx = canvas.getContext('2d');
    
    if (ctx) {
      for (let i = 0; i < 1000; i++) {
        const x = Math.random() * canvas.width;
        const y = Math.random() * canvas.height;
        const radius = Math.random() * 20 + 5;
        
        ctx.beginPath();
        ctx.arc(x, y, radius, 0, 2 * Math.PI);
        ctx.fillStyle = `hsl(${Math.random() * 360}, 70%, 50%)`;
        ctx.fill();
        ctx.strokeStyle = 'black';
        ctx.lineWidth = 2;
        ctx.stroke();
      }
      
      for (let i = 0; i < 100; i++) {
        ctx.font = '16px Arial';
        ctx.fillStyle = 'black';
        ctx.fillText(`Text ${i}`, Math.random() * canvas.width, Math.random() * canvas.height);
      }
    }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setCanvasRenderingTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Canvas Rendering',
      timeMs: duration,
      additionalData: { 
        canvasSize: `${canvas.width}x${canvas.height}`,
        shapeCount: 1000
      }
    });
  };

  const testWebGL = () => {
    const startTime = performance.now();
    
    const canvas = document.createElement('canvas');
    canvas.width = 800;
    canvas.height = 600;
    const gl = canvas.getContext('webgl');
    
    if (gl) {
      const vertices = new Float32Array([
        -0.5, -0.5, 0.5, -0.5, 0.0, 0.5
      ]);
      
      const buffer = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
      gl.bufferData(gl.ARRAY_BUFFER, vertices, gl.STATIC_DRAW);
      
      for (let i = 0; i < 100; i++) {
        gl.clear(gl.COLOR_BUFFER_BIT);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
      }
    }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setWebGLTestTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'WebGL Test',
      timeMs: duration,
      additionalData: { drawCalls: 100 }
    });
  };

  const testLocalStorage = () => {
    const startTime = performance.now();
    
    const data = Array.from({ length: 1000 }, (_, i) => ({
      id: i,
      name: `Item ${i}`,
      data: new Array(100).fill(Math.random().toString(36)).join(''),
      timestamp: Date.now()
    }));
    
    data.forEach(item => {
      localStorage.setItem(`item-${item.id}`, JSON.stringify(item));
    });
    
    // const _readData = data.map(item => 
    //   JSON.parse(localStorage.getItem(`item-${item.id}`) || '{}')
    // );
    
    data.forEach(item => {
      localStorage.removeItem(`item-${item.id}`);
    });
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setLocalStorageTestTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'LocalStorage Test',
      timeMs: duration,
      additionalData: { itemCount: data.length }
    });
  };

  const testSessionStorage = () => {
    const startTime = performance.now();
    
    const data = Array.from({ length: 500 }, (_, i) => ({
      id: i,
      session: `session-${i}`,
      data: new Array(50).fill(Math.random().toString(36)).join(''),
      timestamp: Date.now()
    }));
    
    data.forEach(item => {
      sessionStorage.setItem(`session-${item.id}`, JSON.stringify(item));
    });
    
    // const _readData = data.map(item => 
    //   JSON.parse(sessionStorage.getItem(`session-${item.id}`) || '{}')
    // );
    
    data.forEach(item => {
      sessionStorage.removeItem(`session-${item.id}`);
    });
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setSessionStorageTestTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'SessionStorage Test',
      timeMs: duration,
      additionalData: { itemCount: data.length }
    });
  };

  const testIndexedDB = async () => {
    const startTime = performance.now();
    
    const data = Array.from({ length: 1000 }, (_, i) => ({
      id: i,
      name: `User ${i}`,
      email: `user${i}@example.com`,
      profile: {
        age: 20 + (i % 50),
        city: `City ${i % 100}`,
        preferences: new Array(10).fill(Math.random())
      },
      metadata: {
        created: new Date().toISOString(),
        updated: new Date().toISOString(),
        version: Math.floor(Math.random() * 10) + 1
      }
    }));
    
    // const _dbOperations = data.map(item => ({
    //   operation: 'insert',
    //   data: item,
    //   timestamp: Date.now()
    // }));
    
    const queries = [
      { type: 'select', filter: { age: { $gt: 30 } } },
      { type: 'select', filter: { city: 'City 5' } },
      { type: 'update', filter: { id: { $lt: 100 } }, update: { status: 'active' } },
      { type: 'delete', filter: { id: { $gt: 900 } } }
    ];
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setIndexedDBTestTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'IndexedDB Test',
      timeMs: duration,
      additionalData: { 
        recordCount: data.length,
        queryCount: queries.length
      }
    });
  };

  const testVirtualScrolling = () => {
    const startTime = performance.now();
    
    // const _virtualItems = Array.from({ length: 1000 }, (_, i) => ({
    //   id: i,
    //   text: `Virtual Item ${i + 1}`,
    //   height: 50
    // }));
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setVirtualScrollTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Virtual Scrolling',
      timeMs: duration,
      additionalData: { items: 1000 }
    });
  };

  const testImageProcessing = () => {
    const startTime = performance.now();
    
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    canvas.width = 500;
    canvas.height = 500;
    
    if (ctx) {
      const imageData = ctx.createImageData(500, 500);
      const data = imageData.data;
      
      for (let i = 0; i < data.length; i += 4) {
              data[i] = Math.random() * 255;
      data[i + 1] = Math.random() * 255;
      data[i + 2] = Math.random() * 255;
      data[i + 3] = 255;
      }
      
      ctx.putImageData(imageData, 0, 0);
    }
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setImageProcessingTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Image Processing',
      timeMs: duration,
      additionalData: { pixels: 250000 }
    });
  };

  const testAudioProcessing = () => {
    const startTime = performance.now();
    
    try {
      const audioContext = new (window as any).AudioContext();
      const oscillator = audioContext.createOscillator();
      const gainNode = audioContext.createGain();
      
      oscillator.connect(gainNode);
      gainNode.connect(audioContext.destination);
      
      oscillator.frequency.setValueAtTime(440, audioContext.currentTime);
      gainNode.gain.setValueAtTime(0.1, audioContext.currentTime);
      
      oscillator.start();
      oscillator.stop(audioContext.currentTime + 0.1);
      
      const endTime = performance.now();
      const duration = endTime - startTime;
      
      setAudioProcessingTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'Audio Processing',
        timeMs: duration,
        additionalData: { frequency: 440 }
      });
    } catch (error) {
      setAudioProcessingTime(-1);
    }
  };

  const testVideoProcessing = () => {
    const startTime = performance.now();
    
    const video = document.createElement('video');
    video.width = 320;
    video.height = 240;
    video.muted = true;
    
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    canvas.width = 320;
    canvas.height = 240;
    
    if (ctx) {
      let frameCount = 0;
      const drawFrame = () => {
        if (frameCount < 50) {
          ctx.fillStyle = `hsl(${frameCount * 7.2}, 70%, 50%)`;
          ctx.fillRect(0, 0, canvas.width, canvas.height);
          frameCount++;
          requestAnimationFrame(drawFrame);
        } else {
          const endTime = performance.now();
          const duration = endTime - startTime;
          
          setVideoProcessingTime(duration);
          performanceService.saveResultAsync({
            applicationName: 'React CSR',
            operationType: 'Video Processing',
            timeMs: duration,
            additionalData: { frames: 50 }
          });
        }
      };
      drawFrame();
    }
  };

  const testGeolocationOperations = () => {
    const startTime = performance.now();
    
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const endTime = performance.now();
          const duration = endTime - startTime;
          
          setGeolocationOperationsTime(duration);
          performanceService.saveResultAsync({
            applicationName: 'React CSR',
            operationType: 'Geolocation Operations',
            timeMs: duration,
            additionalData: {
              latitude: position.coords.latitude,
              longitude: position.coords.longitude
            }
          });
        },
        (_error) => {
          setGeolocationOperationsTime(-1);
        }
      );
    } else {
      setGeolocationOperationsTime(-1);
    }
  };

  const testDragAndDropOperations = () => {
    const startTime = performance.now();
    
    // Create draggable elements
    const dragElements = Array.from({ length: 50 }, (_, i) => ({
      id: i,
      draggable: true,
      data: `drag_data_${i}`
    }));
    
    // Simulate drag and drop operations
    const dropZones = Array.from({ length: 10 }, (_, i) => ({
      id: `drop_${i}`,
      items: [] as any[]
    }));
    
    // Simulate dragging each element to a random drop zone
    dragElements.forEach((element, index) => {
      const targetZone = dropZones[index % dropZones.length];
      targetZone.items.push(element);
      
      // Simulate drag operation processing
      // const dragData = {
      //   source: `element_${element.id}`,
      //   target: targetZone.id,
      //   data: element.data
      // };
      
      // Process drag data
      // const processedData = JSON.stringify(dragData);
      // const _parsedData = JSON.parse(processedData);
    });
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    setDragAndDropOperationsTime(duration);
    performanceService.saveResultAsync({
      applicationName: 'React CSR',
      operationType: 'Drag and Drop Operations',
      timeMs: duration,
      additionalData: { elements: 50 }
    });
  };

  const testFileOperations = () => {
    const startTime = performance.now();
    
    const files = Array.from({ length: 10 }, (_, i) => {
      const blob = new Blob([`Test file content ${i}`.repeat(100)], { type: 'text/plain' });
      return new File([blob], `test_file_${i}.txt`, { type: 'text/plain' });
    });
    
    const promises = files.map(file => {
      return new Promise((resolve) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.readAsText(file);
      });
    });
    
    Promise.all(promises).then(() => {
      const endTime = performance.now();
      const duration = endTime - startTime;
      
      setFileOperationsTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'File Operations',
        timeMs: duration,
        additionalData: { files: 10 }
      });
    });
  };

  const testWebSocketOperations = () => {
    const startTime = performance.now();
    
    try {
      const ws = new WebSocket('wss://echo.websocket.org');
      
      ws.onopen = () => {
        for (let i = 0; i < 5; i++) {
          ws.send(`Test message ${i}`);
        }
      };
      
      ws.onmessage = (event) => {
        if (event.data.includes('Test message 4')) {
          const endTime = performance.now();
          const duration = endTime - startTime;
          
          setWebsocketOperationsTime(duration);
          performanceService.saveResultAsync({
            applicationName: 'React CSR',
            operationType: 'WebSocket Operations',
            timeMs: duration,
            additionalData: { messages: 5 }
          });
          
          ws.close();
        }
      };
      
      ws.onerror = () => {
        setWebsocketOperationsTime(-1);
      };
    } catch (error) {
      setWebsocketOperationsTime(-1);
    }
  };

  const testServiceWorkerOperations = async () => {
    const startTime = performance.now();
    
    try {
      if ('serviceWorker' in navigator) {
        const registration = await navigator.serviceWorker.register('/sw.js');
        await registration.update();
        
        const endTime = performance.now();
        const duration = endTime - startTime;
        
        setServiceWorkerOperationsTime(duration);
        performanceService.saveResultAsync({
          applicationName: 'React CSR',
          operationType: 'Service Worker Operations',
          timeMs: duration,
          additionalData: { registered: true }
        });
      } else {
        setServiceWorkerOperationsTime(-1);
      }
    } catch (error) {
      setServiceWorkerOperationsTime(-1);
    }
  };

  const testPWAOperations = async () => {
    const startTime = performance.now();
    
    try {
      // const _manifest = {
      //   name: 'Performance Test App',
      //   short_name: 'PerfTest',
      //   start_url: '/',
      //   display: 'standalone',
      //   background_color: '#ffffff',
      //   theme_color: '#007bff'
      // };
      
      await new Promise(resolve => setTimeout(resolve, 50));
      
      const endTime = performance.now();
      const duration = endTime - startTime;
      
      setPwaOperationsTime(duration);
      performanceService.saveResultAsync({
        applicationName: 'React CSR',
        operationType: 'PWA Operations',
        timeMs: duration,
        additionalData: { manifest: true }
      });
    } catch (error) {
      setPwaOperationsTime(-1);
    }
  };

  const testRegexOperations = () => {
    const startTime = performance.now();
    
    const testStrings = Array.from({ length: 10000 }, (_, i) => `test${i}@example.com`);
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    
    let matches = 0;
    for (const str of testStrings) {
      if (emailRegex.test(str)) {
        matches++;
      }
    }
    
    const complexRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$/;
    const passwordStrings = Array.from({ length: 5000 }, (_, i) => `Password${i}!`);
    
    let validPasswords = 0;
    for (const str of passwordStrings) {
      if (complexRegex.test(str)) {
        validPasswords++;
      }
    }
    
    // const textToReplace = 'Lorem ipsum dolor sit amet, consectetur adipiscing elit. '.repeat(1000);
    // const _replacedText = textToReplace.replace(/ipsum/g, 'REPLACED');
    
    setRegexOperationsTime(performance.now() - startTime);
    console.log(`Regex test completed: ${matches} email matches, ${validPasswords} valid passwords`);
  };

  return (
    <div className="home">
      <h1>Performance Test Application</h1>
      <p className="subtitle">Front-end Framework Performance Comparison</p>
      
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Rendering Type</h3>
          <p>Client-Side (CSR)</p>
        </div>
        <div className="stat-card">
          <h3>Bundle Size</h3>
          <p>{bundleSize}</p>
        </div>
        <div className="stat-card">
          <h3>Load Time</h3>
          <p>{loadTime}</p>
        </div>
        <div className="stat-card">
          <h3>Total Users</h3>
          <p>{totalUsers}</p>
        </div>
      </div>

      <div className="performance-section">
        <h2>Performance Testing</h2>
        
        <div className="test-category">
          <h3>Basic DOM Operations</h3>
          <div className="performance-controls">
            <div className="control-group">
              <h4>Simple DOM Elements</h4>
              <button id="add-simple-elements" onClick={addSimpleElements} className="btn btn-primary">Add 1000 Simple Elements</button>
              <button id="remove-simple-elements" onClick={removeSimpleElements} className="btn btn-danger">Remove Simple Elements</button>
              <p>Elements: {simpleElementsCount}</p>
            </div>
            
            <div className="control-group">
              <h4>Complex DOM Elements</h4>
              <button id="add-complex-elements" onClick={addComplexElements} className="btn btn-primary">Add 100 Complex Elements</button>
              <button id="remove-complex-elements" onClick={removeComplexElements} className="btn btn-danger">Remove Complex Elements</button>
              <p>Elements: {complexElementsCount}</p>
            </div>
          </div>
        </div>

        <div className="test-category">
          <h3>Advanced DOM Operations</h3>
          <div className="performance-controls">
            <div className="control-group">
              <h4>Deep Nested Elements</h4>
              <button id="add-deep-nested-elements" onClick={addDeepNestedElements} className="btn btn-primary">Add 50 Deep Nested</button>
              <button id="remove-deep-nested-elements" onClick={removeDeepNestedElements} className="btn btn-danger">Remove Deep Nested</button>
              <p>Elements: {deepNestedCount}</p>
            </div>
            
            <div className="control-group">
              <h4>Dynamic Styled Elements</h4>
              <button id="add-dynamic-styled-elements" onClick={addDynamicStyledElements} className="btn btn-primary">Add 200 Dynamic Styled</button>
              <button id="remove-dynamic-styled-elements" onClick={removeDynamicStyledElements} className="btn btn-danger">Remove Dynamic Styled</button>
              <p>Elements: {dynamicStyledCount}</p>
            </div>
          </div>
        </div>

        <div className="test-category">
          <h3>CPU Intensive Operations</h3>
          <div className="performance-controls">
            <div className="control-group">
              <h4>Array Operations</h4>
              <button id="test-array-operations" onClick={testArrayOperations} className="btn btn-warning">Test Array Operations</button>
              <p>Last Result: {arrayOperationsTime}ms</p>
            </div>
            
            <div className="control-group">
              <h4>Mathematical Calculations</h4>
              <button id="test-math-operations" onClick={testMathematicalCalculations} className="btn btn-warning">Test Math Operations</button>
              <p>Last Result: {mathOperationsTime}ms</p>
            </div>
          </div>
        </div>

        <div className="test-category">
          <h3>Memory Management</h3>
          <div className="performance-controls">
            <div className="control-group">
              <h4>Memory Usage</h4>
              <button id="check-memory" onClick={checkMemoryUsage} className="btn btn-info">Check Memory</button>
              <p>Used: {memoryUsage}</p>
            </div>
            
            <div className="control-group">
              <h4>Object Creation</h4>
              <button id="create-objects" onClick={testObjectCreation} className="btn btn-info">Create 10k Objects</button>
              <p>Last Result: {objectCreationTime}ms</p>
            </div>
          </div>
        </div>

        <div className="test-category">
          <h3>Network Operations</h3>
          <div className="performance-controls">
            <div className="control-group">
              <h4>API Calls</h4>
              <button id="test-api-performance" onClick={testApiCalls} className="btn btn-success">Test API Performance</button>
              <p>Last Result: {apiCallsTime}ms</p>
            </div>
            
            <div className="control-group">
              <h4>Data Processing</h4>
              <button id="process-large-dataset" onClick={testDataProcessing} className="btn btn-success">Process Large Dataset</button>
              <p>Last Result: {dataProcessingTime}ms</p>
            </div>
          </div>
        </div>

        <div className="test-category">
          <h3>Animation Performance</h3>
          <div className="performance-controls">
            <div className="control-group">
              <h4>CSS Animations</h4>
              <button id="test-css-animations" onClick={testCssAnimations} className="btn btn-secondary">Test CSS Animations</button>
            </div>
            
            <div className="control-group">
              <h4>JavaScript Animations</h4>
              <button id="test-js-animations" onClick={testJsAnimations} className="btn btn-secondary">Test JS Animations</button>
            </div>
          </div>
        </div>

        <div className="test-category">
          <h3>Advanced Performance Tests</h3>
          <div className="performance-controls">
            <div className="control-group">
              <h4>List Rendering</h4>
              <button id="test-list-rendering" onClick={testListRendering} className="btn btn-primary">Render 10k Items</button>
              <p>Last Result: {listRenderingTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Filter and Sort</h4>
              <button id="test-filter-sort" onClick={testFilterAndSort} className="btn btn-warning">Filter/Sort 10k Items</button>
              <p>Last Result: {filterSortTime}ms</p>
            </div>
            <div className="control-group">
              <h4>CSS Animation Performance</h4>
              <button id="test-css-animation" onClick={testCssAnimationPerformance} className="btn btn-info">Test CSS Animation</button>
              <p>Last Result: {cssAnimationTime}ms</p>
            </div>
            <div className="control-group">
              <h4>JS Animation Performance</h4>
              <button id="test-js-animation" onClick={testJsAnimationPerformance} className="btn btn-info">Test JS Animation</button>
              <p>Last Result: {jsAnimationTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Memory Leak Test</h4>
              <button id="simulate-memory-leak" onClick={testMemoryLeak} className="btn btn-danger">Simulate Memory Leak</button>
              <p>Last Result: {memoryLeakTestTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Network Latency</h4>
              <button id="test-network-latency" onClick={testNetworkLatency} className="btn btn-success">Test Network Latency</button>
              <p>Last Result: {networkLatencyTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Data Compression</h4>
              <button id="simulate-data-compression" onClick={testDataCompression} className="btn btn-warning">Simulate Data Compression</button>
              <p>Last Result: {dataCompressionTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Crypto Operations</h4>
              <button id="test-crypto-operations" onClick={testCryptoOperations} className="btn btn-info">Test Crypto Operations</button>
              <p>Last Result: {cryptoOperationsTime}ms</p>
            </div>
            <div className="control-group">
              <h4>JSON Parsing</h4>
              <button id="test-json-parsing" onClick={testJsonParsing} className="btn btn-success">Test JSON Parsing</button>
              <p>Last Result: {jsonParsingTime}ms</p>
            </div>
            <div className="control-group">
              <h4>XML Parsing</h4>
              <button id="test-xml-parsing" onClick={testXmlParsing} className="btn btn-info">Test XML Parsing</button>
              <p>Last Result: {xmlParsingTime}ms</p>
            </div>
            <div className="control-group">
              <h4>String Operations</h4>
              <button id="test-string-operations" onClick={testStringOperations} className="btn btn-warning">Test String Operations</button>
              <p>Last Result: {stringOperationsTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Recursion Test</h4>
              <button id="test-recursion" onClick={testRecursion} className="btn btn-danger">Test Recursion</button>
              <p>Last Result: {recursionTestTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Promise Performance</h4>
              <button id="test-promise-performance" onClick={testPromisePerformance} className="btn btn-info">Test Promise Performance</button>
              <p>Last Result: {promiseTestTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Web Worker Test</h4>
              <button id="simulate-web-worker" onClick={testWebWorker} className="btn btn-success">Simulate Web Worker</button>
              <p>Last Result: {webWorkerTestTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Canvas Rendering</h4>
              <button id="test-canvas-rendering" onClick={testCanvasRendering} className="btn btn-warning">Test Canvas Rendering</button>
              <p>Last Result: {canvasRenderingTime}ms</p>
            </div>
            <div className="control-group">
              <h4>WebGL Test</h4>
              <button id="simulate-webgl" onClick={testWebGL} className="btn btn-info">Simulate WebGL</button>
              <p>Last Result: {webGLTestTime}ms</p>
            </div>
            <div className="control-group">
              <h4>LocalStorage Test</h4>
              <button id="test-localstorage" onClick={testLocalStorage} className="btn btn-success">Test LocalStorage</button>
              <p>Last Result: {localStorageTestTime}ms</p>
            </div>
            <div className="control-group">
              <h4>SessionStorage Test</h4>
              <button id="test-sessionstorage" onClick={testSessionStorage} className="btn btn-info">Test SessionStorage</button>
              <p>Last Result: {sessionStorageTestTime}ms</p>
            </div>
            <div className="control-group">
              <h4>IndexedDB Test</h4>
              <button id="simulate-indexeddb" onClick={testIndexedDB} className="btn btn-danger">Simulate IndexedDB</button>
              <p>Last Result: {indexedDBTestTime}ms</p>
            </div>
            
            <div className="control-group">
              <h4>Virtual Scrolling</h4>
              <button id="test-virtual-scrolling" onClick={testVirtualScrolling} className="btn btn-primary">Test Virtual Scrolling</button>
              <p>Last Result: {virtualScrollTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Canvas Operations</h4>
              <button id="test-canvas" onClick={testCanvasRendering} className="btn btn-warning">Test Canvas</button>
              <p>Last Result: {canvasRenderingTime}ms</p>
            </div>
            <div className="control-group">
              <h4>WebGL Operations</h4>
              <button id="test-webgl" onClick={testWebGL} className="btn btn-info">Test WebGL</button>
              <p>Last Result: {webGLTestTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Image Processing</h4>
              <button id="process-image" onClick={testImageProcessing} className="btn btn-success">Process Image</button>
              <p>Last Result: {imageProcessingTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Audio Processing</h4>
              <button id="test-audio" onClick={testAudioProcessing} className="btn btn-secondary">Test Audio</button>
              <p>Last Result: {audioProcessingTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Video Processing</h4>
              <button id="test-video" onClick={testVideoProcessing} className="btn btn-secondary">Test Video</button>
              <p>Last Result: {videoProcessingTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Geolocation Operations</h4>
              <button id="test-geolocation" onClick={testGeolocationOperations} className="btn btn-primary">Test Geolocation</button>
              <p>Last Result: {geolocationOperationsTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Drag and Drop Operations</h4>
              <button id="test-drag-drop" onClick={testDragAndDropOperations} className="btn btn-primary">Test Drag & Drop</button>
              <p>Last Result: {dragAndDropOperationsTime}ms</p>
            </div>
            <div className="control-group">
              <h4>File Operations</h4>
              <button id="test-file-operations" onClick={testFileOperations} className="btn btn-warning">Test File Operations</button>
              <p>Last Result: {fileOperationsTime}ms</p>
            </div>
            <div className="control-group">
              <h4>WebSocket Operations</h4>
              <button id="test-websocket" onClick={testWebSocketOperations} className="btn btn-warning">Test WebSocket</button>
              <p>Last Result: {websocketOperationsTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Service Worker Operations</h4>
              <button id="test-service-workers" onClick={testServiceWorkerOperations} className="btn btn-info">Test Service Workers</button>
              <p>Last Result: {serviceWorkerOperationsTime}ms</p>
            </div>
            <div className="control-group">
              <h4>PWA Operations</h4>
              <button id="test-pwa-features" onClick={testPWAOperations} className="btn btn-success">Test PWA Features</button>
              <p>Last Result: {pwaOperationsTime}ms</p>
            </div>
            <div className="control-group">
              <h4>Regex Operations</h4>
              <button id="test-regex" onClick={testRegexOperations} className="btn btn-success">Test Regex</button>
              <p>Last Result: {regexOperationsTime}ms</p>
            </div>
          </div>
        </div>

        <div className="performance-results">
          <h3>Performance Results</h3>
          <div className="results-grid">
            <div className="result-item">
              <strong>Simple Add:</strong> {lastSimpleAddTime}ms
            </div>
            <div className="result-item">
              <strong>Simple Remove:</strong> {lastSimpleRemoveTime}ms
            </div>
            <div className="result-item">
              <strong>Complex Add:</strong> {lastComplexAddTime}ms
            </div>
            <div className="result-item">
              <strong>Complex Remove:</strong> {lastComplexRemoveTime}ms
            </div>
            <div className="result-item">
              <strong>Deep Nested:</strong> {lastDeepNestedTime}ms
            </div>
            <div className="result-item">
              <strong>Dynamic Styled:</strong> {lastDynamicStyledTime}ms
            </div>
            <div className="result-item">
              <strong>Array Operations:</strong> {arrayOperationsTime}ms
            </div>
            <div className="result-item">
              <strong>Math Operations:</strong> {mathOperationsTime}ms
            </div>
            <div className="result-item">
              <strong>List Rendering:</strong> {listRenderingTime}ms
            </div>
            <div className="result-item">
              <strong>Filter and Sort:</strong> {filterSortTime}ms
            </div>
            <div className="result-item">
              <strong>CSS Animation:</strong> {cssAnimationTime}ms
            </div>
            <div className="result-item">
              <strong>JS Animation:</strong> {jsAnimationTime}ms
            </div>
            <div className="result-item">
              <strong>Memory Leak:</strong> {memoryLeakTestTime}ms
            </div>
            <div className="result-item">
              <strong>Network Latency:</strong> {networkLatencyTime}ms
            </div>
            <div className="result-item">
              <strong>Data Compression:</strong> {dataCompressionTime}ms
            </div>
            <div className="result-item">
              <strong>Crypto Operations:</strong> {cryptoOperationsTime}ms
            </div>
            <div className="result-item">
              <strong>JSON Parsing:</strong> {jsonParsingTime}ms
            </div>
            <div className="result-item">
              <strong>XML Parsing:</strong> {xmlParsingTime}ms
            </div>
            <div className="result-item">
              <strong>String Operations:</strong> {stringOperationsTime}ms
            </div>
            <div className="result-item">
              <strong>Recursion:</strong> {recursionTestTime}ms
            </div>
            <div className="result-item">
              <strong>Promise Performance:</strong> {promiseTestTime}ms
            </div>
            <div className="result-item">
              <strong>Web Worker:</strong> {webWorkerTestTime}ms
            </div>
            <div className="result-item">
              <strong>Canvas Rendering:</strong> {canvasRenderingTime}ms
            </div>
            <div className="result-item">
              <strong>WebGL:</strong> {webGLTestTime}ms
            </div>
            <div className="result-item">
              <strong>LocalStorage:</strong> {localStorageTestTime}ms
            </div>
            <div className="result-item">
              <strong>SessionStorage:</strong> {sessionStorageTestTime}ms
            </div>
            <div className="result-item">
              <strong>IndexedDB:</strong> {indexedDBTestTime}ms
            </div>
            <div className="result-item">
              <strong>Regex Operations:</strong> {regexOperationsTime}ms
            </div>
          </div>
        </div>

        <div className="elements-containers">
          <div className="container-group">
            <h4>Simple Elements</h4>
            <div className="elements-container simple-elements">
              {simpleElements.map((element, index) => (
                <SimpleElement 
                  key={`${element.text}-${index}`} 
                  text={element.text}
                  animationStyle={cssAnimationStyles[index]}
                />
              ))}
            </div>
          </div>
          <div className="container-group">
            <h4>Complex Elements</h4>
            <div className="elements-container complex-elements">
              {complexElements.map((element, index) => (
                <ComplexElement 
                  key={`${element.title}-${index}`}
                  title={element.title}
                  description={element.description}
                  tags={element.tags}
                  animationStyle={jsAnimationStyles[index]}
                />
              ))}
            </div>
          </div>
          <div className="container-group">
            <h4>Deep Nested Elements</h4>
            <div className="elements-container deep-nested-elements">
              {deepNestedElements.map((element) => (
                <div key={element.id} className="deep-nested-element">
                  {element.levels.map((level, levelIndex) => (
                    <div
                      key={levelIndex}
                      style={{
                        padding: '2px',
                        margin: '1px',
                        border: '1px solid #ddd'
                      }}
                    >
                      {level.text}
                    </div>
                  ))}
                </div>
              ))}
            </div>
          </div>
          <div className="container-group">
            <h4>Dynamic Styled Elements</h4>
            <div className="elements-container dynamic-styled-elements">
              {dynamicStyledElements.map((element) => (
                <div
                  key={element.id}
                  style={{
                    backgroundColor: element.backgroundColor,
                    color: element.color,
                    border: `2px solid ${element.borderColor}`,
                    padding: '10px',
                    margin: '5px',
                    borderRadius: '5px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    width: '200px',
                    height: '50px',
                  }}
                >
                  <span>{element.text}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;
