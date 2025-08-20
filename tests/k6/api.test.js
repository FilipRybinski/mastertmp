import http from 'k6/http';
import { sleep, check, group } from 'k6';
import { textSummary } from 'https://jslib.k6.io/k6-summary/0.0.3/index.js';
import { htmlReport } from 'https://raw.githubusercontent.com/benc-uk/k6-reporter/main/dist/bundle.js';
import { htmlReportPL, mdReportPL } from './utils/report-pl.js';

export const options = {
  stages: [
    { duration: '1m', target: 2 },
    { duration: '2m', target: 5 },
    { duration: '3m', target: 10 },
  ],
};

const PROTO = __ENV.PROTO || 'http';
const HOST = __ENV.HOST || '[::1]';
const PORT = __ENV.PORT || '3001';
const BASE_URL = __ENV.BASE_URL || `${PROTO}://${HOST}:${PORT}`;

export default function () {
  group('API - list and detail', () => {
    let res = http.get(`${BASE_URL}/products`);
    check(res, { 'GET /products -> 200': (r) => r.status === 200 });
    sleep(2);

    res = http.get(`${BASE_URL}/products/1`);
    check(res, { 'GET /products/1 -> 200': (r) => r.status === 200 });
    sleep(2);

    res = http.get(`${BASE_URL}/products/50`);
    check(res, { 'GET /products/50 -> 200': (r) => r.status === 200 });
    sleep(2);
  });

  group('API - create and read-back', () => {
    const payload = JSON.stringify({ name: 'Perf Test Product', price: 9.99, category: 'test' });
    const params = { headers: { 'Content-Type': 'application/json' } };
    const res = http.post(`${BASE_URL}/products`, payload, params);
    check(res, { 'POST /products -> 201': (r) => r.status === 201 });
    sleep(3);
  });
}

export function handleSummary(data) {
  return {
    'reports/k6-api.json': JSON.stringify(data, null, 2),
    'reports/k6-api.txt': textSummary(data, { indent: '  ', enableColors: false }),
    'reports/k6-api.html': htmlReport(data),
    'reports/k6-api-pl.html': htmlReportPL('API', data),
    'reports/k6-api-pl.md': mdReportPL('API', data),
  };
}


