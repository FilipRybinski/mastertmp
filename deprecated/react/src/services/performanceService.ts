export interface PerformanceResult {
  id?: number;
  applicationName: string;
  operationType: string;
  timeMs: number;
  timestamp?: string;
  additionalData?: any;
}

class PerformanceService {
  private readonly apiUrl = 'http://localhost:3001/performanceResults';

  async saveResult(result: PerformanceResult): Promise<PerformanceResult> {
    try {
      const response = await fetch(this.apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...result,
          timestamp: new Date().toISOString()
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to save performance result:', error);
      throw error;
    }
  }

  async saveResultAsync(result: PerformanceResult): Promise<void> {
    try {
      const savedResult = await this.saveResult(result);
      console.log('Performance result saved:', savedResult);
    } catch (error) {
      console.error('Failed to save performance result:', error);
    }
  }

  async getAllResults(): Promise<PerformanceResult[]> {
    try {
      const response = await fetch(this.apiUrl);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error('Failed to fetch performance results:', error);
      return [];
    }
  }

  async clearResults(): Promise<void> {
    try {
      const response = await fetch(this.apiUrl, {
        method: 'DELETE',
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
    } catch (error) {
      console.error('Failed to clear performance results:', error);
    }
  }
}

export const performanceService = new PerformanceService(); 