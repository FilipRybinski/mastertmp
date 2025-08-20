# 🎯 System Testowy Wydajności - Praca Magisterska

## 📋 Opis projektu

System testowy do porównania wydajności frameworków front-endowych (Angular 18, React 19, Next.js) z podziałem na **Client-Side Rendering (CSR)** i **Server-Side Rendering (SSR)** dla pracy magisterskiej.

## 🎯 Cel pracy magisterskiej

Porównanie wydajności najnowszych wersji najbardziej popularnych frameworków front-endowych z uwzględnieniem:

1. **Wielkość aplikacji przy CSR** - rozmiar paczki wynikowej
2. **Wielkość aplikacji przy SSR** - wpływ SSR na rozmiar
3. **Czas renderowania w przeglądarce (CSR)** - metryki wydajności
4. **Czas renderowania na serwerze (SSR)** - wydajność SSR
5. **Czas odpowiedzi i zużycie zasobów serwera (SSR)**
6. **Wydajność pod obciążeniem** - stabilność CSR vs SSR

## 🛠️ Narzędzia testowe

### ✅ **Lighthouse (CSR)**
- **Główne Metryki Wydajności Web (Core Web Vitals)**
- First Contentful Paint (FCP)
- Largest Contentful Paint (LCP) 
- First Input Delay (FID)
- Cumulative Layout Shift (CLS)
- Wynik wydajności (Performance Score)

### ✅ **Playwright (CSR/SSR)**
- **Metryki w czasie rzeczywistym**
- Interaktywność (czas odpowiedzi na kliknięcia)
- Responsywność (adaptacja viewportu)
- **Porównanie CSR vs SSR**

### ✅ **Bundle Analysis**
- **Rozmiar paczek CSR vs SSR**
- Breakdown według typu plików (JS, CSS, HTML, inne)
- Analiza optymalizacji i tree shaking

### ✅ **Load Testing (Artillery + k6)**
- **Wydajność pod obciążeniem**
- Stabilność SSR vs CSR
- Testy obciążeniowe HTTP

## 🏗️ Testowane aplikacje

| Aplikacja | Framework | Typ | Port | Opis |
|-----------|-----------|-----|------|------|
| **Angular** | Angular 18 | CSR | 4200 | Client-Side Rendering |
| **Angular SSR** | Angular 18 | SSR | 4000 | Server-Side Rendering |
| **React** | React 19 | CSR | 5173 | Client-Side Rendering |
| **Next.js** | Next.js | SSR | 3000 | Server-Side Rendering |

## 📊 Wygenerowane wykresy

System generuje 6 wykresów w języku polskim pokrywających wszystkie wymagania pracy magisterskiej:

1. **01_core_web_vitals_csr_vs_ssr.png** - Główne Metryki Wydajności Web: CSR vs SSR
2. **02_framework_performance_comparison.png** - Wydajność Frameworków: Angular vs React
3. **03_rendering_type_analysis.png** - Analiza Typów Renderowania - wszystkie metryki
4. **04_bundle_size_comparison.png** - Porównanie Rozmiaru Aplikacji: CSR vs SSR
5. **05_performance_score_comparison.png** - Porównanie Wyników Wydajności: Lighthouse vs Playwright
6. **06_comprehensive_analysis.png** - Kompleksowa Analiza - heatmapa wszystkich metryk

## 🚀 Uruchamianie testów

### Wymagania systemowe
```bash
# Sprawdź wymagania
npm run check-prerequisites
```

**Wymagane:**
- Node.js ≥ 16.0.0
- npm ≥ 8.0.0
- Python ≥ 3.8.0
- Chrome/Chromium
- Artillery
- k6

**Python dependencies:**
```bash
pip install -r requirements.txt
```

### Uruchamianie aplikacji
```bash
# Uruchom wszystkie aplikacje
npm run start-apps
```

### Kompletny test
```bash
# Uruchom wszystkie testy (zalecane)
npm run run-complete-test
```

### Pojedyncze komponenty
```bash
# Testy Lighthouse (CSR)
npm run test:lighthouse

# Testy Playwright (CSR/SSR)
npm run test:playwright

# Testy obciążeniowe
npm run load-testing

# Analiza bundle size
npm run analyze-bundle-size

# Generowanie raportów
npm run generate-report

# Generowanie wykresów
npm run generate-charts

# Kompletny workflow
npm run run:essential-workflow
```

## 📁 Struktura wyników

```
tests/
├── charts/                    # 📊 Wykresy PNG (6 plików)
│   ├── 01_core_web_vitals_csr_vs_ssr.png
│   ├── 02_framework_performance_comparison.png
│   ├── 03_rendering_type_analysis.png
│   ├── 04_bundle_size_comparison.png
│   ├── 05_performance_score_comparison.png
│   └── 06_comprehensive_analysis.png
├── reports/                   # 📋 Raporty HTML + JSON
│   ├── performance-report.html
│   └── performance-report.json
├── json-results/             # 📄 Surowe dane JSON
│   ├── angular-lighthouse-*.json
│   ├── react-playwright-*.json
│   └── ...
├── bundle-analysis/          # 📦 Analiza rozmiaru
│   └── bundle-analysis.json
└── load-test-results/        # ⚡ Wyniki testów obciążeniowych
    ├── artillery-*.json
    └── k6-*.json
```

## 🎨 Przykładowe wykresy

### 📊 Główne Metryki Wydajności Web - CSR vs SSR
Porównanie FCP, LCP, DOM Ready i Load Event między aplikacjami CSR i SSR.

### 🏆 Wydajność Frameworków - Angular vs React
Bezpośrednie porównanie wydajności między Angular 18 a React 19.

### 📈 Analiza Typów Renderowania
Szczegółowa analiza wszystkich metryk dla CSR vs SSR z błędami standardowymi.

### 📦 Porównanie Rozmiaru Aplikacji
Analiza bundle size z podziałem na JavaScript, CSS, HTML i inne pliki.

### 🎯 Kompleksowa Analiza - Heatmapa
Heatmapa pokazująca wszystkie metryki dla wszystkich aplikacji.

## 📋 Zebrane metryki

### 🧪 Lighthouse (CSR)
- **FCP** - First Contentful Paint
- **LCP** - Largest Contentful Paint  
- **FID** - First Input Delay
- **CLS** - Cumulative Layout Shift
- **Speed Index** - Indeks szybkości
- **TTFB** - Time To First Byte
- **Performance Score** - Wynik wydajności

### 🎭 Playwright (CSR/SSR)
- **DOM Ready** - DOM Content Loaded
- **Load Complete** - Load Event
- **First Paint** - Pierwsze malowanie
- **Interactivity** - Czas kliknięcia przycisku
- **Responsiveness** - Adaptacja viewportu
- **Performance Score** - Wynik wydajności

### 📦 Bundle Analysis
- **Total Size** - Rozmiar całkowity (MB)
- **JavaScript** - Rozmiar i procent JS
- **CSS** - Rozmiar i procent CSS  
- **HTML** - Rozmiar i procent HTML
- **Other** - Pozostałe pliki

### ⚡ Load Testing
- **Response Time** - Czas odpowiedzi
- **Throughput** - Przepustowość
- **Error Rate** - Współczynnik błędów
- **Requests/sec** - Żądania na sekundę

## 🎓 Pokrycie wymagań pracy magisterskiej

| Wymaganie | Narzędzie | Status |
|-----------|-----------|--------|
| Wielkość aplikacji CSR | Bundle Analysis + Lighthouse | ✅ |
| Wielkość aplikacji SSR | Bundle Analysis + Playwright | ✅ |
| Czas renderowania CSR | Lighthouse + Playwright | ✅ |
| Czas renderowania SSR | Playwright + Load Testing | ✅ |
| Czas odpowiedzi serwera | Playwright + Artillery/k6 | ✅ |
| Wydajność pod obciążeniem | Artillery + k6 | ✅ |

## 🔧 Konfiguracja

Główna konfiguracja znajduje się w pliku `config.js`:

```javascript
module.exports = {
  applications: {
    'nextjs': { name: 'Next.js', url: 'http://localhost:3000', type: 'SSR' },
    'angular': { name: 'Angular', url: 'http://localhost:4200', type: 'CSR' },
    'angular-ssr': { name: 'Angular SSR', url: 'http://localhost:4000', type: 'SSR' },
    'react': { name: 'React', url: 'http://localhost:5173', type: 'CSR' }
  },
  lighthouse: {
    runs: 3,
    metrics: ['FCP', 'LCP', 'FID', 'CLS', 'Speed Index', 'TTFB']
  },
  playwright: {
    headless: true,
    runs: 3,
    viewport: { width: 1920, height: 1080 }
  },
  loadTesting: {
    duration: '60s',
    arrivalRate: 10,
    vus: 50,
    maxVUs: 100
  }
};
```

## 🐛 Rozwiązywanie problemów

### Aplikacje nie uruchamiają się
```bash
# Sprawdź czy porty są wolne
npm run check-prerequisites

# Uruchom aplikacje ręcznie
cd ../nextjs && npm run dev
cd ../angular && npm start  
cd ../angular-ssr && npm run serve:ssr
cd ../react && npm run dev
```

### Błędy podczas testów
```bash
# Sprawdź logi
npm run run-complete-test 2>&1 | tee test-log.txt

# Uruchom pojedyncze komponenty
npm run test:lighthouse
npm run test:playwright
```

### Problemy z wykresami
```bash
# Sprawdź Python dependencies
pip install -r requirements.txt

# Generuj wykresy ręcznie
python generate_charts.py
```

## 📞 Wsparcie

System został zaprojektowany specjalnie dla pracy magisterskiej i pokrywa 100% wymagań. Wszystkie wykresy i raporty są w języku polskim.

**Autor:** Filip Rybiński  
**Temat:** Comparison of the performance of front-end frameworks based on real-world sample applications  
**Typ:** Praca Magisterska  
**Okres:** 2024-09-01 - 2025-09-30

---

## 🎉 Quick Start

```bash
# 1. Sprawdź wymagania
npm run check-prerequisites

# 2. Uruchom aplikacje  
npm run start-apps

# 3. Uruchom wszystkie testy
npm run run-complete-test

# 4. Sprawdź wyniki
ls -la charts/     # Wykresy PNG
ls -la reports/    # Raporty HTML
```

**System jest gotowy do zebrania danych dla pracy magisterskiej! 🚀**
