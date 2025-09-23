#!/usr/bin/env python3

import os
import json
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path
import numpy as np
from typing import Dict, Any, List, Tuple

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9

class ResultsAnalyzer:
    
    def __init__(self):
        self.levels = [
            {'name': 'Minimalna', 'path': './basic-results'},
            {'name': 'Średnia', 'path': './semi-advanced-results'},
            {'name': 'Wysoka', 'path': './advanced-results'}
        ]
        
        self.applications = [
            {'name': 'Angular', 'folder': 'angular'},
            {'name': 'Angular SSR', 'folder': 'angular-ssr'},
            {'name': 'Next.js', 'folder': 'nextjs'},
            {'name': 'React', 'folder': 'react'}
        ]
        
        self.level_colors = ['#1f77b4', '#ff7f0e', '#2ca02c'] 
        

        self.app_colors = {
            'Angular': '#E23237',     
            'Angular SSR': '#B52E31',  
            'React': '#61DAFB',       
            'Next.js': '#000000'      
        }
        
        self.chart_colors = {
            'primary': ['#2E86AB', '#A23B72', '#F18F01'],          
            'secondary': ['#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57'], 
            'k6': ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57'], 
            'artillery': ['#4ECDC4', '#45B7D1', '#96CEB4', '#FF6B6B'], 
            'performance': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'], 
            'metrics': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'] 
        }
        
        self.metric_colors = {
            'response_time': '#1f77b4',      
            'response_time_p95': '#ff7f0e', 
            'response_time_p99': '#2ca02c',  
            'users': '#d62728',              
            'request_rate': '#9467bd',       
            'error_rate': '#e377c2',         
            'requests_per_second': '#8c564b' 
        }
        
        self.rendering_colors = {
            'CSR': '#FF6B6B',
            'SSR': '#4ECDC4'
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
        
        self.charts_dir = './wykresy-results'
        os.makedirs(self.charts_dir, exist_ok=True)
        
        self.app_folders = {
            'Angular': 'angular',
            'Angular SSR': 'angular-ssr', 
            'Next.js': 'nextjs',
            'React': 'react'
        }
        
        self._create_app_folders()
        
        self.bundle_data = {}
        self.performance_data = {}
        self.load_test_data = {}
    
    def _create_app_folders(self):
        for app_name, folder_name in self.app_folders.items():
            folder_path = os.path.join(self.charts_dir, folder_name)
            os.makedirs(folder_path, exist_ok=True)
    
    def _get_app_folder_path(self, app_name: str) -> str:
        if app_name in self.app_folders:
            return os.path.join(self.charts_dir, self.app_folders[app_name])
        return self.charts_dir
        
    def load_bundle_analysis(self):
        
        
        for level in self.levels:
            bundle_file = os.path.join(level['path'], 'bundle-analysis', 'bundle-analysis.json')
            if os.path.exists(bundle_file):
                try:
                    with open(bundle_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        self.bundle_data[level['name']] = data
                except Exception as e:
                    pass
            else:
                pass
    
    def load_performance_data(self):
        
        
        for level in self.levels:
            json_dir = os.path.join(level['path'], 'json-results')
            if not os.path.exists(json_dir):
                
                continue
                
            level_data = {}
            json_files = [f for f in os.listdir(json_dir) if f.endswith('.json')]
            
            for filename in json_files:
                filepath = os.path.join(json_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        
                        app_name = self._normalize_app_name(data.get('application', ''))
                        tool = self._normalize_tool_name(data.get('tool', ''))
                        
                        if app_name not in level_data:
                            level_data[app_name] = {}
                        
                        level_data[app_name][tool] = data
                        
                except Exception as e:
                    pass
            
            self.performance_data[level['name']] = level_data
    
    def load_load_test_data(self):
        
        
        for level in self.levels:
            reports_dir = os.path.join(level['path'], 'reports')
            if not os.path.exists(reports_dir):
                
                continue
            
            level_data = {'artillery': {}, 'k6': {}}
            
            artillery_files = [f for f in os.listdir(reports_dir) if f.startswith('artillery-') and f.endswith('.json')]
            for filename in artillery_files:
                filepath = os.path.join(reports_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        app_name = self._extract_app_name_from_filename(filename)
                        level_data['artillery'][app_name] = data
                except Exception as e:
                    pass
            
            k6_files = [f for f in os.listdir(reports_dir) if f.startswith('k6-') and f.endswith('.json')]
            for filename in k6_files:
                filepath = os.path.join(reports_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        app_name = self._extract_app_name_from_filename(filename)
                        level_data['k6'][app_name] = data
                except Exception as e:
                    pass
            
            self.load_test_data[level['name']] = level_data
    
    def _normalize_app_name(self, app_name: str) -> str:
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
    
    def _normalize_tool_name(self, tool_name: str) -> str:
        tool_lower = str(tool_name).lower()
        if 'lighthouse' in tool_lower:
            return 'lighthouse'
        elif 'playwright' in tool_lower:
            return 'playwright'
        else:
            return 'lighthouse'
    
    def _extract_app_name_from_filename(self, filename: str) -> str:
        name = filename.replace('k6-', '').replace('artillery-', '').replace('.json', '')
        
        if 'angular-ssr' in name or 'angularssr' in name:
            return 'Angular SSR'
        elif 'angular' in name:
            return 'Angular'
        elif 'react' in name:
            return 'React'
        elif 'nextjs' in name or 'next.js' in name:
            return 'Next.js'
        else:
            return 'Unknown'
    
    def _determine_rendering_type(self, app_name: str) -> str:
        if 'SSR' in app_name or 'Next.js' in app_name:
            return 'SSR'
        else:
            return 'CSR'
    

    
    def _polish_metric_name(self, key: str) -> str:
        names = {
            'firstContentfulPaint': 'Pierwsze Wyrenderowanie Treści (FCP)',
            'largestContentfulPaint': 'Największe Wyrenderowanie Treści (LCP)',
            'firstInputDelay': 'Opóźnienie Pierwszego Wejścia (FID)',
            'cumulativeLayoutShift': 'Skumulowane Przesunięcie Layoutu (CLS)',
            
            'speedIndex': 'Indeks Szybkości (SI)',
            'totalBlockingTime': 'Całkowity Czas Blokowania (TBT)',
            'timeToFirstByte': 'Czas do Pierwszego Bajtu (TTFB)',
            'interactive': 'Czas do Interaktywności (TTI)',
            'firstPaint': 'Pierwsze Malowanie (FP)',
            'firstMeaningfulPaint': 'Pierwsze Znaczące Malowanie (FMP)',
            'firstCPUIdle': 'Pierwsza Bezczynność CPU (FCI)',
            'maxPotentialFID': 'Maksymalne Potencjalne FID (MPFID)',
            
            'domContentLoaded': 'DOM Załadowany (DCL)',
            'loadEvent': 'Zdarzenie Ładowania (LE)',
            'domInteractive': 'DOM Interaktywny (DI)',
            'domComplete': 'DOM Kompletny (DC)',
            
            'networkServerLatency': 'Opóźnienie Serwera Sieciowego',
            'networkRTT': 'Round Trip Time Sieci',
            
            'totalByteWeight': 'Całkowita Waga Bajtów',
            'unusedCssRules': 'Nieużywane Reguły CSS',
            'unusedJavaScript': 'Nieużywany JavaScript',
            'renderBlockingResources': 'Zasoby Blokujące Renderowanie',
            
            'colorContrast': 'Kontrast Kolorów',
            'imageAlt': 'Tekst Alternatywny Obrazów',
            'linkText': 'Tekst Linków',
            'buttonName': 'Nazwa Przycisków',
            
            'metaDescription': 'Meta Opis',
            'titleTag': 'Tag Tytułu',
            'canonical': 'Link Kanoniczny',
            'robotsTxt': 'Plik Robots.txt',
            
            'bundle_size': 'Rozmiar Bundle',
            'totalSizeMB': 'Całkowity Rozmiar (MB)',
            'javascript': 'JavaScript',
            'css': 'CSS',
            'html': 'HTML',
            'other': 'Inne',
            
            'performance': 'Wynik Wydajności',
            'accessibility': 'Wynik Dostępności',
            'bestPractices': 'Wynik Najlepszych Praktyk',
            'seo': 'Wynik SEO',
            'pwa': 'Wynik PWA',
        }
        return names.get(key, key)
    
    def create_bundle_size_comparison_chart(self):
        
        
        if not self.bundle_data:
            print('Brak danych bundle size')
            return
        
        apps_data = {}
        for level_name, level_data in self.bundle_data.items():
            if 'applications' in level_data:
                for app in level_data['applications']:
                    app_name = app['name']
                    if app_name not in apps_data:
                        apps_data[app_name] = {}
                    apps_data[app_name][level_name] = app['totalSizeMB']
        
        for app_name, complexity_data in apps_data.items():
            if len(complexity_data) == 3: 
                self._create_individual_bundle_chart(app_name, complexity_data)
        
        self._create_summary_bundle_chart(apps_data)
    
    def _create_individual_bundle_chart(self, app_name: str, complexity_data: Dict[str, float]):
        """Tworzy pojedynczy wykres bundle size dla aplikacji"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        complexities = list(complexity_data.keys())
        sizes = list(complexity_data.values())
        
        bars = ax.bar(complexities, sizes, 
                     color=self.level_colors, 
                     alpha=0.8, 
                     edgecolor='#2c3e50', 
                     linewidth=2)
        
        for bar, size in zip(bars, sizes):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + height*0.02,
                   f'{size:.2f} MB', 
                   ha='center', 
                   va='bottom', 
                   fontweight='bold',
                   fontsize=11,
                   color='#2c3e50')
        
        ax.set_title(f'{app_name} - Analiza rozmiaru aplikacji', 
                    fontsize=16, 
                    fontweight='bold', 
                    pad=20,
                    color='#2c3e50')
        
        ax.set_ylabel('Rozmiar aplikacji (MB)', fontsize=12, fontweight='bold')
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=12, fontweight='bold')
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        ax.tick_params(axis='x', rotation=15, labelsize=11)
        ax.tick_params(axis='y', labelsize=10)
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        safe_name = app_name.replace(' ', '-').replace('(', '').replace(')', '')
        app_folder = self._get_app_folder_path(app_name)
        output_file = os.path.join(app_folder, f'{safe_name}-bundle-size.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        print(f'Wykres {app_name} zapisany jako: {output_file}')
        
        plt.close()
    
    def _create_summary_bundle_chart(self, apps_data: Dict[str, Dict[str, float]]):
        """Tworzy wykres podsumowujący bundle size"""
        fig, ax = plt.subplots(figsize=(14, 8))
        
        app_names = []
        basic_sizes = []
        semi_sizes = []
        advanced_sizes = []
        
        for app_name, complexity_data in apps_data.items():
            if len(complexity_data) == 3:
                app_names.append(app_name)
                basic_sizes.append(complexity_data.get('Minimalna', 0))
                semi_sizes.append(complexity_data.get('Średnia', 0))
                advanced_sizes.append(complexity_data.get('Wysoka', 0))
        
        x = np.arange(len(app_names))
        width = 0.25
        
        bars1 = ax.bar(x - width, basic_sizes, width, label='Minimalna', 
                      color=self.level_colors[0], alpha=0.8, edgecolor='#2c3e50', linewidth=1.5)
        bars2 = ax.bar(x, semi_sizes, width, label='Średnia', 
                      color=self.level_colors[1], alpha=0.8, edgecolor='#2c3e50', linewidth=1.5)
        bars3 = ax.bar(x + width, advanced_sizes, width, label='Wysoka', 
                      color=self.level_colors[2], alpha=0.8, edgecolor='#2c3e50', linewidth=1.5)
        
        ax.set_xlabel('Framework', fontsize=14, fontweight='bold')
        ax.set_ylabel('Rozmiar aplikacji (MB)', fontsize=14, fontweight='bold')
        ax.set_title('Porównanie rozmiarów aplikacji - wszystkie frameworki', 
                    fontsize=16, fontweight='bold', pad=20)
        
        ax.set_xticks(x)
        ax.set_xticklabels(app_names, fontsize=11)
        
        ax.legend(title='Poziom złożoności funkcjonalnej', title_fontsize=12, fontsize=11)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        for bars in [bars1, bars2, bars3]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                           f'{height:.1f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        output_file = os.path.join(self.charts_dir, 'podsumowanie-bundle-complexity.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        print(f'Wykres podsumowujący zapisany jako: {output_file}')
        
        plt.close()
    
    def create_performance_comparison_chart(self):
        """Wykres 2: Porównanie wydajności dla każdej aplikacji przez poziomy złożoności"""
        
        
        if not self.performance_data:
            print('Brak danych wydajności')
            return
        
        metrics_to_analyze = [
            'firstContentfulPaint',
            'largestContentfulPaint', 
            'firstInputDelay',
            'cumulativeLayoutShift',
            'speedIndex',
            'totalBlockingTime',
            'timeToFirstByte',
            'interactive',
            'firstPaint',
            'domContentLoaded',
            'loadEvent'
        ]
        
        for metric in metrics_to_analyze:
            self._create_metric_comparison_chart(metric)
        
        self._create_all_metrics_chart_per_app(metrics_to_analyze)
        
        self._create_playwright_charts(metrics_to_analyze)
        

    
    def _create_metric_comparison_chart(self, metric_name: str):
        """Tworzy wykres porównania dla konkretnej metryki"""
        
        
        apps_metric_data = {}
        for level_name, level_data in self.performance_data.items():
            for app_name, app_data in level_data.items():
                if app_name not in apps_metric_data:
                    apps_metric_data[app_name] = {}
                
                if 'lighthouse' in app_data:
                    lighthouse_data = app_data['lighthouse']
                    if 'pages' in lighthouse_data:
                        for page_data in lighthouse_data['pages'].values():
                            if 'runs' in page_data and page_data['runs']:
                                run = page_data['runs'][0]
                                if 'metrics' in run and metric_name in run['metrics']:
                                    apps_metric_data[app_name][level_name] = run['metrics'][metric_name]
                                    break
        
        for app_name, level_data in apps_metric_data.items():
            if len(level_data) == 3:  
                self._create_individual_performance_chart(app_name, level_data, metric_name)
        
        self._create_summary_performance_chart(apps_metric_data, metric_name)
    
    def _create_all_metrics_chart_per_app(self, metrics_to_analyze: list):
        """Tworzy wykresy wszystkich metryk na jednym wykresie dla każdej aplikacji"""
        
        
        all_apps = set()
        for level_data in self.performance_data.values():
            all_apps.update(level_data.keys())
        
        for app_name in all_apps:
            
            self._create_single_app_all_metrics_chart(app_name, metrics_to_analyze)
    
    def _create_single_app_all_metrics_chart(self, app_name: str, metrics_to_analyze: list):
        """Tworzy wykres wszystkich metryk dla jednej aplikacji przez poziomy"""
        app_metrics_data = {}
        
        for level_name, level_data in self.performance_data.items():
            if app_name in level_data:
                app_data = level_data[app_name]
                if 'lighthouse' in app_data:
                    lighthouse_data = app_data['lighthouse']
                    if 'pages' in lighthouse_data:
                        for page_data in lighthouse_data['pages'].values():
                            if 'runs' in page_data and page_data['runs']:
                                run = page_data['runs'][0]
                                if 'metrics' in run:
                                    app_metrics_data[level_name] = run['metrics']
                                    break
        
        if len(app_metrics_data) != 3:
            
            return
        
        levels = ['Minimalna', 'Średnia', 'Wysoka']
        metrics_data = {}
        
        for metric in metrics_to_analyze:
            metrics_data[metric] = []
            for level in levels:
                if level in app_metrics_data and metric in app_metrics_data[level]:
                    metrics_data[metric].append(app_metrics_data[level][metric])
                else:
                    metrics_data[metric].append(0)
        
        fig, ax = plt.subplots(figsize=(16, 10))
        
        x = np.arange(len(levels))
        width = 0.08  
        
        metric_colors = plt.cm.Set3(np.linspace(0, 1, len(metrics_to_analyze)))
        
        bars = []
        for i, (metric, values) in enumerate(metrics_data.items()):
            bar = ax.bar(x + i * width, values, width, 
                        label=self._polish_metric_name(metric),
                        color=metric_colors[i], 
                        alpha=0.8, 
                        edgecolor='#2c3e50', 
                        linewidth=1)
            bars.append(bar)
        
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=14, fontweight='bold')
        ax.set_ylabel('Wartość metryki', fontsize=14, fontweight='bold')
        ax.set_title(f'{app_name} - Wszystkie metryki wydajności przez poziomy złożoności funkcjonalnej', 
                    fontsize=16, fontweight='bold', pad=20)
        
        ax.set_xticks(x + width * (len(metrics_to_analyze) - 1) / 2)
        ax.set_xticklabels(levels, fontsize=12)
        
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=10)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        safe_name = app_name.replace(' ', '-').replace('(', '').replace(')', '')
        app_folder = self._get_app_folder_path(app_name)
        output_file = os.path.join(app_folder, f'{safe_name}-wszystkie-metryki.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        print(f'Wykres wszystkich metryk dla {app_name} zapisany jako: {output_file}')
        
        plt.close()
    
    def _create_playwright_charts(self, metrics_to_analyze: list):
        """Tworzy wykresy z danych Playwright dla każdej aplikacji"""
        
        
        all_apps = set()
        for level_data in self.performance_data.values():
            all_apps.update(level_data.keys())
        
        for app_name in all_apps:
            
            self._create_single_app_playwright_chart(app_name, metrics_to_analyze)
    
    def _create_single_app_playwright_chart(self, app_name: str, metrics_to_analyze: list):
        """Tworzy wykresy Playwright dla jednej aplikacji przez poziomy"""
        app_playwright_data = {}
        
        for level_name, level_data in self.performance_data.items():
            if app_name in level_data:
                app_data = level_data[app_name]
                if 'playwright' in app_data:
                    playwright_data = app_data['playwright']
                    if 'pages' in playwright_data:
                        for page_data in playwright_data['pages'].values():
                            if 'runs' in page_data and page_data['runs']:
                                run = page_data['runs'][0]
                                if 'metrics' in run:
                                    app_playwright_data[level_name] = run['metrics']
                                    break
        
        if len(app_playwright_data) != 3:
            
            return
        
        levels = ['Minimalna', 'Średnia', 'Wysoka']
        playwright_metrics_data = {}
        
        for metric in metrics_to_analyze:
            playwright_metrics_data[metric] = []
            for level in levels:
                if level in app_playwright_data and metric in app_playwright_data[level]:
                    playwright_metrics_data[metric].append(app_playwright_data[level][metric])
                else:
                    playwright_metrics_data[metric].append(0)
        
        fig, ax = plt.subplots(figsize=(16, 10))
        
        x = np.arange(len(levels))
        width = 0.08 
        
        metric_colors = plt.cm.Set2(np.linspace(0, 1, len(metrics_to_analyze)))
        
        bars = []
        for i, (metric, values) in enumerate(playwright_metrics_data.items()):
            bar = ax.bar(x + i * width, values, width, 
                        label=f"{self._polish_metric_name(metric)} (Playwright)",
                        color=metric_colors[i], 
                        alpha=0.8, 
                        edgecolor='#2c3e50', 
                        linewidth=1)
            bars.append(bar)
        
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=14, fontweight='bold')
        ax.set_ylabel('Wartość metryki', fontsize=14, fontweight='bold')
        ax.set_title(f'{app_name} - Wszystkie metryki Playwright przez poziomy złożoności funkcjonalnej', 
                    fontsize=16, fontweight='bold', pad=20)
        
        ax.set_xticks(x + width * (len(metrics_to_analyze) - 1) / 2)
        ax.set_xticklabels(levels, fontsize=12)
        
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=10)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        safe_name = app_name.replace(' ', '-').replace('(', '').replace(')', '')
        app_folder = self._get_app_folder_path(app_name)
        output_file = os.path.join(app_folder, f'{safe_name}-playwright-wszystkie-metryki.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        print(f'Wykres Playwright dla {app_name} zapisany jako: {output_file}')
        
        plt.close()
    

    

    

    

    

    

    

    

    

    

    

    

    

    

    


    








 

    

    

        """Tworzy zaawansowane analizy wydajności"""
        
        

        

        

        

        

    

    

    

    

    

    
    def _create_individual_performance_chart(self, app_name: str, complexity_data: Dict[str, float], metric_name: str):
        """Tworzy pojedynczy wykres wydajności dla aplikacji"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        complexities = list(complexity_data.keys())
        values = list(complexity_data.values())
        
        bars = ax.bar(complexities, values, 
                     color=self.level_colors, 
                     alpha=0.8, 
                     edgecolor='#2c3e50', 
                     linewidth=2)
        
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + height*0.02,
                   f'{value:.0f} ms', 
                   ha='center', 
                   va='bottom', 
                   fontweight='bold',
                   fontsize=11,
                   color='#2c3e50')
        
        ax.set_title(f'{app_name} - {self._polish_metric_name(metric_name)}', 
                    fontsize=16, 
                    fontweight='bold', 
                    pad=20,
                    color='#2c3e50')
        
        ax.set_ylabel('Czas (ms)', fontsize=12, fontweight='bold')
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=12, fontweight='bold')
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        ax.tick_params(axis='x', rotation=15, labelsize=11)
        ax.tick_params(axis='y', labelsize=10)
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        safe_name = app_name.replace(' ', '-').replace('(', '').replace(')', '')
        app_folder = self._get_app_folder_path(app_name)
        output_file = os.path.join(app_folder, f'{safe_name}-performance-{metric_name.lower()}.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        
        
        plt.close()
    
    def _create_summary_performance_chart(self, apps_data: Dict[str, Dict[str, float]], metric_name: str):
        """Tworzy wykres podsumowujący wydajności"""
        fig, ax = plt.subplots(figsize=(14, 8))
        
        app_names = []
        basic_values = []
        semi_values = []
        advanced_values = []
        
        for app_name, complexity_data in apps_data.items():
            if len(complexity_data) == 3:
                app_names.append(app_name)
                basic_values.append(complexity_data.get('Minimalna', 0))
                semi_values.append(complexity_data.get('Średnia', 0))
                advanced_values.append(complexity_data.get('Wysoka', 0))
        
        x = np.arange(len(app_names))
        width = 0.25
        
        bars1 = ax.bar(x - width, basic_values, width, label='Minimalna', 
                      color=self.level_colors[0], alpha=0.8, edgecolor='#2c3e50', linewidth=1.5)
        bars2 = ax.bar(x, semi_values, width, label='Średnia', 
                      color=self.level_colors[1], alpha=0.8, edgecolor='#2c3e50', linewidth=1.5)
        bars3 = ax.bar(x + width, advanced_values, width, label='Wysoka', 
                      color=self.level_colors[2], alpha=0.8, edgecolor='#2c3e50', linewidth=1.5)
        
        ax.set_xlabel('Framework', fontsize=14, fontweight='bold')
        ax.set_ylabel('Czas (ms)', fontsize=14, fontweight='bold')
        ax.set_title(f'Porównanie {self._polish_metric_name(metric_name)} - wszystkie frameworki', 
                    fontsize=16, fontweight='bold', pad=20)
        
        ax.set_xticks(x)
        ax.set_xticklabels(app_names, fontsize=11)
        
        ax.legend(title='Poziom złożoności funkcjonalnej', title_fontsize=12, fontsize=11)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        for bars in [bars1, bars2, bars3]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                           f'{height:.0f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        output_file = os.path.join(self.charts_dir, f'podsumowanie-performance-{metric_name.lower()}.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        
        
        plt.close()
    
    def create_csr_vs_ssr_comparison(self):
        """Wykres 3: Porównanie CSR vs SSR przez poziomy złożoności"""
        
        
        if not self.bundle_data:
            print('Brak danych bundle size')
            return
        
        csr_data = {'Minimalna': [], 'Średnia': [], 'Wysoka': []}
        ssr_data = {'Minimalna': [], 'Średnia': [], 'Wysoka': []}
        
        for level_name, level_data in self.bundle_data.items():
            if 'applications' in level_data:
                for app in level_data['applications']:
                    app_name = app['name']
                    size = app['totalSizeMB']
                    rendering_type = self._determine_rendering_type(app_name)
                    
                    if rendering_type == 'CSR':
                        csr_data[level_name].append(size)
                    else:
                        ssr_data[level_name].append(size)
        
        csr_means = [np.mean(csr_data[level]) if csr_data[level] else 0 for level in ['Minimalna', 'Średnia', 'Wysoka']]
        ssr_means = [np.mean(ssr_data[level]) if ssr_data[level] else 0 for level in ['Minimalna', 'Średnia', 'Wysoka']]
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        x = np.arange(3)
        width = 0.35
        
        bars1 = ax.bar(x - width/2, csr_means, width, label='CSR (Angular, React)', 
                      color=self.rendering_colors['CSR'], alpha=0.8, edgecolor='#2c3e50', linewidth=2)
        bars2 = ax.bar(x + width/2, ssr_means, width, label='SSR (Angular SSR, Next.js)', 
                      color=self.rendering_colors['SSR'], alpha=0.8, edgecolor='#2c3e50', linewidth=2)
        
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=14, fontweight='bold')
        ax.set_ylabel('Średni rozmiar aplikacji (MB)', fontsize=14, fontweight='bold')
        ax.set_title('Porównanie CSR vs SSR przez poziomy złożoności funkcjonalnej', 
                    fontsize=16, fontweight='bold', pad=20)
        
        ax.set_xticks(x)
        ax.set_xticklabels(['Minimalna', 'Średnia', 'Wysoka'], fontsize=12)
        
        ax.legend(title='Typ renderowania', title_fontsize=12, fontsize=11)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                           f'{height:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        output_file = os.path.join(self.charts_dir, 'csr-vs-ssr-complexity.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        
        
        plt.close()
    
    def create_angular_vs_react_comparison(self):
        """Wykres 4: Porównanie Angular vs React przez poziomy złożoności"""
        
        
        if not self.bundle_data:
            print('Brak danych bundle size')
            return
        
        angular_data = {'Minimalna': [], 'Średnia': [], 'Wysoka': []}
        react_data = {'Minimalna': [], 'Średnia': [], 'Wysoka': []}
        
        for level_name, level_data in self.bundle_data.items():
            if 'applications' in level_data:
                for app in level_data['applications']:
                    app_name = app['name']
                    size = app['totalSizeMB']
                    
                    if 'Angular' in app_name:
                        angular_data[level_name].append(size)
                    elif 'React' in app_name:
                        react_data[level_name].append(size)
        
        angular_means = [np.mean(angular_data[level]) if angular_data[level] else 0 for level in ['Minimalna', 'Średnia', 'Wysoka']]
        react_means = [np.mean(react_data[level]) if react_data[level] else 0 for level in ['Minimalna', 'Średnia', 'Wysoka']]
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        x = np.arange(3)
        width = 0.35
        
        bars1 = ax.bar(x - width/2, angular_means, width, label='Angular (CSR/SSR)', 
                      color=self.app_colors['Angular'], alpha=0.8, edgecolor='#2c3e50', linewidth=2)
        bars2 = ax.bar(x + width/2, react_means, width, label='React (CSR)', 
                      color=self.app_colors['React'], alpha=0.8, edgecolor='#2c3e50', linewidth=2)
        
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=14, fontweight='bold')
        ax.set_ylabel('Średni rozmiar aplikacji (MB)', fontsize=14, fontweight='bold')
        ax.set_title('Porównanie Angular vs React przez poziomy złożoności funkcjonalnej', 
                    fontsize=16, fontweight='bold', pad=20)
        
        ax.set_xticks(x)
        ax.set_xticklabels(['Minimalna', 'Średnia', 'Wysoka'], fontsize=12)
        
        ax.legend(title='Framework', title_fontsize=12, fontsize=11)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                           f'{height:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        output_file = os.path.join(self.charts_dir, 'angular-vs-react-complexity.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        
        
        plt.close()
    
    def create_lighthouse_vs_playwright_comparison(self):
        """Wykres 5: Porównanie narzędzi testowych - Lighthouse vs Playwright"""
        
        
        if not self.performance_data:
            print('Brak danych wydajności')
            return
        
        lighthouse_data = {'Minimalna': [], 'Średnia': [], 'Wysoka': []}
        playwright_data = {'Minimalna': [], 'Średnia': [], 'Wysoka': []}
        
        for level_name, level_data in self.performance_data.items():
            for app_name, app_data in level_data.items():
                if 'lighthouse' in app_data:
                    lighthouse_data[level_name].append(self._extract_fcp_from_lighthouse(app_data['lighthouse']))
                
                if 'playwright' in app_data:
                    playwright_data[level_name].append(self._extract_fcp_from_playwright(app_data['playwright']))
        
        lighthouse_means = [np.mean([v for v in lighthouse_data[level] if v > 0]) if lighthouse_data[level] else 0 
                           for level in ['Minimalna', 'Średnia', 'Wysoka']]
        playwright_means = [np.mean([v for v in playwright_data[level] if v > 0]) if playwright_data[level] else 0 
                           for level in ['Minimalna', 'Średnia', 'Wysoka']]
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        x = np.arange(3)
        width = 0.35
        
        bars1 = ax.bar(x - width/2, lighthouse_means, width, label='Lighthouse', 
                      color='#4285F4', alpha=0.8, edgecolor='#2c3e50', linewidth=2)
        bars2 = ax.bar(x + width/2, playwright_means, width, label='Playwright', 
                      color='#34A853', alpha=0.8, edgecolor='#2c3e50', linewidth=2)
        
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=14, fontweight='bold')
        ax.set_ylabel('Średni czas Pierwszego Wyrenderowania Treści (ms)', fontsize=14, fontweight='bold')
        ax.set_title('Porównanie narzędzi testowych: Lighthouse vs Playwright', 
                    fontsize=16, fontweight='bold', pad=20)
        
        ax.set_xticks(x)
        ax.set_xticklabels(['Minimalna', 'Średnia', 'Wysoka'], fontsize=12)
        
        ax.legend(title='Narzędzie testowe', title_fontsize=12, fontsize=11)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                           f'{height:.0f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        output_file = os.path.join(self.charts_dir, 'lighthouse-vs-playwright-comparison.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        
        
        plt.close()
    

    

    
    def create_performance_scores_comparison(self):
        """Wykres 8: Porównanie wszystkich wyników (scores) z Lighthouse"""
        
        
        if not self.performance_data:
            print('Brak danych wydajności')
            return
        
        scores_to_analyze = [
            'performance',
            'accessibility', 
            'bestPractices',
            'seo'
        ]
        
        for score in scores_to_analyze:
            self._create_score_comparison_chart(score)
        
        self._create_all_scores_chart_per_app(scores_to_analyze)
    
    def _create_score_comparison_chart(self, score_name: str):
        """Tworzy wykres porównania dla konkretnego wyniku"""
        
        
        apps_score_data = {}
        for level_name, level_data in self.performance_data.items():
            for app_name, app_data in level_data.items():
                if app_name not in apps_score_data:
                    apps_score_data[app_name] = {}
                
                if 'lighthouse' in app_data:
                    lighthouse_data = app_data['lighthouse']
                    if 'pages' in lighthouse_data:
                        for page_data in lighthouse_data['pages'].values():
                            if 'runs' in page_data and page_data['runs']:
                                run = page_data['runs'][0]
                                if 'scores' in run and score_name in run['scores']:
                                    apps_score_data[app_name][level_name] = run['scores'][score_name]
                                    break
        
        for app_name, level_data in apps_score_data.items():
            if len(level_data) == 3:  
                self._create_individual_score_chart(app_name, level_data, score_name)
        
        self._create_summary_score_chart(apps_score_data, score_name)
    
    def _create_all_scores_chart_per_app(self, scores_to_analyze: list):
        """Tworzy wykresy wszystkich wyników na jednym wykresie dla każdej aplikacji"""
        
        
        all_apps = set()
        for level_data in self.performance_data.values():
            all_apps.update(level_data.keys())
        
        for app_name in all_apps:
            
            self._create_single_app_all_scores_chart(app_name, scores_to_analyze)
    
    def _create_single_app_all_scores_chart(self, app_name: str, scores_to_analyze: list):
        """Tworzy wykres wszystkich wyników dla jednej aplikacji przez poziomy"""
        app_scores_data = {}
        
        for level_name, level_data in self.performance_data.items():
            if app_name in level_data:
                app_data = level_data[app_name]
                if 'lighthouse' in app_data:
                    lighthouse_data = app_data['lighthouse']
                    if 'pages' in lighthouse_data:
                        for page_data in lighthouse_data['pages'].values():
                            if 'runs' in page_data and page_data['runs']:
                                run = page_data['runs'][0]
                                if 'scores' in run:
                                    app_scores_data[level_name] = run['scores']
                                    break
        
        if len(app_scores_data) != 3:
            
            return
        
        levels = ['Minimalna', 'Średnia', 'Wysoka']
        scores_data = {}
        
        for score in scores_to_analyze:
            scores_data[score] = []
            for level in levels:
                if level in app_scores_data and score in app_scores_data[level]:
                    scores_data[score].append(app_scores_data[level][score])
                else:
                    scores_data[score].append(0)
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        x = np.arange(len(levels))
        width = 0.2 
        
        score_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
        
        bars = []
        for i, (score, values) in enumerate(scores_data.items()):
            bar = ax.bar(x + i * width, values, width, 
                        label=self._polish_metric_name(score),
                        color=score_colors[i], 
                        alpha=0.8, 
                        edgecolor='#2c3e50', 
                        linewidth=2)
            bars.append(bar)
        
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=14, fontweight='bold')
        ax.set_ylabel('Wynik (%)', fontsize=14, fontweight='bold')
        ax.set_title(f'{app_name} - Wszystkie wyniki Lighthouse przez poziomy złożoności funkcjonalnej', 
                    fontsize=16, fontweight='bold', pad=20)
        
        ax.set_xticks(x + width * (len(scores_to_analyze) - 1) / 2)
        ax.set_xticklabels(levels, fontsize=12)
        
        ax.set_ylim(0, 100)
        
        ax.legend(title='Kategoria wyniku', title_fontsize=12, fontsize=11)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        for bars_group in bars:
            for bar in bars_group:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                           f'{height:.0f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        safe_name = app_name.replace(' ', '-').replace('(', '').replace(')', '')
        app_folder = self._get_app_folder_path(app_name)
        output_file = os.path.join(app_folder, f'{safe_name}-wszystkie-wyniki.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        
        
        plt.close()
    
    def _create_individual_score_chart(self, app_name: str, level_data: Dict[str, float], score_name: str):
        """Tworzy pojedynczy wykres wyniku dla aplikacji"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        levels = list(level_data.keys())
        values = list(level_data.values())
        
        bars = ax.bar(levels, values, 
                     color=self.level_colors, 
                     alpha=0.8, 
                     edgecolor='#2c3e50', 
                     linewidth=2)
        
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + height*0.02,
                   f'{value:.0f}%', 
                   ha='center', 
                   va='bottom', 
                   fontweight='bold',
                   fontsize=11,
                   color='#2c3e50')
        
        ax.set_title(f'{app_name} - {self._polish_metric_name(score_name)}', 
                    fontsize=16, 
                    fontweight='bold', 
                    pad=20,
                    color='#2c3e50')
        
        ax.set_ylabel('Wynik (%)', fontsize=12, fontweight='bold')
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=12, fontweight='bold')
        
        ax.set_ylim(0, 100)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        ax.tick_params(axis='x', rotation=15, labelsize=11)
        ax.tick_params(axis='y', labelsize=10)
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        safe_name = app_name.replace(' ', '-').replace('(', '').replace(')', '')
        app_folder = self._get_app_folder_path(app_name)
        output_file = os.path.join(app_folder, f'{safe_name}-score-{score_name}.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        print(f'Wykres {app_name} ({score_name}) zapisany jako: {output_file}')
        
        plt.close()
    
    def _create_summary_score_chart(self, apps_data: Dict[str, Dict[str, float]], score_name: str):
        """Tworzy wykres podsumowujący wyników"""
        fig, ax = plt.subplots(figsize=(14, 8))
        
        app_names = []
        basic_values = []
        semi_values = []
        advanced_values = []
        
        for app_name, level_data in apps_data.items():
            if len(level_data) == 3:
                app_names.append(app_name)
                basic_values.append(level_data.get('Minimalna', 0))
                semi_values.append(level_data.get('Średnia', 0))
                advanced_values.append(level_data.get('Wysoka', 0))
        
        x = np.arange(len(app_names))
        width = 0.25
        
        bars1 = ax.bar(x - width, basic_values, width, label='Minimalna', 
                      color=self.level_colors[0], alpha=0.8, edgecolor='#2c3e50', linewidth=1.5)
        bars2 = ax.bar(x, semi_values, width, label='Średnia', 
                      color=self.level_colors[1], alpha=0.8, edgecolor='#2c3e50', linewidth=1.5)
        bars3 = ax.bar(x + width, advanced_values, width, label='Wysoka', 
                      color=self.level_colors[2], alpha=0.8, edgecolor='#2c3e50', linewidth=1.5)
        
        ax.set_xlabel('Framework', fontsize=14, fontweight='bold')
        ax.set_ylabel('Wynik (%)', fontsize=14, fontweight='bold')
        ax.set_title(f'Porównanie {self._polish_metric_name(score_name)} - wszystkie frameworki', 
                    fontsize=16, fontweight='bold', pad=20)
        
        ax.set_xticks(x)
        ax.set_xticklabels(app_names, fontsize=11)
        
        ax.set_ylim(0, 100)
        
        ax.legend(title='Poziom złożoności funkcjonalnej', title_fontsize=12, fontsize=11)
        
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        
        for bars in [bars1, bars2, bars3]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                           f'{height:.0f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')
        
        ax.set_facecolor('#f8f9fa')
        
        plt.tight_layout()
        
        output_file = os.path.join(self.charts_dir, f'podsumowanie-score-{score_name}.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        
        
        plt.close()
    
    def _extract_lighthouse_performance_score(self, lighthouse_data: Dict) -> float:
        """Wyciąga wynik wydajności z danych Lighthouse"""
        if 'pages' in lighthouse_data:
            for page_data in lighthouse_data['pages'].values():
                if 'runs' in page_data and page_data['runs']:
                    run = page_data['runs'][0]
                    if 'scores' in run and 'performance' in run['scores']:
                        return run['scores']['performance']
        return 0
    
    def _extract_playwright_performance_score(self, playwright_data: Dict) -> float:
        """Wyciąga wynik wydajności z danych Playwright"""
        if 'pages' in playwright_data:
            for page_data in playwright_data['pages'].values():
                if 'runs' in page_data and page_data['runs']:
                    run = page_data['runs'][0]
                    if 'performanceScore' in run:
                        return run['performanceScore']
        return 0
    
    def _create_tools_heatmap(self, tools_data: Dict[str, Dict[str, List[float]]]):
        """Tworzy heatmapę porównującą narzędzia testowe"""
        tools = ['Lighthouse', 'Playwright', 'k6', 'Artillery']
        levels = ['Minimalna', 'Średnia', 'Wysoka']
        
        data_matrix = []
        for tool in tools:
            tool_means = []
            for level in levels:
                values = tools_data[tool][level]
                if values:
                    tool_means.append(np.mean(values))
                else:
                    tool_means.append(0)
            data_matrix.append(tool_means)
        
        data_matrix = np.array(data_matrix)
        
        if data_matrix.size > 0 and np.max(data_matrix) > 0:
            normalized_data = data_matrix / np.max(data_matrix)
        else:
            normalized_data = data_matrix
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        im = ax.imshow(normalized_data, cmap='RdYlGn_r', aspect='auto')
        
        ax.set_xticks(range(len(levels)))
        ax.set_yticks(range(len(tools)))
        ax.set_xticklabels(levels, fontsize=12)
        ax.set_yticklabels(tools, fontsize=12)
        
        for i in range(len(tools)):
            for j in range(len(levels)):
                if data_matrix[i, j] > 0:
                    text = ax.text(j, i, f'{data_matrix[i, j]:.0f}', 
                                 ha="center", va="center", color="black", fontweight='bold')
        
        ax.set_title('Kompleksowa analiza narzędzi testowych przez poziomy złożoności funkcjonalnej', 
                    fontsize=14, fontweight='bold')
        
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.ax.set_ylabel('Znormalizowana wartość (0-1)', rotation=-90, va="bottom")
        
        plt.tight_layout()
        
        output_file = os.path.join(self.charts_dir, 'narzedzia-testowe-heatmapa.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        print(f'Heatmapa narzędzi zapisana jako: {output_file}')
        
        plt.close()
    
    def _extract_fcp_from_lighthouse(self, lighthouse_data: Dict) -> float:
        """Wyciąga FCP z danych Lighthouse"""
        if 'pages' in lighthouse_data:
            for page_data in lighthouse_data['pages'].values():
                if 'runs' in page_data and page_data['runs']:
                    run = page_data['runs'][0]
                    if 'metrics' in run and 'firstContentfulPaint' in run['metrics']:
                        return run['metrics']['firstContentfulPaint']
        return 0
    
    def _extract_fcp_from_playwright(self, playwright_data: Dict) -> float:
        """Wyciąga FCP z danych Playwright"""
        if 'pages' in playwright_data:
            for page_data in playwright_data['pages'].values():
                if 'runs' in page_data and page_data['runs']:
                    run = page_data['runs'][0]
                    if 'performanceMetrics' in run and 'firstContentfulPaint' in run['performanceMetrics']:
                        return run['performanceMetrics']['firstContentfulPaint']
        return 0
    

    

    

    

    
    def create_comprehensive_analysis_chart(self):
        """Wykres 8: Kompleksowa analiza - heatmapa wszystkich metryk"""
        
        
        if not self.bundle_data or not self.performance_data:
            
            return
        
        metrics_data = {}
        
        for level_name in ['Minimalna', 'Średnia', 'Wysoka']:
            if level_name in self.bundle_data and level_name in self.performance_data:
                level_metrics = {}
                
                if 'applications' in self.bundle_data[level_name]:
                    for app in self.bundle_data[level_name]['applications']:
                        app_name = app['name']
                        if app_name not in level_metrics:
                            level_metrics[app_name] = {}
                        level_metrics[app_name]['bundle_size'] = app['totalSizeMB']
                
                if level_name in self.performance_data:
                    for app_name, app_data in self.performance_data[level_name].items():
                        if app_name not in level_metrics:
                            level_metrics[app_name] = {}
                        
                        if 'lighthouse' in app_data:
                            lighthouse_data = app_data['lighthouse']
                            if 'pages' in lighthouse_data:
                                for page_data in lighthouse_data['pages'].values():
                                    if 'runs' in page_data and page_data['runs']:
                                        run = page_data['runs'][0]
                                        if 'metrics' in run:
                                            for metric in ['firstContentfulPaint', 'largestContentfulPaint']:
                                                if metric in run['metrics']:
                                                    level_metrics[app_name][metric] = run['metrics'][metric]
                                        break
                
                metrics_data[level_name] = level_metrics
        
        self._create_heatmap_chart(metrics_data)
    
    def _create_heatmap_chart(self, metrics_data: Dict[str, Dict[str, Dict[str, float]]]):
        """Tworzy heatmapę metryk"""
        all_apps = set()
        all_metrics = set()
        
        for level_data in metrics_data.values():
            all_apps.update(level_data.keys())
            for app_data in level_data.values():
                all_metrics.update(app_data.keys())
        
        all_apps = sorted(list(all_apps))
        all_metrics = sorted(list(all_metrics))
        
        data_matrix = []
        for app in all_apps:
            app_metrics = []
            for metric in all_metrics:
                values = []
                for level_name in ['Minimalna', 'Średnia', 'Wysoka']:
                    if level_name in metrics_data and app in metrics_data[level_name]:
                        if metric in metrics_data[level_name][app]:
                            values.append(metrics_data[level_name][app][metric])
                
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
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        im = ax.imshow(normalized_data, cmap='RdYlGn_r', aspect='auto')
        
        ax.set_xticks(range(len(all_metrics)))
        ax.set_yticks(range(len(all_apps)))
        ax.set_xticklabels([self._polish_metric_name(m) for m in all_metrics], rotation=45, ha='right')
        ax.set_yticklabels(all_apps)
        
        for i in range(len(all_apps)):
            for j in range(len(all_metrics)):
                if data_matrix[i, j] > 0:
                    text = ax.text(j, i, f'{data_matrix[i, j]:.1f}', 
                                 ha="center", va="center", color="black", fontweight='bold')
        
        ax.set_title('Kompleksowa analiza metryk - wszystkie aplikacje i poziomy', 
                    fontsize=14, fontweight='bold')
        
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.ax.set_ylabel('Znormalizowana wartość (0-1)', rotation=-90, va="bottom")
        
        plt.tight_layout()
        
        output_file = os.path.join(self.charts_dir, 'kompleksowa-analiza-heatmapa.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        
        
        plt.close()
    
    def generate_json_report(self):
        """Generuje raport JSON z wszystkimi danymi"""
        
        
        report = {
            'generated_at': str(Path().cwd()),
            'levels': [level['name'] for level in self.levels],
            'applications': [app['name'] for app in self.applications],
            'bundle_data': self.bundle_data,
            'performance_data': self.performance_data,
            'load_test_data': self.load_test_data
        }
        
        output_file = os.path.join(self.charts_dir, 'dane-analysis.json')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        
    
    def display_summary(self):
        """Wyświetla podsumowanie analizy"""
        
        
        if self.bundle_data:
            
            for level_name, level_data in self.bundle_data.items():
                if 'summary' in level_data:
                    summary = level_data['summary']
                    print(f'{level_name}:')
                    print(f'Średni rozmiar CSR: {summary.get("averageCSRSize", 0):.2f} MB')
                    print(f'Średni rozmiar SSR: {summary.get("averageSSRSize", 0):.2f} MB')
                    print(f'Różnica: {summary.get("sizeDifference", 0):.2f} MB')
        
        if self.performance_data:
            
            for level_name, level_data in self.performance_data.items():
                print(f'{level_name}: {len(level_data)} aplikacji z danymi wydajności')
    
    def run_analysis(self):
        """Główna funkcja analizy"""
        
        
        self.load_bundle_analysis()
        self.load_performance_data()
        self.load_load_test_data()
        
        if not self.bundle_data and not self.performance_data:
            print('Brak danych do analizy')
            return False
        
        
        
        self.create_bundle_size_comparison_chart()
        self.create_performance_comparison_chart()
        self.create_csr_vs_ssr_comparison()
        self.create_angular_vs_react_comparison()
        self.create_lighthouse_vs_playwright_comparison()

        self.create_performance_scores_comparison()

        self.create_comprehensive_analysis_chart()
        

        

        
        self.generate_json_report()
        self.display_summary()
        
        
        
        
        return True

def main():
    """Główna funkcja"""
    analyzer = ResultsAnalyzer()
    
    try:
        analyzer.run_analysis()
    except Exception as e:
        print(f'Błąd podczas analizy: {e}')
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
