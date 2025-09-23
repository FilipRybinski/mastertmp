import http from 'k6/http';
import { sleep, check, group } from 'k6';
import { textSummary } from 'https://jslib.k6.io/k6-summary/0.0.3/index.js';
import { htmlReport } from 'https://raw.githubusercontent.com/benc-uk/k6-reporter/main/dist/bundle.js';
import { htmlReportPL, mdReportPL } from './utils/report-pl.js';

export const options = {
  stages: [
    { duration: '1m', target: 5 },
    { duration: '2m', target: 20 },
    { duration: '3m', target: 40 },
  ],
};

const PROTO = __ENV.PROTO || 'http';
const HOST = __ENV.HOST || '[::1]';
const PORT = __ENV.PORT || '5173';
const BASE_URL = __ENV.BASE_URL || `${PROTO}://${HOST}:${PORT}`;

export default function () {
  group('React CSR - browse key pages', () => {
    let res = http.get(`${BASE_URL}/`);
    check(res, { 'GET / -> 200': (r) => r.status === 200 });
    sleep(1);

    res = http.get(`${BASE_URL}/products`);
    check(res, { 'GET /products -> 200': (r) => r.status === 200 });
    sleep(1);

    res = http.get(`${BASE_URL}/products-virtualized`);
    check(res, { 'GET /products-virtualized -> 200': (r) => r.status === 200 });
    sleep(1);

    res = http.get(`${BASE_URL}/products/table`);
    check(res, { 'GET /products/table -> 200': (r) => r.status === 200 });
    sleep(1);

    res = http.get(`${BASE_URL}/product/1`);
    check(res, { 'GET /product/1 -> 200': (r) => r.status === 200 });
    sleep(1);

    res = http.get(`${BASE_URL}/product/50`);
    check(res, { 'GET /product/50 -> 200': (r) => r.status === 200 });
    sleep(1);

    res = http.get(`${BASE_URL}/contact`);
    check(res, { 'GET /contact -> 200': (r) => r.status === 200 });
    sleep(1);

    res = http.get(`${BASE_URL}/about`);
    check(res, { 'GET /about -> 200': (r) => r.status === 200 });
  });
}

export function handleSummary(data) {
  return {
    'reports/k6-react.json': JSON.stringify(data, null, 2),
    'reports/k6-react.txt': textSummary(data, { indent: '  ', enableColors: false }),
    'reports/k6-react.html': htmlReport(data),
    'reports/k6-react-pl.html': htmlReportPL('React CSR', data),
    'reports/k6-react-pl.md': mdReportPL('React CSR', data),
  };
}


