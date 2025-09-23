#!/usr/bin/env python3

import os
import json
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

plt.style.use('default')
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9

class ChartGenerator:
    """Generuje wykresy dla pracy magisterskiej - porównanie CSR vs SSR i Angular vs React"""

    def __init__(self):
        self.results_dir = './json-results'
        self.output_dir = './charts'
        self.bundle_path = './bundle-analysis/bundle-analysis.json'
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.tool_colors = {
            'Lighthouse': '#4285F4',
            'Playwright': '#34A853',
            'Load Testing': '#FBBC05',
        }
        
        self.rendering_colors = {
            'CSR': '#FF6B6B',
            'SSR': '#4ECDC4',
        }

        self.framework_colors = {
            'Angular': '#DD0031',
            'React': '#61DAFB',
            'Next.js': '#000000',
            'Angular SSR': '#DD0031',
        }

        self.core_web_vitals = [
            'firstContentfulPaint',
            'largestContentfulPaint',
            'firstInputDelay',
            'cumulativeLayoutShift',
            'speedIndex',
            'totalBlockingTime',
            'timeToFirstByte',
            'interactive'
        ]

        self.entries = []
        self.raw_docs = []
        self.bundle_entries = []

    def _load_json_results(self) -> List[Dict[str, Any]]:
        """Wczytuje wszystkie pliki JSON z wynikami testów."""
        if not os.path.exists(self.results_dir):
            return []

        json_files = [f for f in os.listdir(self.results_dir) if f.endswith('.json')]
        if not json_files:
            return []

        results = []
        for filename in json_files:
            filepath = os.path.join(self.results_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if 'tool' in data:
                        data['tool'] = self._normalize_tool_label(data['tool'])
                    else:
                        if 'lighthouse' in filename.lower():
                            data['tool'] = 'Lighthouse'
                        elif 'playwright' in filename.lower():
                            data['tool'] = 'Playwright'
                        elif 'artillery' in filename.lower() or 'k6' in filename.lower():
                            data['tool'] = 'Load Testing'
                        else:
                            data['tool'] = 'Lighthouse'
                    
                    results.append(data)
            except Exception as e:
                pass

        return results

    def _normalize_tool_label(self, raw: Any) -> str:
        if not raw:
            return 'Lighthouse'
        s = str(raw).lower()
        if 'lighthouse' in s:
            return 'Lighthouse'
        elif 'playwright' in s:
            return 'Playwright'
        elif 'artillery' in s or 'k6' in s:
            return 'Load Testing'
        else:
            return str(raw)

    def _extract_metrics_from_lighthouse(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """Ekstrakcja metryk z wyników Lighthouse."""
        metrics = {}
        
        if 'pages' in doc and doc['pages']:
            for page_name, page_data in doc['pages'].items():
                if 'runs' in page_data and page_data['runs']:
                    run = page_data['runs'][0]
                    if 'metrics' in run:
                        for key, value in run['metrics'].items():
                            if key in self.core_web_vitals:
                                metrics[key] = value
                    elif 'scores' in run:
                        for key, value in run['scores'].items():
                            if key in self.core_web_vitals:
                                metrics[key] = value
        elif 'summary' in doc and doc['summary']:
            summary = doc['summary']
            if 'averagePerformance' in summary:
                metrics['performanceScore'] = summary['averagePerformance']
            if 'averageAccessibility' in summary:
                metrics['accessibilityScore'] = summary['averageAccessibility']
            if 'averageBestPractices' in summary:
                metrics['bestPracticesScore'] = summary['averageBestPractices']
            if 'averageSEO' in summary:
                metrics['seoScore'] = summary['averageSEO']

        return metrics

    def _extract_metrics_from_playwright(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """Ekstrakcja metryk z wyników Playwright."""
        metrics = {}
        
        if 'pages' in doc and doc['pages']:
            for page_name, page_data in doc['pages'].items():
                if 'runs' in page_data and page_data['runs']:
                    run = page_data['runs'][0]
                    if 'performanceMetrics' in run:
                        perf_metrics = run['performanceMetrics']
                        if 'firstContentfulPaint' in perf_metrics:
                            metrics['firstContentfulPaint'] = perf_metrics['firstContentfulPaint']
                        if 'largestContentfulPaint' in perf_metrics:
                            metrics['largestContentfulPaint'] = perf_metrics['largestContentfulPaint']
                        if 'domContentLoaded' in perf_metrics:
                            metrics['domContentLoaded'] = perf_metrics['domContentLoaded']
                        if 'loadComplete' in perf_metrics:
                            metrics['loadEvent'] = perf_metrics['loadComplete']
                        if 'firstPaint' in perf_metrics:
                            metrics['firstPaint'] = perf_metrics['firstPaint']

        return metrics

    def _extract_metrics(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """Główna funkcja ekstrakcji metryk."""
        tool = doc.get('tool', 'Lighthouse')
        
        if tool == 'Lighthouse':
            return self._extract_metrics_from_lighthouse(doc)
        elif tool == 'Playwright':
            return self._extract_metrics_from_playwright(doc)
        else:
            return self._extract_metrics_from_lighthouse(doc)

    def _determine_rendering_type(self, app_name: str) -> str:
        """Określa typ renderowania na podstawie nazwy aplikacji."""
        app_lower = app_name.lower()
        if 'ssr' in app_lower or 'next.js' in app_lower:
            return 'SSR'
        else:
            return 'CSR'

    def _determine_framework(self, app_name: str) -> str:
        """Określa framework na podstawie nazwy aplikacji."""
        if 'Angular' in app_name:
            return 'Angular'
        elif 'React' in app_name:
            return 'React'
        elif 'Next.js' in app_name:
            return 'Next.js'
        else:
            return 'Unknown'

    def _process_documents(self):
        """Przetwarza wszystkie dokumenty i ekstrakcja metryk."""
        raw_docs = self._load_json_results()
        if not raw_docs:
            return

        entries = []
        for doc in raw_docs:
            app_name = doc.get('application', 'Unknown')
            tool = doc.get('tool', 'Lighthouse')
            rendering_type = self._determine_rendering_type(app_name)
            framework = self._determine_framework(app_name)
            
            metrics = self._extract_metrics(doc)
            if metrics:
                entry = {
                    'application': app_name,
                    'tool': tool,
                    'rendering_type': rendering_type,
                    'framework': framework,
                    'metrics': metrics,
                    'raw_data': doc
                }
                entries.append(entry)

        self.raw_docs = raw_docs
        self.entries = entries

    def _load_bundle_analysis(self):
        """Wczytuje analizę bundle size."""
        if os.path.exists(self.bundle_path):
            try:
                with open(self.bundle_path, 'r', encoding='utf-8') as f:
                    bundle_data = json.load(f)
                    self.bundle_entries = bundle_data.get('applications', [])
            except Exception as e:
                pass
        else:
            pass


    def _create_core_web_vitals_comparison(self):
        """Wykres 1: Porównanie Core Web Vitals - CSR vs SSR"""
        if not self.entries:
            return

        cwv_entries = [e for e in self.entries if e['tool'] in ['Lighthouse', 'Playwright']]
        if not cwv_entries:
            return

        csr_data = [e for e in cwv_entries if e['rendering_type'] == 'CSR']
        ssr_data = [e for e in cwv_entries if e['rendering_type'] == 'SSR']
        
        if not csr_data or not ssr_data:
            return

        metrics_to_compare = [
             ('firstContentfulPaint', 'Pierwsze Wyrenderowanie Treści (FCP)', 'ms'),
             ('largestContentfulPaint', 'Największe Wyrenderowanie Treści (LCP)', 'ms'),
             ('domContentLoaded', 'DOM Gotowy', 'ms'),
             ('loadEvent', 'Zdarzenie Ładowania', 'ms')
         ]

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        axes = axes.flatten()

        for i, (metric_key, metric_name, unit) in enumerate(metrics_to_compare):
            ax = axes[i]
            
            csr_values = []
            ssr_values = []
            
            for entry in csr_data:
                if metric_key in entry['metrics']:
                    csr_values.append(entry['metrics'][metric_key])
            
            for entry in ssr_data:
                if metric_key in entry['metrics']:
                    ssr_values.append(entry['metrics'][metric_key])
            
            if csr_values and ssr_values:
                data = [csr_values, ssr_values]
                labels = ['CSR (Angular, React)', 'SSR (Angular SSR, Next.js)']
                colors = [self.rendering_colors['CSR'], self.rendering_colors['SSR']]
                
                bp = ax.boxplot(data, labels=labels, patch_artist=True)
                for patch, color in zip(bp['boxes'], colors):
                    patch.set_facecolor(color)
                    patch.set_alpha(0.7)
                
                ax.set_title(f'{metric_name}', fontweight='bold', fontsize=12)
                ax.set_ylabel(f'Czas ({unit})', fontsize=10)
                ax.grid(True, alpha=0.3)
                
                csr_avg = np.mean(csr_values)
                ssr_avg = np.mean(ssr_values)
                ax.text(0.02, 0.98, f'CSR: {csr_avg:.0f} {unit}\nSSR: {ssr_avg:.0f} {unit}', 
                       transform=ax.transAxes, verticalalignment='top',
                       bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            else:
                ax.text(0.5, 0.5, f'Brak danych dla\n{metric_name}', 
                       ha='center', va='center', transform=ax.transAxes)
                ax.set_title(f'{metric_name}')

        plt.suptitle('Porównanie Core Web Vitals: CSR vs SSR', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '01_core_web_vitals_csr_vs_ssr.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _create_framework_performance_comparison(self):
        """Wykres 2: Porównanie wydajności frameworków - Angular vs React"""
        if not self.entries:
            return

        angular_data = [e for e in self.entries if 'Angular' in e['framework']]
        react_data = [e for e in self.entries if 'React' in e['framework']]
        
        if not angular_data or not react_data:
            return

        metrics_to_compare = [
            ('firstContentfulPaint', 'Pierwsze Wyrenderowanie Treści (FCP)', 'ms'),
            ('largestContentfulPaint', 'Największe Wyrenderowanie Treści (LCP)', 'ms'),
            ('domContentLoaded', 'DOM Gotowy', 'ms'),
            ('loadEvent', 'Zdarzenie Ładowania', 'ms')
        ]

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        axes = axes.flatten()

        for i, (metric_key, metric_name, unit) in enumerate(metrics_to_compare):
            ax = axes[i]
            
            angular_values = []
            react_values = []
            
            for entry in angular_data:
                if metric_key in entry['metrics']:
                    angular_values.append(entry['metrics'][metric_key])
            
            for entry in react_data:
                if metric_key in entry['metrics']:
                    react_values.append(entry['metrics'][metric_key])
            
            if angular_values and react_values:
                data = [angular_values, react_values]
                labels = ['Angular (CSR/SSR)', 'React (CSR)']
                colors = [self.framework_colors['Angular'], self.framework_colors['React']]
                
                bp = ax.boxplot(data, labels=labels, patch_artist=True)
                for patch, color in zip(bp['boxes'], colors):
                    patch.set_facecolor(color)
                    patch.set_alpha(0.7)
                
                ax.set_title(f'{metric_name}', fontweight='bold', fontsize=12)
                ax.set_ylabel(f'Czas ({unit})', fontsize=10)
                ax.grid(True, alpha=0.3)
                
                angular_avg = np.mean(angular_values)
                react_avg = np.mean(react_values)
                ax.text(0.02, 0.98, f'Angular: {angular_avg:.0f} {unit}\nReact: {react_avg:.0f} {unit}', 
                       transform=ax.transAxes, verticalalignment='top',
                       bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            else:
                ax.text(0.5, 0.5, f'Brak danych dla\n{metric_name}', 
                       ha='center', va='center', transform=ax.transAxes)
                ax.set_title(f'{metric_name}')

        plt.suptitle('Porównanie wydajności: Angular vs React', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '02_framework_performance_comparison.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _create_rendering_type_analysis(self):
        """Wykres 3: Analiza CSR vs SSR - wszystkie metryki"""
        if not self.entries:
            return

        csr_data = [e for e in self.entries if e['rendering_type'] == 'CSR']
        ssr_data = [e for e in self.entries if e['rendering_type'] == 'SSR']
        
        if not csr_data or not ssr_data:
            return

        all_metrics = set()
        for entry in self.entries:
            all_metrics.update(entry['metrics'].keys())
        
        important_metrics = [
            'firstContentfulPaint', 'largestContentfulPaint', 'domContentLoaded',
            'loadEvent', 'firstPaint', 'domInteractive', 'domComplete'
        ]
        
        available_metrics = [m for m in important_metrics if m in all_metrics]
        
        if not available_metrics:
            return

        fig, ax = plt.subplots(figsize=(14, 8))
        
        x = np.arange(len(available_metrics))
        width = 0.35
        
        csr_means = []
        ssr_means = []
        csr_stds = []
        ssr_stds = []
        
        for metric in available_metrics:
            csr_values = [e['metrics'].get(metric, 0) for e in csr_data if metric in e['metrics']]
            ssr_values = [e['metrics'].get(metric, 0) for e in ssr_data if metric in e['metrics']]
            
            if csr_values:
                csr_means.append(np.mean(csr_values))
                csr_stds.append(np.std(csr_values))
            else:
                csr_means.append(0)
                csr_stds.append(0)
                
            if ssr_values:
                ssr_means.append(np.mean(ssr_values))
                ssr_stds.append(np.std(ssr_values))
            else:
                ssr_means.append(0)
                ssr_stds.append(0)

        bars1 = ax.bar(x - width/2, csr_means, width, label='CSR (Angular, React)', 
                       color=self.rendering_colors['CSR'], alpha=0.7, yerr=csr_stds, capsize=5)
        bars2 = ax.bar(x + width/2, ssr_means, width, label='SSR (Angular SSR, Next.js)', 
                       color=self.rendering_colors['SSR'], alpha=0.7, yerr=ssr_stds, capsize=5)

        ax.set_xlabel('Metryki wydajności', fontsize=12)
        ax.set_ylabel('Czas (ms)', fontsize=12)
        ax.set_title('Analiza CSR vs SSR - Wszystkie metryki', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels([self._polish_metric_name(m) for m in available_metrics], rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3)

        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{height:.0f}', ha='center', va='bottom', fontsize=8)

        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '03_rendering_type_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _create_bundle_size_comparison(self):
        """Wykres 4: Porównanie bundle size - CSR vs SSR"""
        if not self.bundle_entries:
            return

        csr_apps = [app for app in self.bundle_entries if app.get('type') == 'CSR']
        ssr_apps = [app for app in self.bundle_entries if app.get('type') == 'SSR']
        
        if not csr_apps and not ssr_apps:
            return

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        if csr_apps and ssr_apps:
            csr_names = [app['name'] for app in csr_apps]
            csr_sizes = [app['totalSizeMB'] for app in csr_apps]
            ssr_names = [app['name'] for app in ssr_apps]
            ssr_sizes = [app['totalSizeMB'] for app in ssr_apps]
            
            x1 = np.arange(len(csr_names))
            x2 = np.arange(len(ssr_names))
            
            bars1 = ax1.bar(x1, csr_sizes, color=self.rendering_colors['CSR'], alpha=0.7, label='CSR (Angular, React)')
            bars2 = ax2.bar(x2, ssr_sizes, color=self.rendering_colors['SSR'], alpha=0.7, label='SSR (Angular SSR, Next.js)')
            
            ax1.set_title('Rozmiar Bundle - Aplikacje CSR (Angular, React)', fontweight='bold')
            ax1.set_ylabel('Rozmiar (MB)')
            ax1.set_xticks(x1)
            normalized_csr_names = [self._normalize_app_name(name) for name in csr_names]
            ax1.set_xticklabels(normalized_csr_names, rotation=45, ha='right')
            ax1.grid(True, alpha=0.3)
            
            ax2.set_title('Rozmiar Bundle - Aplikacje SSR (Angular SSR, Next.js)', fontweight='bold')
            ax2.set_ylabel('Rozmiar (MB)')
            ax2.set_xticks(x2)
            normalized_ssr_names = [self._normalize_app_name(name) for name in ssr_names]
            ax2.set_xticklabels(normalized_ssr_names, rotation=45, ha='right')
            ax2.grid(True, alpha=0.3)
            
            for bars in [bars1, bars2]:
                for bar in bars:
                    height = bar.get_height()
                    ax = ax1 if bars == bars1 else ax2
                    ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                           f'{height:.2f}', ha='center', va='bottom', fontsize=8)

        if csr_apps and ssr_apps:
            csr_avg = np.mean([app['totalSizeMB'] for app in csr_apps])
            ssr_avg = np.mean([app['totalSizeMB'] for app in ssr_apps])
            
            categories = ['CSR (Angular, React)', 'SSR (Angular SSR, Next.js)']
            values = [csr_avg, ssr_avg]
            colors = [self.rendering_colors['CSR'], self.rendering_colors['SSR']]

            bars = ax2.bar(categories, values, color=colors, alpha=0.7)
            ax2.set_title('Średni Rozmiar Bundle - CSR vs SSR (Angular/React vs Angular SSR/Next.js)', fontweight='bold')
            ax2.set_ylabel('Rozmiar (MB)')
            ax2.grid(True, alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                        f'{height:.2f}', ha='center', va='bottom', fontweight='bold')

        plt.suptitle('Analiza Bundle Size: CSR vs SSR', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '04_bundle_size_comparison.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _create_performance_score_comparison(self):
        """Wykres 5: Porównanie wyników wydajności - wszystkie aplikacje"""
        if not self.entries:
            return

        app_scores = {}
        for entry in self.entries:
            app = entry['application']
            tool = entry['tool']
            
            if app not in app_scores:
                app_scores[app] = {}
            
            if tool == 'Lighthouse':
                if 'raw_data' in entry and 'pages' in entry['raw_data']:
                    for page_data in entry['raw_data']['pages'].values():
                        if 'runs' in page_data and page_data['runs']:
                            run = page_data['runs'][0]
                            if 'scores' in run:
                                app_scores[app]['lighthouse'] = run['scores']['performance']
            elif tool == 'Playwright':
                if 'raw_data' in entry and 'pages' in entry['raw_data']:
                    scores = []
                    for page_data in entry['raw_data']['pages'].values():
                        if 'runs' in page_data and page_data['runs']:
                            for run in page_data['runs']:
                                if 'performanceScore' in run:
                                    scores.append(run['performanceScore'])
                    if scores:
                        app_scores[app]['playwright'] = np.mean(scores)

        if not app_scores:
            return

        apps = list(app_scores.keys())
        lighthouse_scores = [app_scores[app].get('lighthouse', 0) for app in apps]
        playwright_scores = [app_scores[app].get('playwright', 0) for app in apps]
        
        rendering_types = [self._determine_rendering_type(app) for app in apps]
        colors = [self.rendering_colors[rt] for rt in rendering_types]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        x = np.arange(len(apps))
        width = 0.35
        
        normalized_apps = [self._normalize_app_name(app) for app in apps]
        bars1 = ax1.bar(x - width/2, lighthouse_scores, width, label='Lighthouse', color='#4285F4', alpha=0.7)
        ax1.set_xlabel('Aplikacja')
        ax1.set_ylabel('Wynik Lighthouse (%)')
        ax1.set_title('Wyniki Lighthouse - Wynik Wydajności (Angular, React, Next.js)')
        ax1.set_xticks(x)
        ax1.set_xticklabels(normalized_apps, rotation=45, ha='right')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        bars2 = ax2.bar(x - width/2, playwright_scores, width, label='Playwright', color='#34A853', alpha=0.7)
        ax2.set_xlabel('Aplikacja')
        ax2.set_ylabel('Wynik Playwright (%)')
        ax2.set_title('Wyniki Playwright - Wynik Wydajności (Angular, React, Next.js)')
        ax2.set_xticks(x)
        ax2.set_xticklabels(normalized_apps, rotation=45, ha='right')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        for bars, ax in [(bars1, ax1), (bars2, ax2)]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{height:.0f}%', ha='center', va='bottom', fontsize=8)

        plt.suptitle('Porównanie wyników wydajności - Lighthouse vs Playwright', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '05_performance_score_comparison.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _create_comprehensive_analysis(self):
        """Wykres 6: Kompleksowa analiza - wszystkie metryki dla wszystkich aplikacji"""
        if not self.entries:
            return

        apps = list(set([e['application'] for e in self.entries]))
        all_metrics = set()
        for entry in self.entries:
            all_metrics.update(entry['metrics'].keys())
        
        important_metrics = [
            'firstContentfulPaint', 'largestContentfulPaint', 'domContentLoaded',
            'loadEvent', 'firstPaint', 'domInteractive', 'domComplete'
        ]
        
        available_metrics = [m for m in important_metrics if m in all_metrics]
        
        if not available_metrics:
            return

        fig, ax = plt.subplots(figsize=(14, 8))
        
        data_matrix = []
        for app in apps:
            app_metrics = []
            for metric in available_metrics:
                values = []
                for entry in self.entries:
                    if entry['application'] == app and metric in entry['metrics']:
                        values.append(entry['metrics'][metric])
                if values:
                    app_metrics.append(np.mean(values))
                else:
                    app_metrics.append(0)
            data_matrix.append(app_metrics)
        
        data_matrix = np.array(data_matrix)
        
        if data_matrix.size > 0 and np.max(data_matrix) > 0:
            normalized_data = data_matrix / np.max(data_matrix)
        else:
            normalized_data = data_matrix
        
        im = ax.imshow(normalized_data, cmap='RdYlGn_r', aspect='auto')
        
        normalized_apps = [self._normalize_app_name(app) for app in apps]
        ax.set_xticks(range(len(available_metrics)))
        ax.set_yticks(range(len(apps)))
        ax.set_xticklabels([self._polish_metric_name(m) for m in available_metrics], rotation=45, ha='right')
        ax.set_yticklabels(normalized_apps)
        
        for i in range(len(apps)):
            for j in range(len(available_metrics)):
                if data_matrix[i, j] > 0:
                    text = ax.text(j, i, f'{data_matrix[i, j]:.0f}', 
                                 ha="center", va="center", color="black", fontweight='bold')
        
        ax.set_title('Kompleksowa analiza wydajności - Wszystkie aplikacje i metryki', fontsize=14, fontweight='bold')
        
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.ax.set_ylabel('Znormalizowana wartość (0-1)', rotation=-90, va="bottom")
        
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '06_comprehensive_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _create_load_testing_comparison(self):
        """Wykres 7: Porównanie testów obciążeniowych - Artillery vs k6"""
        artillery_data = self._load_artillery_data()
        k6_data = self._load_k6_data()
        
        if not artillery_data and not k6_data:
            return

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        axes = axes.flatten()

        if artillery_data:
            self._plot_artillery_response_time(axes[0], artillery_data)
        
        if artillery_data:
            self._plot_artillery_throughput(axes[1], artillery_data)
        
        if k6_data:
            self._plot_k6_response_time(axes[2], k6_data)
        
        if k6_data:
            self._plot_k6_error_rate(axes[3], k6_data)

        plt.suptitle('Porównanie testów obciążeniowych - Artillery vs k6', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '07_load_testing_comparison.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _create_application_stability_analysis(self):
        """Wykres 8: Analiza stabilności aplikacji pod obciążeniem"""
        artillery_data = self._load_artillery_data()
        k6_data = self._load_k6_data()
        
        if not artillery_data and not k6_data:
            return

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        if artillery_data:
            self._plot_stability_csr_vs_ssr(ax1, artillery_data, 'Artillery')
        
        if k6_data:
            self._plot_stability_csr_vs_ssr(ax2, k6_data, 'k6')

        plt.suptitle('Analiza stabilności aplikacji pod obciążeniem - CSR vs SSR', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '08_application_stability_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _create_framework_load_performance(self):
        """Wykres 9: Wydajność frameworków pod obciążeniem"""
        artillery_data = self._load_artillery_data()
        k6_data = self._load_k6_data()
        
        if not artillery_data and not k6_data:
            return

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        if artillery_data:
            self._plot_framework_load_performance(ax1, artillery_data, 'Artillery')
        
        if k6_data:
            self._plot_framework_load_performance(ax2, k6_data, 'k6')

        plt.suptitle('Wydajność frameworków pod obciążeniem - Angular vs React', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '09_framework_load_performance.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _create_performance_correlation_analysis(self):
        """Wykres 10: Analiza korelacji między metrykami wydajności"""
        if not self.entries:
            return

        correlation_data = self._prepare_correlation_data()
        
        if not correlation_data:
            return

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        self._plot_correlation_heatmap(ax1, correlation_data)
        
        self._plot_fcp_vs_bundle_correlation(ax2)

        plt.suptitle('Analiza korelacji między metrykami wydajności', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, '10_performance_correlation_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def _load_artillery_data(self):
        """Wczytuje dane z testów Artillery"""
        artillery_files = [
            './reports/artillery-angular.json',
            './reports/artillery-angular-ssr.json',
            './reports/artillery-react.json',
            './reports/artillery-nextjs.json'
        ]
        
        data = {}
        for file_path in artillery_files:
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        file_data = json.load(f)
                        app_name = self._extract_app_name_from_filename(file_path)
                        data[app_name] = file_data
                except Exception as e:
                    print(f"Błąd wczytywania {file_path}: {e}")
        
        return data

    def _load_k6_data(self):
        """Wczytuje dane z testów k6"""
        k6_files = [
            './reports/k6-angular.json',
            './reports/k6-angular-ssr.json',
            './reports/k6-react.json',
            './reports/k6-nextjs.json'
        ]
        
        data = {}
        for file_path in k6_files:
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        file_data = json.load(f)
                        app_name = self._extract_app_name_from_filename(file_path)
                        data[app_name] = file_data
                except Exception as e:
                    print(f"Błąd wczytywania {file_path}: {e}")
        
        return data

    def _extract_app_name_from_filename(self, file_path):
        """Wyciąga nazwę aplikacji z nazwy pliku"""
        filename = os.path.basename(file_path)
        if 'angular-ssr' in filename:
            return 'Angular SSR'
        elif 'angular' in filename:
            return 'Angular'
        elif 'react' in filename:
            return 'React'
        elif 'nextjs' in filename:
            return 'Next.js'
        else:
            return 'Unknown'

    def _plot_artillery_response_time(self, ax, data):
        """Wykres czasu odpowiedzi dla Artillery"""
        apps = []
        response_times = []
        colors = []
        
        for app_name, app_data in data.items():
            if isinstance(app_data, dict) and 'aggregate' in app_data:
                summaries = app_data.get('aggregate', {}).get('summaries', {})
                response_time_data = summaries.get('http.response_time', {})
                if 'median' in response_time_data:
                    apps.append(app_name)
                    response_times.append(response_time_data['median'])
                    colors.append(self._get_app_color(app_name))
        
        if apps:
            normalized_apps = [self._normalize_app_name(app) for app in apps]
            bars = ax.bar(normalized_apps, response_times, color=colors, alpha=0.7)
            ax.set_title('Czas odpowiedzi - Artillery (Angular, Angular SSR, React, Next.js)', fontweight='bold')
            ax.set_ylabel('Czas (ms)')
            ax.set_xticklabels(normalized_apps, rotation=45, ha='right')
            ax.grid(True, alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{height:.0f}', ha='center', va='bottom', fontsize=8)

    def _plot_artillery_throughput(self, ax, data):
        """Wykres przepustowości dla Artillery"""
        apps = []
        throughputs = []
        colors = []
        
        for app_name, app_data in data.items():
            if isinstance(app_data, dict) and 'aggregate' in app_data:
                rates = app_data.get('aggregate', {}).get('rates', {})
                request_rate = rates.get('http.request_rate')
                if request_rate is not None:
                    apps.append(app_name)
                    throughputs.append(request_rate)
                    colors.append(self._get_app_color(app_name))
        
        if apps:
            normalized_apps = [self._normalize_app_name(app) for app in apps]
            bars = ax.bar(normalized_apps, throughputs, color=colors, alpha=0.7)
            ax.set_title('Przepustowość - Artillery (Angular, Angular SSR, React, Next.js)', fontweight='bold')
            ax.set_ylabel('Żądania/sekundę')
            ax.set_xticklabels(normalized_apps, rotation=45, ha='right')
            ax.grid(True, alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{height:.0f}', ha='center', va='bottom', fontsize=8)

    def _plot_k6_response_time(self, ax, data):
        """Wykres czasu odpowiedzi dla k6"""
        apps = []
        response_times = []
        colors = []
        
        for app_name, app_data in data.items():
            if isinstance(app_data, dict) and 'metrics' in app_data:
                duration_metric = app_data['metrics'].get('http_req_duration', {})
                if 'values' in duration_metric:
                    values = duration_metric['values']
                    response_time = values.get('avg') or values.get('med') or values.get('min')
                    if response_time is not None:
                        apps.append(app_name)
                        response_times.append(response_time)
                        colors.append(self._get_app_color(app_name))
        
        if apps:
            normalized_apps = [self._normalize_app_name(app) for app in apps]
            bars = ax.bar(normalized_apps, response_times, color=colors, alpha=0.7)
            ax.set_title('Czas odpowiedzi - k6 (Angular, Angular SSR, React, Next.js)', fontweight='bold')
            ax.set_ylabel('Czas (ms)')
            ax.set_xticklabels(normalized_apps, rotation=45, ha='right')
            ax.grid(True, alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{height:.0f}', ha='center', va='bottom', fontsize=8)

    def _plot_k6_error_rate(self, ax, data):
        """Wykres współczynnika błędów dla k6"""
        apps = []
        error_rates = []
        colors = []
        
        for app_name, app_data in data.items():
            if isinstance(app_data, dict) and 'metrics' in app_data:
                failed_metric = app_data['metrics'].get('http_req_failed', {})
                if 'values' in failed_metric:
                    values = failed_metric['values']
                    error_rate = values.get('rate') or values.get('pct') or values.get('percentage')
                    if error_rate is not None:
                        apps.append(app_name)
                        if error_rate <= 1:
                            error_rate = error_rate * 100
                        error_rates.append(error_rate)
                        colors.append(self._get_app_color(app_name))
        
        if apps:
            normalized_apps = [self._normalize_app_name(app) for app in apps]
            bars = ax.bar(normalized_apps, error_rates, color=colors, alpha=0.7)
            ax.set_title('Współczynnik błędów - k6 (Angular, Angular SSR, React, Next.js)', fontweight='bold')
            ax.set_ylabel('Procent błędów (%)')
            ax.set_xticklabels(normalized_apps, rotation=45, ha='right')
            ax.grid(True, alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{height:.2f}%', ha='center', va='bottom', fontsize=8)

    def _plot_stability_csr_vs_ssr(self, ax, data, tool_name):
        """Wykres stabilności CSR vs SSR"""
        csr_apps = []
        ssr_apps = []
        csr_metrics = []
        ssr_metrics = []
        
        for app_name, app_data in data.items():
            if 'SSR' in app_name:
                ssr_apps.append(app_name)
                if tool_name == 'Artillery':

                    if isinstance(app_data, dict):
                        metric = app_data.get('aggregate', {}).get('summaries', {}).get('http.response_time', {}).get('median', 0)
                    else:
                        metric = 0
                else:  
                    if isinstance(app_data, dict):
                        duration_data = app_data.get('metrics', {}).get('http_req_duration', {}).get('values', {})
                        if isinstance(duration_data, dict):
                            metric = duration_data.get('avg') or duration_data.get('med') or duration_data.get('min', 0)
                        else:
                            metric = 0
                    else:
                        metric = 0
                ssr_metrics.append(metric)
            else:
                csr_apps.append(app_name)
                if tool_name == 'Artillery':
                    if isinstance(app_data, dict):
                        metric = app_data.get('aggregate', {}).get('summaries', {}).get('http.response_time', {}).get('median', 0)
                    else:
                        metric = 0
                else: 
                    if isinstance(app_data, dict):
                        duration_data = app_data.get('metrics', {}).get('http_req_duration', {}).get('values', {})
                        if isinstance(duration_data, dict):
                            metric = duration_data.get('avg') or duration_data.get('med') or duration_data.get('min', 0)
                        else:
                            metric = 0
                    else:
                        metric = 0
                csr_metrics.append(metric)
        
        if csr_metrics and ssr_metrics:
            categories = ['CSR (Angular, React)', 'SSR (Angular SSR, Next.js)']
            values = [np.mean(csr_metrics), np.mean(ssr_metrics)]
            colors = [self.rendering_colors['CSR'], self.rendering_colors['SSR']]
            
            bars = ax.bar(categories, values, color=colors, alpha=0.7)
            ax.set_title(f'Stabilność CSR vs SSR - {tool_name}', fontweight='bold')
            ax.set_ylabel('Średni czas odpowiedzi (ms)')
            ax.grid(True, alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{height:.0f}', ha='center', va='bottom', fontweight='bold')

    def _plot_framework_load_performance(self, ax, data, tool_name):
        """Wykres wydajności frameworków pod obciążeniem"""
        angular_metrics = []
        react_metrics = []
        
        for app_name, app_data in data.items():
            if 'Angular' in app_name:
                if tool_name == 'Artillery':
                    if isinstance(app_data, dict):
                        metric = app_data.get('aggregate', {}).get('summaries', {}).get('http.response_time', {}).get('median', 0)
                    else:
                        metric = 0
                else: 
                    if isinstance(app_data, dict):
                        duration_data = app_data.get('metrics', {}).get('http_req_duration', {}).get('values', {})
                        if isinstance(duration_data, dict):
                            metric = duration_data.get('avg') or duration_data.get('med') or duration_data.get('min', 0)
                        else:
                            metric = 0
                    else:
                        metric = 0
                angular_metrics.append(metric)
            elif 'React' in app_name:
                if tool_name == 'Artillery':
                    if isinstance(app_data, dict):
                        metric = app_data.get('aggregate', {}).get('summaries', {}).get('http.response_time', {}).get('median', 0)
                    else:
                        metric = 0
                else: 
                    if isinstance(app_data, dict):
                        duration_data = app_data.get('metrics', {}).get('http_req_duration', {}).get('values', {})
                        if isinstance(duration_data, dict):
                            metric = duration_data.get('avg') or duration_data.get('med') or duration_data.get('min', 0)
                        else:
                            metric = 0
                    else:
                        metric = 0
                react_metrics.append(metric)
        
        if angular_metrics and react_metrics:
            categories = ['Angular (CSR/SSR)', 'React (CSR)']
            values = [np.mean(angular_metrics), np.mean(react_metrics)]
            colors = [self.framework_colors['Angular'], self.framework_colors['React']]
            
            bars = ax.bar(categories, values, color=colors, alpha=0.7)
            ax.set_title(f'Wydajność frameworków - {tool_name}', fontweight='bold')
            ax.set_ylabel('Średni czas odpowiedzi (ms)')
            ax.grid(True, alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{height:.0f}', ha='center', va='bottom', fontweight='bold')

    def _get_app_color(self, app_name):
        """Zwraca kolor dla aplikacji"""
        if 'Angular SSR' in app_name:
            return self.framework_colors['Angular SSR']
        elif 'Angular' in app_name:
            return self.framework_colors['Angular']
        elif 'React' in app_name:
            return self.framework_colors['React']
        elif 'Next.js' in app_name:
            return self.framework_colors['Next.js']
        else:
            return '#666666'

    def _prepare_correlation_data(self):
        """Przygotowuje dane do analizy korelacji"""
        correlation_data = {}
        
        for entry in self.entries:
            app_name = entry['application']
            if app_name not in correlation_data:
                correlation_data[app_name] = {}
            
            for metric, value in entry['metrics'].items():
                if metric not in correlation_data[app_name]:
                    correlation_data[app_name][metric] = []
                correlation_data[app_name][metric].append(value)
        
        return correlation_data

    def _plot_correlation_heatmap(self, ax, correlation_data):
        """Wykres heatmapy korelacji"""
        if not correlation_data:
            return
        
        all_metrics = set()
        for app_data in correlation_data.values():
            all_metrics.update(app_data.keys())
        
        metrics_list = list(all_metrics)
        correlation_matrix = np.zeros((len(metrics_list), len(metrics_list)))
        
        for i, metric1 in enumerate(metrics_list):
            for j, metric2 in enumerate(metrics_list):
                if i == j:
                    correlation_matrix[i, j] = 1.0
                else:
                    values1 = []
                    values2 = []
                    for app_data in correlation_data.values():
                        if metric1 in app_data and metric2 in app_data:
                            metric1_data = app_data[metric1] if isinstance(app_data[metric1], list) else [app_data[metric1]]
                            metric2_data = app_data[metric2] if isinstance(app_data[metric2], list) else [app_data[metric2]]
                            
                            min_len = min(len(metric1_data), len(metric2_data))
                            values1.extend(metric1_data[:min_len])
                            values2.extend(metric2_data[:min_len])
                    
                    if len(values1) > 1 and len(values2) > 1:
                        correlation = np.corrcoef(values1, values2)[0, 1]
                        correlation_matrix[i, j] = correlation if not np.isnan(correlation) else 0
        
        im = ax.imshow(correlation_matrix, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
        
        ax.set_xticks(range(len(metrics_list)))
        ax.set_yticks(range(len(metrics_list)))
        ax.set_xticklabels([self._polish_metric_name(m) for m in metrics_list], rotation=45, ha='right')
        ax.set_yticklabels([self._polish_metric_name(m) for m in metrics_list])
        
        for i in range(len(metrics_list)):
            for j in range(len(metrics_list)):
                if not np.isnan(correlation_matrix[i, j]):
                    text = ax.text(j, i, f'{correlation_matrix[i, j]:.2f}', 
                                 ha="center", va="center", color="black", fontweight='bold')
        
        ax.set_title('Korelacja między metrykami wydajności', fontsize=12, fontweight='bold')
        
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.ax.set_ylabel('Współczynnik korelacji (-1 do 1)', rotation=-90, va="bottom")

    def _plot_fcp_vs_bundle_correlation(self, ax):
        """Wykres korelacji FCP vs Bundle Size"""
        if not self.bundle_entries:
            return
        
        fcp_values = []
        bundle_sizes = []
        app_names = []
        
        for bundle_app in self.bundle_entries:
            app_name = bundle_app['name']
            bundle_size = bundle_app['totalSizeMB']
            
            for entry in self.entries:
                if entry['application'] == app_name and 'firstContentfulPaint' in entry['metrics']:
                    fcp_values.append(entry['metrics']['firstContentfulPaint'])
                    bundle_sizes.append(bundle_size)
                    app_names.append(app_name)
                    break
        
        if fcp_values and bundle_sizes:
            colors = [self._get_app_color(name) for name in app_names]
            ax.scatter(bundle_sizes, fcp_values, c=colors, alpha=0.7, s=100)
            
            for i, name in enumerate(app_names):
                normalized_name = self._normalize_app_name(name)
                ax.annotate(normalized_name, (bundle_sizes[i], fcp_values[i]), 
                           xytext=(5, 5), textcoords='offset points', fontsize=8)
            
            if len(fcp_values) > 1:
                z = np.polyfit(bundle_sizes, fcp_values, 1)
                p = np.poly1d(z)
                ax.plot(bundle_sizes, p(bundle_sizes), "r--", alpha=0.8)
                
                correlation = np.corrcoef(bundle_sizes, fcp_values)[0, 1]
                ax.text(0.05, 0.95, f'Korelacja: {correlation:.2f}', 
                       transform=ax.transAxes, bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            
            ax.set_xlabel('Rozmiar Bundle (MB)')
            ax.set_ylabel('First Contentful Paint (ms)')
            ax.set_title('Korelacja FCP vs Bundle Size')
            ax.grid(True, alpha=0.3)

    def _normalize_app_name(self, app_name: str) -> str:
        """Normalizuje nazwy aplikacji do poprawnych etykiet"""
        app_lower = app_name.lower()
        if 'angular-ssr' in app_lower or 'angularssr' in app_lower or 'angular ssr' in app_lower:
            return 'Angular SSR'
        elif 'angular' in app_lower and 'ssr' not in app_lower:
            return 'Angular'
        elif 'react' in app_lower:
            return 'React'
        elif 'nextjs' in app_lower or 'next.js' in app_lower:
            return 'Next.js'
        else:
            return app_name

    def _polish_metric_name(self, key: str) -> str:
        """Polskie nazwy metryk"""
        names = {
            'firstContentfulPaint': 'Pierwsze Wyrenderowanie (FCP)',
            'largestContentfulPaint': 'Największe Wyrenderowanie (LCP)',
            'firstInputDelay': 'Opóźnienie Wejścia (FID)',
            'cumulativeLayoutShift': 'Przesunięcie Layoutu (CLS)',
            'speedIndex': 'Indeks Szybkości',
            'totalBlockingTime': 'Czas Blokowania (TBT)',
            'timeToFirstByte': 'Czas do Pierwszego Bajtu (TTFB)',
            'interactive': 'Interaktywność (TTI)',
            'domContentLoaded': 'DOM Gotowy',
            'loadEvent': 'Zdarzenie Ładowania',
            'firstPaint': 'Pierwsze Malowanie',
            'domInteractive': 'DOM Interaktywny',
            'domComplete': 'DOM Kompletny',
        }
        return names.get(key, key)

    def generate_all_charts(self):
        """Generuje wszystkie wykresy dla pracy magisterskiej"""
        
        
        self._process_documents()
        self._load_bundle_analysis()
        
        if not self.entries:
            return

        self._create_core_web_vitals_comparison()
        self._create_framework_performance_comparison()
        self._create_rendering_type_analysis()
        self._create_bundle_size_comparison()
        self._create_performance_score_comparison()
        self._create_comprehensive_analysis()
        self._create_load_testing_comparison()
        self._create_application_stability_analysis()
        self._create_framework_load_performance()
        self._create_performance_correlation_analysis()
        


if __name__ == "__main__":
    generator = ChartGenerator()
    generator.generate_all_charts()
