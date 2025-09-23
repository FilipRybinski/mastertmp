#!/usr/bin/env python3

import os
import json
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path
import numpy as np
import subprocess
import sys

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'

class ComplexityBundleAnalyzer:
    def __init__(self):
        self.complexity_levels = [
            {'name': 'Minimalna', 'path': './basic'},
            {'name': 'Średnia', 'path': './semi-advanced'},
            {'name': 'Wysoka', 'path': './advanced'}
        ]
        
        self.applications = [
            {'name': 'Angular', 'folder': 'angular', 'build_path': 'dist/angular', 'build_cmd': 'ng build'},
            {'name': 'Angular SSR', 'folder': 'angular-ssr', 'build_path': 'dist/angular-ssr', 'build_cmd': 'ng build'},
            {'name': 'Next.js', 'folder': 'nextjs', 'build_path': '.next', 'build_cmd': 'npm run build'},
            {'name': 'React', 'folder': 'react', 'build_path': 'dist', 'build_cmd': 'npm run build'}
        ]
        
        self.results = {}
        
        self.colors = ['#2E86AB', '#A23B72', '#F18F01']
        
        self.charts_dir = './wykresy-bundle'
        os.makedirs(self.charts_dir, exist_ok=True)
    
    def run_command(self, command, cwd, description):
        try:
            result = subprocess.run(
                command, 
                shell=True, 
                cwd=cwd, 
                capture_output=True, 
                text=True, 
                timeout=300 
            )
            if result.returncode == 0:
                return True
            else:
                return False
        except subprocess.TimeoutExpired:
            return False
        except Exception as e:
            return False
    
    def build_application(self, complexity_level, application):
        app_path = os.path.join(complexity_level['path'], application['folder'])
        
        if not os.path.exists(app_path):
            return False
        
        package_json = os.path.join(app_path, 'package.json')
        if not os.path.exists(package_json):
            return False
        
        node_modules = os.path.join(app_path, 'node_modules')
        if not os.path.exists(node_modules):
            if not self.run_command('npm install', app_path, f'Instalowanie zależności {application["name"]} ({complexity_level["name"]})'):
                return False
        
        return self.run_command(
            application['build_cmd'], 
            app_path, 
            f'Budowanie {application["name"]} ({complexity_level["name"]})'
        )
    
    def build_all_applications(self):
        build_results = {}
        for level in self.complexity_levels:
            build_results[level['name']] = {}
            for app in self.applications:
                success = self.build_application(level, app)
                build_results[level['name']][app['name']] = success
        return build_results
        
    def calculate_directory_size(self, dir_path):
        try:
            if not os.path.exists(dir_path):
                return 0
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(dir_path):
                for filename in filenames:
                    file_path = os.path.join(dirpath, filename)
                    if os.path.isfile(file_path):
                        total_size += os.path.getsize(file_path)
            return total_size
        except Exception as e:
            return 0
    
    def analyze_bundle(self, complexity_level, application):
        full_path = os.path.join(complexity_level['path'], application['folder'], application['build_path'])
        size = self.calculate_directory_size(full_path)
        if size == 0:
            return None
        file_count = 0
        if os.path.exists(full_path):
            for dirpath, dirnames, filenames in os.walk(full_path):
                file_count += len(filenames)
        size_kb = size / 1024
        size_mb = size / (1024 * 1024)
        return {
            'complexity': complexity_level['name'],
            'size_bytes': size,
            'size_kb': size_kb,
            'size_mb': size_mb,
            'file_count': file_count,
            'path': full_path
        }
    
    def run_analysis(self):
        for app in self.applications:
            self.results[app['name']] = []
            for level in self.complexity_levels:
                result = self.analyze_bundle(level, app)
                if result:
                    self.results[app['name']].append(result)
        self.generate_reports()
    
    def run_full_analysis(self):
        build_results = self.build_all_applications()
        all_built = True
        for level_name, apps in build_results.items():
            for app_name, success in apps.items():
                if not success:
                    all_built = False
        if not all_built:
            return False
        self.run_analysis()
        return True
    
    def create_individual_chart(self, app_name, app_results):
        if len(app_results) != 3:
            return
        plt.style.use('default')
        fig, ax = plt.subplots(figsize=(12, 8))
        complexities = [r['complexity'] for r in app_results]
        sizes_mb = [r['size_mb'] for r in app_results]
        bars = ax.bar(complexities, sizes_mb, 
                     color=self.colors, 
                     alpha=0.9, 
                     edgecolor='#2c3e50', 
                     linewidth=2,
                     width=0.6)
        for bar, size in zip(bars, sizes_mb):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + height*0.02,
                   f'{size:.2f} MB', 
                   ha='center', 
                   va='bottom', 
                   fontweight='bold',
                   fontsize=12,
                   color='#2c3e50')
        ax.set_title(f'{app_name} - analiza rozmiaru aplikacji', 
                    fontsize=18, 
                    fontweight='bold', 
                    pad=30,
                    color='#2c3e50')
        ax.set_ylabel('Rozmiar aplikacji (MB)', fontsize=14, fontweight='bold', color='#2c3e50')
        ax.set_xlabel('Poziom złożoności funkcjonalnej', fontsize=14, fontweight='bold', color='#2c3e50')
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3e7')
        ax.tick_params(axis='x', rotation=15, labelsize=12, colors='#2c3e50')
        ax.tick_params(axis='y', labelsize=11, colors='#2c3e50')
        ax.set_facecolor('#f8f9fa')
        plt.tight_layout()
        safe_name = app_name.replace(' ', '-').replace('(', '').replace(')', '')
        output_file = os.path.join(self.charts_dir, f'{safe_name}-bundle-chart.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()  
    
    def generate_charts(self):
        for app_name, app_results in self.results.items():
            if len(app_results) == 3:
                self.create_individual_chart(app_name, app_results)
    
    def generate_summary_chart(self):
        app_names = []
        basic_sizes = []
        semi_sizes = []
        advanced_sizes = []
        for app_name, app_results in self.results.items():
            if len(app_results) == 3:
                app_names.append(app_name)
                basic_sizes.append(app_results[0]['size_mb']) 
                semi_sizes.append(app_results[1]['size_mb'])
                advanced_sizes.append(app_results[2]['size_mb']) 
        x = np.arange(len(app_names))
        width = 0.25
        fig, ax = plt.subplots(figsize=(16, 10))
        bars1 = ax.bar(x - width, basic_sizes, width, label='Minimalna', color=self.colors[0], alpha=0.9, edgecolor='#2c3e50', linewidth=1.5)
        bars2 = ax.bar(x, semi_sizes, width, label='Średnia', color=self.colors[1], alpha=0.9, edgecolor='#2c3e50', linewidth=1.5)
        bars3 = ax.bar(x + width, advanced_sizes, width, label='Wysoka', color=self.colors[2], alpha=0.9, edgecolor='#2c3e50', linewidth=1.5)
        ax.set_xlabel('Framework', fontsize=16, fontweight='bold', color='#2c3e50')
        ax.set_ylabel('Rozmiar aplikacji (MB)', fontsize=16, fontweight='bold', color='#2c3e50')
        ax.set_title('Porównanie rozmiarów aplikacji - wszystkie frameworki', 
                    fontsize=20, fontweight='bold', color='#2c3e50', pad=30)
        ax.set_xticks(x)
        ax.set_xticklabels(app_names, fontsize=12, color='#2c3e50')
        legend = ax.legend(title='Poziom złożoności funkcjonalnej', title_fontsize=14, fontsize=12, 
                          frameon=True, fancybox=True, shadow=True)
        legend.get_title().set_color('#2c3e50')
        ax.grid(True, alpha=0.3, axis='y', linestyle='--', color='#bdc3c7')
        ax.set_axisbelow(True)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#bdc3c7')
        ax.spines['bottom'].set_color('#bdc3c7')
        for bars in [bars1, bars2, bars3]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{height:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        ax.set_facecolor('#f8f9fa')
        plt.tight_layout()
        output_file = os.path.join(self.charts_dir, 'podsumowanie-wszystkie-frameworki.png')
        plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
    
    def generate_json_report(self):
        json_report = {
            'generated_at': str(Path().cwd()),
            'summary': {
                'total_applications': len(self.results),
                'complexity_levels': [level['name'] for level in self.complexity_levels],
                'applications': list(self.results.keys())
            },
            'results': self.results
        }
        output_file = os.path.join(self.charts_dir, 'dane-bundle-analysis.json')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(json_report, f, indent=2, ensure_ascii=False)
    
    def generate_reports(self):
        self.generate_charts()
        self.generate_summary_chart()
        self.generate_json_report()
        self.display_summary()
    
    def display_summary(self):
        for app_name, app_results in self.results.items():
            if len(app_results) == 3:
                basic = app_results[0]
                semi = app_results[1]
                advanced = app_results[2]
                growth_basic_to_advanced = ((advanced['size_mb'] / basic['size_mb'] - 1) * 100)
                pass

def main():
    analyzer = ComplexityBundleAnalyzer()
    
    try:
        analyzer.run_full_analysis()
    except Exception as e:
        print(f'Błąd podczas analizy: {e}')
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
