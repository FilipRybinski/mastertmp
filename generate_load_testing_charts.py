#!/usr/bin/env python3


import json
import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from pathlib import Path
import seaborn as sns
from typing import Dict, List, Tuple, Any
import warnings
warnings.filterwarnings('ignore')

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['figure.titlesize'] = 16

APP_COLORS = {
    'react': '#61DAFB',
    'angular': '#DD0031', 
    'angular-ssr': '#C3002F',
    'nextjs': '#000000'
}

TOOL_COLORS = {
    'k6': '#7C3AED',
    'artillery': '#F59E0B'
}

class LoadTestAnalyzer:
    def __init__(self, base_path: str = "Y:/masterDegree"):
        self.base_path = Path(base_path)
        self.applications = ['react', 'angular', 'angular-ssr', 'nextjs']
        self.levels = ['basic', 'semi-advanced', 'advanced']
        self.tools = ['k6', 'artillery']
        
        self.charts_dir = self.base_path / 'wykresy_testy_obciazeniowe'
        self.charts_dir.mkdir(exist_ok=True)
        
        self.k6_data = {}
        self.artillery_data = {}
    
    def _get_level_title(self, level):
        level_mapping = {
            'basic': 'Minimalna złożoność funkcjonalna',
            'semi-advanced': 'Średnia złożoność funkcjonalna', 
            'advanced': 'Wysoka złożoność funkcjonalna'
        }
        return level_mapping.get(level, level.replace('-', ' ').title())
    
    def _add_value_labels_45deg(self, bars_list, ax, format_str='{:.1f}'):
        max_height = 0
        for bars in bars_list:
            for bar in bars:
                height = bar.get_height()
                if height > max_height:
                    max_height = height
        
        if max_height > 0:
            current_ylim = ax.get_ylim()
            new_ylim = (current_ylim[0], max_height * 1.2)
            ax.set_ylim(new_ylim)
        
        for group_idx, bars in enumerate(bars_list):
            for bar_idx, bar in enumerate(bars):
                height = bar.get_height()
                if height > 0:
                    x_pos = bar.get_x() + bar.get_width()/2.
                    y_pos = height + height * 0.02  
                    
                    ax.text(x_pos, y_pos, format_str.format(height), 
                           ha='center', va='bottom', fontsize=9, fontweight='bold',
                           rotation=45, color='black',
                           bbox=dict(boxstyle='round,pad=0.1', facecolor='white', 
                                   alpha=0.8, edgecolor='none'))
        
    def load_k6_data(self) -> Dict:
        
        for level in self.levels:
            self.k6_data[level] = {}
            for app in self.applications:
                file_path = self.base_path / f"{level}-results" / "reports" / f"k6-{app}.json"
                
                if file_path.exists():
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            
                        metrics = data.get('metrics', {})
                        test_info = {
                            'app': app,
                            'level': level,
                            'tool': 'k6',
                            'duration_ms': data.get('state', {}).get('testRunDurationMs', 0),
                            'vus_max': metrics.get('vus_max', {}).get('values', {}).get('value', 0),
                            'http_reqs_count': metrics.get('http_reqs', {}).get('values', {}).get('count', 0),
                            'http_reqs_rate': metrics.get('http_reqs', {}).get('values', {}).get('rate', 0),
                            'http_req_duration_avg': metrics.get('http_req_duration', {}).get('values', {}).get('avg', 0),
                            'http_req_duration_med': metrics.get('http_req_duration', {}).get('values', {}).get('med', 0),
                            'http_req_duration_p95': metrics.get('http_req_duration', {}).get('values', {}).get('p(95)', 0),
                            'http_req_duration_p90': metrics.get('http_req_duration', {}).get('values', {}).get('p(90)', 0),
                            'http_req_duration_max': metrics.get('http_req_duration', {}).get('values', {}).get('max', 0),
                            'http_req_duration_min': metrics.get('http_req_duration', {}).get('values', {}).get('min', 0),
                            'http_req_failed_rate': metrics.get('http_req_failed', {}).get('values', {}).get('rate', 0),
                            'data_received': metrics.get('data_received', {}).get('values', {}).get('count', 0),
                            'iterations': metrics.get('iterations', {}).get('values', {}).get('count', 0)
                        }
                        
                        self.k6_data[level][app] = test_info
                        
                    except Exception as e:
                        pass
                else:
                    pass
        
        return self.k6_data
    
    def load_artillery_data(self) -> Dict:
        
        
        for level in self.levels:
            self.artillery_data[level] = {}
            for app in self.applications:
                file_path = self.base_path / f"{level}-results" / "reports" / f"artillery-{app}.json"
                
                if file_path.exists():
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            
                        aggregate = data.get('aggregate', {})
                        counters = aggregate.get('counters', {})
                        summaries = aggregate.get('summaries', {})
                        rates = aggregate.get('rates', {})
                        
                        first_metric = aggregate.get('firstMetricAt', 0)
                        last_metric = aggregate.get('lastMetricAt', 0)
                        duration_ms = last_metric - first_metric if last_metric > first_metric else 0
                        
                        test_info = {
                            'app': app,
                            'level': level,
                            'tool': 'artillery',
                            'duration_ms': duration_ms,
                            'vusers_created': counters.get('vusers.created', 0),
                            'vusers_completed': counters.get('vusers.completed', 0),
                            'vusers_failed': counters.get('vusers.failed', 0),
                            'http_requests': counters.get('http.requests', 0),
                            'http_codes_200': counters.get('http.codes.200', 0),
                            'request_rate': rates.get('http.request_rate', 0),
                            'downloaded_bytes': counters.get('http.downloaded_bytes', 0),
                            'response_time_mean': summaries.get('http.response_time', {}).get('mean', 0),
                            'response_time_p95': summaries.get('http.response_time', {}).get('p95', 0),
                            'response_time_p90': summaries.get('http.response_time', {}).get('p90', 0),
                            'response_time_median': summaries.get('http.response_time', {}).get('median', 0),
                            'response_time_max': summaries.get('http.response_time', {}).get('max', 0),
                            'response_time_min': summaries.get('http.response_time', {}).get('min', 0),
                            'session_length_mean': summaries.get('vusers.session_length', {}).get('mean', 0)
                        }
                        
                        self.artillery_data[level][app] = test_info
                        
                    except Exception as e:
                        pass
                else:
                    pass
        
        return self.artillery_data
    
    def create_detailed_response_time_analysis(self):
        
        
        has_data = False
        for level in self.levels:
            if level in self.k6_data and self.k6_data[level]:
                has_data = True
                break
            if level in self.artillery_data and self.artillery_data[level]:
                has_data = True
                break
        
        if not has_data:
            print("Brak danych do wyświetlenia wykresu")
            return
        
        for level in self.levels:
            self._create_single_level_response_analysis(level)
    
    def _create_single_level_response_analysis(self, level):
        print(f"Tworzenie wykresu dla poziomu: {level}")
        
        has_k6_data = level in self.k6_data and self.k6_data[level]
        has_artillery_data = level in self.artillery_data and self.artillery_data[level]
        
        if not has_k6_data and not has_artillery_data:
            print(f"Brak danych dla poziomu {level}")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(20, 12))
        level_title = self._get_level_title(level)
        fig.suptitle(f'5.3. Czas odpowiedzi serwera - {level_title}', fontsize=16, fontweight='bold')
        
        k6_data = []
        artillery_data = []
        
        for app in self.applications:
            if has_k6_data and app in self.k6_data[level]:
                data = self.k6_data[level][app]
                k6_data.append({
                    'aplikacja': app.replace('-', ' ').title(),
                    'średni_czas': data['http_req_duration_avg'],
                    'mediana': data.get('http_req_duration_med', data['http_req_duration_avg']),
                    'p90': data['http_req_duration_p90'],
                    'p95': data['http_req_duration_p95'],
                    'max': data.get('http_req_duration_max', data['http_req_duration_p95']),
                    'min': data.get('http_req_duration_min', 0)
                })
            
            if has_artillery_data and app in self.artillery_data[level]:
                data = self.artillery_data[level][app]
                artillery_data.append({
                    'aplikacja': app.replace('-', ' ').title(),
                    'średni_czas': data['response_time_mean'],
                    'mediana': data['response_time_median'],
                    'p90': data['response_time_p90'],
                    'p95': data['response_time_p95'],
                    'max': data.get('response_time_max', data['response_time_p95']),
                    'min': data.get('response_time_min', 0)
                })
        
        if k6_data and artillery_data:
            k6_df = pd.DataFrame(k6_data)
            artillery_df = pd.DataFrame(artillery_data)
            
            x = np.arange(len(k6_df))
            width = 0.35
            
            bars1 = axes[0,0].bar(x - width/2, k6_df['średni_czas'], width, 
                         label='k6', alpha=0.8, color=TOOL_COLORS['k6'])
            bars2 = axes[0,0].bar(x + width/2, artillery_df['średni_czas'], width, 
                         label='Artillery', alpha=0.8, color=TOOL_COLORS['artillery'])
            
            self._add_value_labels_45deg([bars1, bars2], axes[0,0], '{:.1f}')
            
            axes[0,0].set_title('Średni czas odpowiedzi serwera (ms)')
            axes[0,0].set_ylabel('Czas (ms)')
            axes[0,0].set_xlabel('Aplikacja')
            axes[0,0].set_xticks(x)
            axes[0,0].set_xticklabels([row['aplikacja'] for _, row in k6_df.iterrows()], rotation=45, ha='right')
            axes[0,0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            axes[0,0].grid(True, alpha=0.3)
        
        if k6_data:
            k6_df = pd.DataFrame(k6_data)
            x = np.arange(len(k6_df))
            width = 0.25
            
            bars1 = axes[0,1].bar(x - width, k6_df['średni_czas'], width, label='Średni', alpha=0.8, color='skyblue')
            bars2 = axes[0,1].bar(x, k6_df['p90'], width, label='P90', alpha=0.8, color='orange')
            bars3 = axes[0,1].bar(x + width, k6_df['p95'], width, label='P95', alpha=0.8, color='red')
            
            self._add_value_labels_45deg([bars1, bars2, bars3], axes[0,1], '{:.1f}')
            
            axes[0,1].set_title('Analiza percentyli czasów odpowiedzi (k6)')
            axes[0,1].set_ylabel('Czas (ms)')
            axes[0,1].set_xlabel('Aplikacja')
            axes[0,1].set_xticks(x)
            axes[0,1].set_xticklabels([row['aplikacja'] for _, row in k6_df.iterrows()], rotation=45, ha='right')
            axes[0,1].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            axes[0,1].grid(True, alpha=0.3)
        
        if k6_data and artillery_data:
            k6_df = pd.DataFrame(k6_data)
            artillery_df = pd.DataFrame(artillery_data)
            
            x = np.arange(len(k6_df))
            width = 0.2
            
            bars1 = axes[1,0].bar(x - width*1.5, k6_df['średni_czas'], width, label='k6 - Średni', alpha=0.8, color=TOOL_COLORS['k6'])
            bars2 = axes[1,0].bar(x - width/2, k6_df['mediana'], width, label='k6 - Mediana', alpha=0.6, color=TOOL_COLORS['k6'])
            bars3 = axes[1,0].bar(x + width/2, artillery_df['średni_czas'], width, label='Artillery - Średni', alpha=0.8, color=TOOL_COLORS['artillery'])
            bars4 = axes[1,0].bar(x + width*1.5, artillery_df['mediana'], width, label='Artillery - Mediana', alpha=0.6, color=TOOL_COLORS['artillery'])
            
            self._add_value_labels_45deg([bars1, bars2, bars3, bars4], axes[1,0], '{:.1f}')
            
            axes[1,0].set_title('Porównanie mediany i średniej czasów odpowiedzi')
            axes[1,0].set_ylabel('Czas (ms)')
            axes[1,0].set_xlabel('Aplikacja')
            axes[1,0].set_xticks(x)
            axes[1,0].set_xticklabels([row['aplikacja'] for _, row in k6_df.iterrows()], rotation=45, ha='right')
            axes[1,0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            axes[1,0].grid(True, alpha=0.3)
        
        if k6_data:
            k6_df = pd.DataFrame(k6_data)
            x = np.arange(len(k6_df))
            
            for i, (_, row) in enumerate(k6_df.iterrows()):
                axes[1,1].bar(i, row['średni_czas'], alpha=0.7, color=APP_COLORS.get(row['aplikacja'].lower().replace(' ', '-'), 'gray'))
                axes[1,1].errorbar(i, row['średni_czas'], 
                                 yerr=[[row['średni_czas'] - row['min']], [row['max'] - row['średni_czas']]], 
                                 fmt='none', color='black', capsize=5)
            
            axes[1,1].set_title('Rozkład czasów odpowiedzi (min-średni-max)')
            axes[1,1].set_ylabel('Czas (ms)')
            axes[1,1].set_xlabel('Aplikacja')
            axes[1,1].set_xticks(x)
            axes[1,1].set_xticklabels([row['aplikacja'] for _, row in k6_df.iterrows()], rotation=45, ha='right')
            axes[1,1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        try:
            filename = f'szczegolowa_analiza_czasow_odpowiedzi_{level}.png'
            plt.savefig(str(self.charts_dir / filename), dpi=300, bbox_inches='tight')
            print(f"Wykres zapisany: {filename}")
        except Exception as e:
            print(f"Błąd zapisu wykresu: {e}")
        plt.close()
    
    def create_error_and_performance_analysis(self):
        
        
        has_data = False
        for level in self.levels:
            if level in self.k6_data and self.k6_data[level]:
                has_data = True
                break
            if level in self.artillery_data and self.artillery_data[level]:
                has_data = True
                break
        
        if not has_data:
            print("Brak danych do wyświetlenia wykresu")
            return
        
        for level in self.levels:
            self._create_single_level_performance_analysis(level)
    
    def _create_single_level_performance_analysis(self, level):
        print(f"Tworzenie wykresu wydajności dla poziomu: {level}")
        
        has_k6_data = level in self.k6_data and self.k6_data[level]
        has_artillery_data = level in self.artillery_data and self.artillery_data[level]
        
        if not has_k6_data and not has_artillery_data:
            print(f"Brak danych dla poziomu {level}")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(20, 12))
        level_title = self._get_level_title(level)
        fig.suptitle(f'Wydajność pod obciążeniem - {level_title}', fontsize=16, fontweight='bold')
        
        k6_data = []
        artillery_data = []
        
        for app in self.applications:
            if has_k6_data and app in self.k6_data[level]:
                data = self.k6_data[level][app]
                k6_data.append({
                    'aplikacja': app.replace('-', ' ').title(),
                    'requesty': data['http_reqs_count'],
                    'błędy': data['http_req_failed_rate'] * data['http_reqs_count'],
                    'współczynnik_błędów': data['http_req_failed_rate'] * 100,
                    'przepustowość': data['http_reqs_rate'],
                    'użytkownicy': data['vus_max'],
                    'czas_testu': data['duration_ms'] / 60000 
                })
            
            if has_artillery_data and app in self.artillery_data[level]:
                data = self.artillery_data[level][app]
                artillery_data.append({
                    'aplikacja': app.replace('-', ' ').title(),
                    'requesty': data['http_requests'],
                    'błędy': data['vusers_failed'],
                    'współczynnik_błędów': (data['vusers_failed'] / data['vusers_created'] * 100) if data['vusers_created'] > 0 else 0,
                    'przepustowość': data['request_rate'],
                    'użytkownicy': data['vusers_created'],
                    'czas_testu': data['duration_ms'] / 60000 
                })
        
        if k6_data and artillery_data:
            k6_df = pd.DataFrame(k6_data)
            artillery_df = pd.DataFrame(artillery_data)
            
            x = np.arange(len(k6_df))
            width = 0.35
            
            bars1 = axes[0,0].bar(x - width/2, k6_df['współczynnik_błędów'], width, 
                         label='k6', alpha=0.8, color=TOOL_COLORS['k6'])
            bars2 = axes[0,0].bar(x + width/2, artillery_df['współczynnik_błędów'], width, 
                         label='Artillery', alpha=0.8, color=TOOL_COLORS['artillery'])
            
            self._add_value_labels_45deg([bars1, bars2], axes[0,0], '{:.1f}%')
            
            axes[0,0].set_title('Współczynnik błędów (%)')
            axes[0,0].set_ylabel('Procent błędów (%)')
            axes[0,0].set_xlabel('Aplikacja')
            axes[0,0].set_xticks(x)
            axes[0,0].set_xticklabels([row['aplikacja'] for _, row in k6_df.iterrows()], rotation=45, ha='right')
            axes[0,0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            axes[0,0].grid(True, alpha=0.3)
        
        if k6_data and artillery_data:
            k6_df = pd.DataFrame(k6_data)
            artillery_df = pd.DataFrame(artillery_data)
            
            x = np.arange(len(k6_df))
            width = 0.35
            
            bars1 = axes[0,1].bar(x - width/2, k6_df['przepustowość'], width, 
                         label='k6', alpha=0.8, color=TOOL_COLORS['k6'])
            bars2 = axes[0,1].bar(x + width/2, artillery_df['przepustowość'], width, 
                         label='Artillery', alpha=0.8, color=TOOL_COLORS['artillery'])
            
            self._add_value_labels_45deg([bars1, bars2], axes[0,1], '{:.1f}')
            
            axes[0,1].set_title('Przepustowość (requesty/sekundę)')
            axes[0,1].set_ylabel('Requesty/sekundę')
            axes[0,1].set_xlabel('Aplikacja')
            axes[0,1].set_xticks(x)
            axes[0,1].set_xticklabels([row['aplikacja'] for _, row in k6_df.iterrows()], rotation=45, ha='right')
            axes[0,1].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            axes[0,1].grid(True, alpha=0.3)
        
        if k6_data:
            k6_df = pd.DataFrame(k6_data)
            
            scatter = axes[1,0].scatter(k6_df['użytkownicy'], k6_df['requesty'], 
                                       c=k6_df['współczynnik_błędów'], 
                                       s=100, alpha=0.7, cmap='RdYlGn_r')
            
            for i, row in k6_df.iterrows():
                axes[1,0].annotate(f"{row['aplikacja']}", 
                                 (row['użytkownicy'], row['requesty']),
                                 xytext=(5, 5), textcoords='offset points',
                                 fontsize=10, ha='left', fontweight='bold')
            
            axes[1,0].set_title('Użytkownicy vs Requesty (kolor = współczynnik błędów)')
            axes[1,0].set_xlabel('Liczba użytkowników wirtualnych')
            axes[1,0].set_ylabel('Liczba requestów')
            axes[1,0].grid(True, alpha=0.3)
            
            cbar = plt.colorbar(scatter, ax=axes[1,0])
            cbar.set_label('Współczynnik błędów (%)')
        
        if k6_data and artillery_data:
            k6_df = pd.DataFrame(k6_data)
            artillery_df = pd.DataFrame(artillery_data)
            
            k6_df['efektywność'] = k6_df['requesty'] / k6_df['użytkownicy']
            artillery_df['efektywność'] = artillery_df['requesty'] / artillery_df['użytkownicy']
            
            x = np.arange(len(k6_df))
            width = 0.35
            
            bars1 = axes[1,1].bar(x - width/2, k6_df['efektywność'], width, 
                         label='k6', alpha=0.8, color=TOOL_COLORS['k6'])
            bars2 = axes[1,1].bar(x + width/2, artillery_df['efektywność'], width, 
                         label='Artillery', alpha=0.8, color=TOOL_COLORS['artillery'])
            
            self._add_value_labels_45deg([bars1, bars2], axes[1,1], '{:.0f}')
            
            axes[1,1].set_title('Efektywność (requesty na użytkownika)')
            axes[1,1].set_ylabel('Requesty/użytkownik')
            axes[1,1].set_xlabel('Aplikacja')
            axes[1,1].set_xticks(x)
            axes[1,1].set_xticklabels([row['aplikacja'] for _, row in k6_df.iterrows()], rotation=45, ha='right')
            axes[1,1].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            axes[1,1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        try:
            filename = f'analiza_bledow_i_wydajnosci_{level}.png'
            plt.savefig(str(self.charts_dir / filename), dpi=300, bbox_inches='tight')
            print(f"Wykres zapisany: {filename}")
        except Exception as e:
            print(f"Błąd zapisu wykresu: {e}")
        plt.close()
    
    def create_response_time_comparison(self):
        
        
        has_data = False
        for level in self.levels:
            if level in self.k6_data and self.k6_data[level]:
                has_data = True
                break
            if level in self.artillery_data and self.artillery_data[level]:
                has_data = True
                break
        
        if not has_data:
            print("Brak danych do wyświetlenia wykresu")
            return
        
        for level in self.levels:
            self._create_single_level_comparison(level)
    
    def _create_single_level_comparison(self, level):
        print(f"Tworzenie wykresu porównania dla poziomu: {level}")
        
        has_k6_data = level in self.k6_data and self.k6_data[level]
        has_artillery_data = level in self.artillery_data and self.artillery_data[level]
        
        if not has_k6_data and not has_artillery_data:
            print(f"Brak danych dla poziomu {level}")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(20, 12))
        level_title = self._get_level_title(level)
        fig.suptitle(f'Porównanie czasów odpowiedzi - {level_title}', fontsize=16, fontweight='bold')
        
        k6_avg_times = []
        k6_p95_times = []
        artillery_avg_times = []
        artillery_p95_times = []
        k6_requests = []
        artillery_requests = []
        k6_vus = []
        artillery_vus = []
        labels = []
        
        for app in self.applications:
            if has_k6_data and app in self.k6_data[level]:
                k6_avg_times.append(self.k6_data[level][app]['http_req_duration_avg'])
                k6_p95_times.append(self.k6_data[level][app]['http_req_duration_p95'])
                k6_requests.append(self.k6_data[level][app]['http_reqs_count'])
                k6_vus.append(self.k6_data[level][app]['vus_max'])
            else:
                k6_avg_times.append(0)
                k6_p95_times.append(0)
                k6_requests.append(0)
                k6_vus.append(0)
            
            if has_artillery_data and app in self.artillery_data[level]:
                artillery_avg_times.append(self.artillery_data[level][app]['response_time_mean'])
                artillery_p95_times.append(self.artillery_data[level][app]['response_time_p95'])
                artillery_requests.append(self.artillery_data[level][app]['http_requests'])
                artillery_vus.append(self.artillery_data[level][app]['vusers_created'])
            else:
                artillery_avg_times.append(0)
                artillery_p95_times.append(0)
                artillery_requests.append(0)
                artillery_vus.append(0)
            
            labels.append(app.replace('-', ' ').title())
        
        x = np.arange(len(labels))
        width = 0.35
        
        bars1 = axes[0,0].bar(x - width/2, k6_avg_times, width, label='k6', alpha=0.8, color='skyblue')
        bars2 = axes[0,0].bar(x + width/2, artillery_avg_times, width, label='Artillery', alpha=0.8, color='lightcoral')
        
        self._add_value_labels_45deg([bars1, bars2], axes[0,0], '{:.1f}')
        axes[0,0].set_title('Średnie czasy odpowiedzi (ms)')
        axes[0,0].set_ylabel('Czas (ms)')
        axes[0,0].set_xticks(x)
        axes[0,0].set_xticklabels(labels, rotation=45, ha='right')
        axes[0,0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        axes[0,0].grid(True, alpha=0.3)
        
        bars1 = axes[0,1].bar(x - width/2, k6_p95_times, width, label='k6', alpha=0.8, color='skyblue')
        bars2 = axes[0,1].bar(x + width/2, artillery_p95_times, width, label='Artillery', alpha=0.8, color='lightcoral')
        
        self._add_value_labels_45deg([bars1, bars2], axes[0,1], '{:.1f}')
        axes[0,1].set_title('P95 czasy odpowiedzi (ms)')
        axes[0,1].set_ylabel('Czas (ms)')
        axes[0,1].set_xticks(x)
        axes[0,1].set_xticklabels(labels, rotation=45, ha='right')
        axes[0,1].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        axes[0,1].grid(True, alpha=0.3)
        
        bars1 = axes[1,0].bar(x - width/2, k6_requests, width, label='k6', alpha=0.8, color='lightgreen')
        bars2 = axes[1,0].bar(x + width/2, artillery_requests, width, label='Artillery', alpha=0.8, color='orange')
        
        self._add_value_labels_45deg([bars1, bars2], axes[1,0], '{:.0f}')
        axes[1,0].set_title('Liczba wykonanych requestów')
        axes[1,0].set_ylabel('Liczba requestów')
        axes[1,0].set_xticks(x)
        axes[1,0].set_xticklabels(labels, rotation=45, ha='right')
        axes[1,0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        axes[1,0].grid(True, alpha=0.3)
        
        bars1 = axes[1,1].bar(x - width/2, k6_vus, width, label='k6 (VUs)', alpha=0.8, color='purple')
        bars2 = axes[1,1].bar(x + width/2, artillery_vus, width, label='Artillery (VUsers)', alpha=0.8, color='brown')
        
        self._add_value_labels_45deg([bars1, bars2], axes[1,1], '{:.0f}')
        axes[1,1].set_title('Liczba użytkowników wirtualnych')
        axes[1,1].set_ylabel('Liczba użytkowników')
        axes[1,1].set_xticks(x)
        axes[1,1].set_xticklabels(labels, rotation=45, ha='right')
        axes[1,1].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        axes[1,1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        try:
            filename = f'load_testing_comparison_{level}.png'
            plt.savefig(str(self.charts_dir / filename), dpi=300, bbox_inches='tight')
            print(f"Wykres zapisany: {filename}")
        except Exception as e:
            print(f"Błąd zapisu wykresu: {e}")
        plt.close()
    
    def create_application_complexity_analysis(self):
        
        
        has_data = False
        for level in self.levels:
            if level in self.k6_data and self.k6_data[level]:
                has_data = True
                break
            if level in self.artillery_data and self.artillery_data[level]:
                has_data = True
                break
        
        if not has_data:
            print("Brak danych do wyświetlenia wykresu")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(20, 12))
        fig.suptitle('Analiza złożoności aplikacji w różnych stopniach rozwoju', fontsize=16, fontweight='bold')
        
        apps_data = {}
        
        for app in self.applications:
            apps_data[app] = {
                'levels': [],
                'k6_avg_times': [],
                'k6_requests': [],
                'artillery_avg_times': [],
                'artillery_requests': []
            }
            
            for level in self.levels:
                apps_data[app]['levels'].append(level)
                
                if level in self.k6_data and app in self.k6_data[level]:
                    apps_data[app]['k6_avg_times'].append(self.k6_data[level][app]['http_req_duration_avg'])
                    apps_data[app]['k6_requests'].append(self.k6_data[level][app]['http_reqs_count'])
                else:
                    apps_data[app]['k6_avg_times'].append(0)
                    apps_data[app]['k6_requests'].append(0)
                
                if level in self.artillery_data and app in self.artillery_data[level]:
                    apps_data[app]['artillery_avg_times'].append(self.artillery_data[level][app]['response_time_mean'])
                    apps_data[app]['artillery_requests'].append(self.artillery_data[level][app]['http_requests'])
                else:
                    apps_data[app]['artillery_avg_times'].append(0)
                    apps_data[app]['artillery_requests'].append(0)
        
        x = np.arange(len(self.levels))
        width = 0.2
        
        for i, app in enumerate(self.applications):
            axes[0,0].plot(x, apps_data[app]['k6_avg_times'], 
                          marker='o', linewidth=2, label=app, markersize=8)
        
        axes[0,0].set_title('Czas odpowiedzi k6 vs poziom złożoności')
        axes[0,0].set_xlabel('Poziom złożoności')
        axes[0,0].set_ylabel('Średni czas odpowiedzi (ms)')
        axes[0,0].set_xticks(x)
        axes[0,0].set_xticklabels(self.levels)
        axes[0,0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        axes[0,0].grid(True, alpha=0.3)
        
        for i, app in enumerate(self.applications):
            axes[0,1].plot(x, apps_data[app]['artillery_avg_times'], 
                          marker='s', linewidth=2, label=app, markersize=8)
        
        axes[0,1].set_title('Czas odpowiedzi Artillery vs poziom złożoności')
        axes[0,1].set_xlabel('Poziom złożoności')
        axes[0,1].set_ylabel('Średni czas odpowiedzi (ms)')
        axes[0,1].set_xticks(x)
        axes[0,1].set_xticklabels(self.levels)
        axes[0,1].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        axes[0,1].grid(True, alpha=0.3)
        
        bars = []
        for i, app in enumerate(self.applications):
            bar = axes[1,0].bar(x + i*width, apps_data[app]['k6_requests'], 
                         width, label=app, alpha=0.8)
            bars.append(bar)
        
        for bar_group in bars:
            for bar in bar_group:
                height = bar.get_height()
                if height > 0:
                    axes[1,0].text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                                  f'{height:.0f}', ha='center', va='bottom', fontsize=8)
        
        axes[1,0].set_title('Liczba requestów k6 vs poziom złożoności')
        axes[1,0].set_xlabel('Poziom złożoności')
        axes[1,0].set_ylabel('Liczba requestów')
        axes[1,0].set_xticks(x + width * 1.5)
        axes[1,0].set_xticklabels(self.levels)
        axes[1,0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        axes[1,0].grid(True, alpha=0.3)
        
        bars = []
        for i, app in enumerate(self.applications):
            bar = axes[1,1].bar(x + i*width, apps_data[app]['artillery_requests'], 
                         width, label=app, alpha=0.8)
            bars.append(bar)
        
        for bar_group in bars:
            for bar in bar_group:
                height = bar.get_height()
                if height > 0:
                    axes[1,1].text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                                  f'{height:.0f}', ha='center', va='bottom', fontsize=8)
        
        axes[1,1].set_title('Liczba requestów Artillery vs poziom złożoności')
        axes[1,1].set_xlabel('Poziom złożoności')
        axes[1,1].set_ylabel('Liczba requestów')
        axes[1,1].set_xticks(x + width * 1.5)
        axes[1,1].set_xticklabels(self.levels)
        axes[1,1].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        axes[1,1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        try:
            plt.savefig(str(self.charts_dir / 'application_complexity_analysis.png'), dpi=300, bbox_inches='tight')
            print("Wykres zapisany: application_complexity_analysis.png")
        except Exception as e:
            print(f"Błąd zapisu wykresu: {e}")
        plt.close()
    
    def create_test_conditions_summary(self):
        
        
        has_data = False
        for level in self.levels:
            if level in self.k6_data and self.k6_data[level]:
                has_data = True
                break
            if level in self.artillery_data and self.artillery_data[level]:
                has_data = True
                break
        
        if not has_data:
            print("Brak danych do wyświetlenia wykresu")
            return
        
        for level in self.levels:
            self._create_single_level_test_conditions(level)
    
    def _create_single_level_test_conditions(self, level):
        print(f"Tworzenie wykresu warunków testów dla poziomu: {level}")
        
        has_k6_data = level in self.k6_data and self.k6_data[level]
        has_artillery_data = level in self.artillery_data and self.artillery_data[level]
        
        if not has_k6_data and not has_artillery_data:
            print(f"Brak danych dla poziomu {level}")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(20, 12))
        level_title = self._get_level_title(level)
        fig.suptitle(f'Warunki testów obciążeniowych - {level_title}', fontsize=16, fontweight='bold')
        
        test_conditions = []
        
        for app in self.applications:
            if has_k6_data and app in self.k6_data[level]:
                k6_data = self.k6_data[level][app]
                test_conditions.append({
                    'app': app.replace('-', ' ').title(),
                    'tool': 'k6',
                    'duration_min': k6_data['duration_ms'] / 60000,
                    'vus': k6_data['vus_max'],
                    'requests': k6_data['http_reqs_count'],
                    'avg_response_time': k6_data['http_req_duration_avg']
                })
            
            if has_artillery_data and app in self.artillery_data[level]:
                artillery_data = self.artillery_data[level][app]
                test_conditions.append({
                    'app': app.replace('-', ' ').title(),
                    'tool': 'artillery',
                    'duration_min': artillery_data['duration_ms'] / 60000,
                    'vus': artillery_data['vusers_created'],
                    'requests': artillery_data['http_requests'],
                    'avg_response_time': artillery_data['response_time_mean']
                })
        
        df = pd.DataFrame(test_conditions)
        
        if not df.empty:
            pivot_duration = df.pivot_table(values='duration_min', index='app', columns='tool', fill_value=0)
            bars = pivot_duration.plot(kind='bar', ax=axes[0,0], width=0.8)
            axes[0,0].set_title('Czas trwania testów (minuty)')
            axes[0,0].set_ylabel('Czas (min)')
            axes[0,0].legend(title='Narzędzie')
            axes[0,0].tick_params(axis='x', rotation=45)
            axes[0,0].grid(True, alpha=0.3)
            
            for container in axes[0,0].containers:
                axes[0,0].bar_label(container, fmt='%.1f', fontsize=8, fontweight='bold')
        
            pivot_vus = df.pivot_table(values='vus', index='app', columns='tool', fill_value=0)
            pivot_vus.plot(kind='bar', ax=axes[0,1], width=0.8)
            axes[0,1].set_title('Liczba użytkowników wirtualnych')
            axes[0,1].set_ylabel('Liczba użytkowników')
            axes[0,1].legend(title='Narzędzie')
            axes[0,1].tick_params(axis='x', rotation=45)
            axes[0,1].grid(True, alpha=0.3)
            
            for container in axes[0,1].containers:
                axes[0,1].bar_label(container, fmt='%.0f', fontsize=8, fontweight='bold')
            
            pivot_requests = df.pivot_table(values='requests', index='app', columns='tool', fill_value=0)
            pivot_requests.plot(kind='bar', ax=axes[1,0], width=0.8)
            axes[1,0].set_title('Liczba wykonanych requestów')
            axes[1,0].set_ylabel('Liczba requestów')
            axes[1,0].legend(title='Narzędzie')
            axes[1,0].tick_params(axis='x', rotation=45)
            axes[1,0].grid(True, alpha=0.3)
            
            for container in axes[1,0].containers:
                axes[1,0].bar_label(container, fmt='%.0f', fontsize=8, fontweight='bold')
            
            pivot_response = df.pivot_table(values='avg_response_time', index='app', columns='tool', fill_value=0)
            pivot_response.plot(kind='bar', ax=axes[1,1], width=0.8)
            axes[1,1].set_title('Średni czas odpowiedzi (ms)')
            axes[1,1].set_ylabel('Czas (ms)')
            axes[1,1].legend(title='Narzędzie')
            axes[1,1].tick_params(axis='x', rotation=45)
            axes[1,1].grid(True, alpha=0.3)
            
            for container in axes[1,1].containers:
                axes[1,1].bar_label(container, fmt='%.1f', fontsize=8, fontweight='bold')
        
        plt.tight_layout()
        try:
            filename = f'test_conditions_summary_{level}.png'
            plt.savefig(str(self.charts_dir / filename), dpi=300, bbox_inches='tight')
            print(f"Wykres zapisany: {filename}")
        except Exception as e:
            print(f"Błąd zapisu wykresu: {e}")
        plt.close()
    
    def create_heatmap_analysis(self):
        
        
        has_data = False
        for level in self.levels:
            if level in self.k6_data and self.k6_data[level]:
                has_data = True
                break
            if level in self.artillery_data and self.artillery_data[level]:
                has_data = True
                break
        
        if not has_data:
            print("Brak danych do wyświetlenia wykresu")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(24, 8))
        fig.suptitle('Heatmapa analizy wydajności aplikacji', fontsize=16, fontweight='bold')
        
        k6_matrix = []
        artillery_matrix = []
        labels = []
        
        for level in self.levels:
            level_k6 = []
            level_artillery = []
            
            for app in self.applications:
                if level in self.k6_data and app in self.k6_data[level]:
                    level_k6.append(self.k6_data[level][app]['http_req_duration_avg'])
                else:
                    level_k6.append(0)
                
                if level in self.artillery_data and app in self.artillery_data[level]:
                    level_artillery.append(self.artillery_data[level][app]['response_time_mean'])
                else:
                    level_artillery.append(0)
            
            k6_matrix.append(level_k6)
            artillery_matrix.append(level_artillery)
            labels.append(self._get_level_title(level))
        
        k6_df = pd.DataFrame(k6_matrix, index=labels, columns=self.applications)
        sns.heatmap(k6_df, annot=True, fmt='.1f', cmap='YlOrRd', ax=axes[0], 
                   cbar_kws={'label': 'Czas odpowiedzi (ms)'})
        axes[0].set_title('k6 - Średnie czasy odpowiedzi')
        axes[0].set_xlabel('Aplikacja')
        axes[0].set_ylabel('Poziom złożoności')
        
        artillery_df = pd.DataFrame(artillery_matrix, index=labels, columns=self.applications)
        sns.heatmap(artillery_df, annot=True, fmt='.1f', cmap='YlOrRd', ax=axes[1],
                   cbar_kws={'label': 'Czas odpowiedzi (ms)'})
        axes[1].set_title('Artillery - Średnie czasy odpowiedzi')
        axes[1].set_xlabel('Aplikacja')
        axes[1].set_ylabel('Poziom złożoności')
        
        plt.tight_layout()
        try:
            plt.savefig(str(self.charts_dir / 'performance_heatmap.png'), dpi=300, bbox_inches='tight')
            print("Wykres zapisany: performance_heatmap.png")
        except Exception as e:
            print(f"Błąd zapisu wykresu: {e}")
        plt.close()
    
    def generate_summary_report(self):
        
        
        report_path = self.charts_dir / 'load_testing_summary_report.txt'
        
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("RAPORT PODSUMOWUJĄCY TESTY OBCIĄŻENIOWE\n")
                f.write("=" * 80 + "\n\n")
                
                f.write("TESTOWANE APLIKACJE:\n")
                f.write("- React (CSR)\n")
                f.write("- Angular (CSR)\n") 
                f.write("- Angular SSR\n")
                f.write("- Next.js\n\n")
                
                f.write("POZIOMY ZŁOŻONOŚCI:\n")
                f.write("- Basic: Podstawowa funkcjonalność\n")
                f.write("- Semi-Advanced: Rozszerzona funkcjonalność\n")
                f.write("- Advanced: Pełna funkcjonalność z zaawansowanymi funkcjami\n\n")
                
                f.write("NARZĘDZIA TESTOWE:\n")
                f.write("- k6: Nowoczesne narzędzie do testów obciążeniowych\n")
                f.write("- Artillery: Popularne narzędzie do testów wydajnościowych\n\n")
                
                f.write("KLUCZOWE METRYKI:\n")
                f.write("- Czas odpowiedzi (średni, P90, P95)\n")
                f.write("- Liczba wykonanych requestów\n")
                f.write("- Liczba użytkowników wirtualnych\n")
                f.write("- Czas trwania testów\n")
                f.write("- Wskaźnik błędów\n\n")
                
                f.write("WYNIKI TESTOW:\n")
                f.write("-" * 40 + "\n")
                
                for level in self.levels:
                    f.write(f"\n{level.upper()}:\n")
                    for app in self.applications:
                        f.write(f"\n  {app.upper()}:\n")
                        
                        if level in self.k6_data and app in self.k6_data[level]:
                            k6_data = self.k6_data[level][app]
                            f.write(f"    k6:\n")
                            f.write(f"      - Czas odpowiedzi: {k6_data['http_req_duration_avg']:.2f}ms (średni), {k6_data['http_req_duration_p95']:.2f}ms (P95)\n")
                            f.write(f"      - Requesty: {k6_data['http_reqs_count']:,}\n")
                            f.write(f"      - VUs: {k6_data['vus_max']}\n")
                            f.write(f"      - Czas testu: {k6_data['duration_ms']/60000:.1f} min\n")
                        
                        if level in self.artillery_data and app in self.artillery_data[level]:
                            artillery_data = self.artillery_data[level][app]
                            f.write(f"    Artillery:\n")
                            f.write(f"      - Czas odpowiedzi: {artillery_data['response_time_mean']:.2f}ms (średni), {artillery_data['response_time_p95']:.2f}ms (P95)\n")
                            f.write(f"      - Requesty: {artillery_data['http_requests']:,}\n")
                            f.write(f"      - VUsers: {artillery_data['vusers_created']}\n")
                            f.write(f"      - Czas testu: {artillery_data['duration_ms']/60000:.1f} min\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("WYKRESY ZOSTAŁY ZAPISANE W FOLDERZE:\n")
                f.write(f"{self.charts_dir}\n\n")
                f.write("PLIKI WYKRESÓW:\n")
                f.write("- szczegolowa_analiza_czasow_odpowiedzi.png (5.3. Czas odpowiedzi serwera)\n")
                f.write("- analiza_bledow_i_wydajnosci.png (Wydajność pod obciążeniem)\n")
                f.write("- load_testing_comparison.png\n")
                f.write("- application_complexity_analysis.png\n")
                f.write("- test_conditions_summary.png\n")
                f.write("- performance_heatmap.png\n")
                f.write("- load_testing_summary_report.txt (ten plik)\n")
                f.write("=" * 80 + "\n")
            
            print(f"Raport zapisany w: {report_path}")
        except Exception as e:
            print(f"Błąd zapisu raportu: {e}")
    
    def run_analysis(self):
        
        print("=" * 60)
        
        try:
            self.load_k6_data()
            self.load_artillery_data()
            
            has_any_data = False
            for level in self.levels:
                if (level in self.k6_data and self.k6_data[level]) or \
                   (level in self.artillery_data and self.artillery_data[level]):
                    has_any_data = True
                    break
            
            if not has_any_data:
                print("\nUWAGA: Nie znaleziono żadnych danych testowych!")
                print("Sprawdź czy pliki JSON znajdują się w odpowiednich folderach:")
                for level in self.levels:
                    print(f"- {level}-results/reports/")
                return
            
            self.create_detailed_response_time_analysis()
            self.create_error_and_performance_analysis()
            self.create_response_time_comparison()
            self.create_application_complexity_analysis()
            self.create_test_conditions_summary()
            self.create_heatmap_analysis()
            
            self.generate_summary_report()
            
            
            
        except Exception as e:
            print(f"\nBŁĄD PODCZAS ANALIZY: {e}")
            print("Sprawdź czy wszystkie wymagane biblioteki są zainstalowane:")
            print("pip install matplotlib pandas numpy seaborn")

def main():
    analyzer = LoadTestAnalyzer()
    analyzer.run_analysis()

if __name__ == "__main__":
    main()
