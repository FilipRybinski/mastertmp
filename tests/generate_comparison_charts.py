import json
import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from pathlib import Path

plt.style.use('default')
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

phases_labels = {
    'basic': 'Aplikacja Podstawowa',
    'semi-advanced': 'Aplikacja Średnio Rozwinięta', 
    'advanced': 'Aplikacja Zaawansowana'
}

def load_json_data(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        return None

def extract_lighthouse_metrics(data):
    if not data or 'pages' not in data:
        return None
    
    metrics = {}
    for page_name, page_data in data['pages'].items():
        if 'runs' in page_data and page_data['runs']:
            avg_metrics = {}
            avg_scores = {}
            
            for run in page_data['runs']:
                if 'metrics' in run:
                    for key, value in run['metrics'].items():
                        if key not in avg_metrics:
                            avg_metrics[key] = []
                        avg_metrics[key].append(value)
                
                if 'scores' in run:
                    for key, value in run['scores'].items():
                        if key not in avg_scores:
                            avg_scores[key] = []
                        avg_scores[key].append(value)
            
            for key, values in avg_metrics.items():
                if values:
                    metrics[f"{page_name}_{key}"] = np.mean(values)
            
            for key, values in avg_scores.items():
                if values:
                    metrics[f"{page_name}_{key}"] = np.mean(values)
    
    return metrics

def extract_playwright_metrics(data):
    if not data or 'pages' not in data:
        return None
    
    metrics = {}
    for page_name, page_data in data['pages'].items():
        if 'runs' in page_data and page_data['runs']:
            avg_metrics = {}
            
            for run in page_data['runs']:
                if 'metrics' in run:
                    for key, value in run['metrics'].items():
                        if key not in avg_metrics:
                            avg_metrics[key] = []
                        avg_metrics[key].append(value)
            
            for key, values in avg_metrics.items():
                if values:
                    metrics[f"{page_name}_{key}"] = np.mean(values)
    
    return metrics

def load_bundle_data(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        return None

def create_comparison_charts(output_folder='tests/charts'):
    
    phases = {
        'basic': 'basic-results',
        'semi-advanced': 'semi-advanced-results', 
        'advanced': 'advanced-results'
    }
    
    frameworks = ['Next.js', 'React', 'Angular', 'Angular SSR']
    
    lighthouse_metrics = ['performance', 'accessibility', 'bestPractices', 'seo']
    core_web_vitals = ['firstContentfulPaint', 'largestContentfulPaint', 'firstInputDelay', 'cumulativeLayoutShift']
    
    all_data = {}
    
    for phase_name, phase_path in phases.items():
        all_data[phase_name] = {}
        
        lighthouse_dir = os.path.join(phase_path, 'json-results')
        if os.path.exists(lighthouse_dir):
            for file in os.listdir(lighthouse_dir):
                if file.endswith('-lighthouse-') and '.json' in file:
                    framework = None
                    for fw in frameworks:
                        if fw.lower().replace(' ', '') in file.lower():
                            framework = fw
                            break
                    
                    if framework:
                        file_path = os.path.join(lighthouse_dir, file)
                        data = load_json_data(file_path)
                        if data:
                            metrics = extract_lighthouse_metrics(data)
                            if metrics:
                                all_data[phase_name][framework] = {
                                    'lighthouse': metrics,
                                    'type': 'SSR' if 'SSR' in framework else 'CSR'
                                }
        
        bundle_file = os.path.join(phase_path, 'bundle-analysis', 'bundle-analysis.json')
        if os.path.exists(bundle_file):
            bundle_data = load_bundle_data(bundle_file)
            if bundle_data:
                for app in bundle_data.get('applications', []):
                    framework = app['name']
                    if framework in frameworks:
                        if framework not in all_data[phase_name]:
                            all_data[phase_name][framework] = {}
                        all_data[phase_name][framework]['bundle'] = {
                            'totalSizeMB': app['totalSizeMB'],
                            'jsSizeMB': app['breakdown']['javascript']['sizeMB'],
                            'cssSizeMB': app['breakdown']['css']['sizeMB']
                        }
    
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Porównanie Performance Score Lighthouse - Trzy fazy rozwoju aplikacji', fontsize=16, fontweight='bold')
    
    for i, framework in enumerate(frameworks):
        ax = axes[i//2, i%2]
        
        phases_list = []
        scores = []
        
        for phase_name in phases.keys():
            if framework in all_data[phase_name] and 'lighthouse' in all_data[phase_name][framework]:
                phases_list.append(phases_labels[phase_name])
                home_performance = None
                for key, value in all_data[phase_name][framework]['lighthouse'].items():
                    if 'Home_performance' in key or 'home_performance' in key:
                        home_performance = value
                        break
                if home_performance:
                    scores.append(home_performance)
                else:
                    scores.append(0)
        
        if phases_list and scores:
            bars = ax.bar(phases_list, scores, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
            ax.set_title(f'{framework}', fontweight='bold')
            ax.set_ylabel('Wynik Wydajności')
            ax.set_ylim(0, 100)
            
            for bar, score in zip(bars, scores):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                       f'{score:.1f}', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '01_wynik_wydajnosci_lighthouse.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Porównanie rozmiaru bundle - Trzy fazy rozwoju aplikacji', fontsize=16, fontweight='bold')
    
    for i, framework in enumerate(frameworks):
        ax = axes[i//2, i%2]
        
        phases_list = []
        bundle_sizes = []
        
        for phase_name in phases.keys():
            if framework in all_data[phase_name] and 'bundle' in all_data[phase_name][framework]:
                phases_list.append(phases_labels[phase_name])
                bundle_sizes.append(all_data[phase_name][framework]['bundle']['totalSizeMB'])
        
        if phases_list and bundle_sizes:
            bars = ax.bar(phases_list, bundle_sizes, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
            ax.set_title(f'{framework}', fontweight='bold')
            ax.set_ylabel('Rozmiar (MB)')
            
            for bar, size in zip(bars, bundle_sizes):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'{size:.2f}MB', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '02_rozmiar_bundle.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Porównanie First Contentful Paint (FCP) - Trzy fazy rozwoju aplikacji', fontsize=16, fontweight='bold')
    
    for i, framework in enumerate(frameworks):
        ax = axes[i//2, i%2]
        
        phases_list = []
        fcp_values = []
        
        for phase_name in phases.keys():
            if framework in all_data[phase_name] and 'lighthouse' in all_data[phase_name][framework]:
                phases_list.append(phases_labels[phase_name])
                home_fcp = None
                for key, value in all_data[phase_name][framework]['lighthouse'].items():
                    if 'Home_firstContentfulPaint' in key or 'home_firstContentfulPaint' in key:
                        home_fcp = value
                        break
                if home_fcp:
                    fcp_values.append(home_fcp)
                else:
                    fcp_values.append(0)
        
        if phases_list and fcp_values:
            bars = ax.bar(phases_list, fcp_values, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
            ax.set_title(f'{framework}', fontweight='bold')
            ax.set_ylabel('FCP (ms)')
            
            for bar, fcp in zip(bars, fcp_values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                       f'{fcp:.0f}ms', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '03_first_contentful_paint.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    if 'Next.js' in all_data.get('basic', {}) and 'Next.js' in all_data.get('advanced', {}):
        fig, ax = plt.subplots(figsize=(14, 8))
        
        metrics_to_compare = ['performance', 'accessibility', 'bestPractices', 'seo']
        metrics_labels = ['Wydajność', 'Dostępność', 'Najlepsze Praktyki', 'SEO']
        phases_names = list(phases.keys())
        
        x = np.arange(len(metrics_to_compare))
        width = 0.25
        
        for i, phase_name in enumerate(phases_names):
            if 'Next.js' in all_data[phase_name] and 'lighthouse' in all_data[phase_name]['Next.js']:
                values = []
                for metric in metrics_to_compare:
                    home_metric = None
                    for key, value in all_data[phase_name]['Next.js']['lighthouse'].items():
                        if f'Home_{metric}' in key or f'home_{metric}' in key:
                            home_metric = value
                            break
                    values.append(home_metric if home_metric else 0)
                
                bars = ax.bar(x + i*width, values, width, label=phases_labels[phase_name], 
                             color=['#FF6B6B', '#4ECDC4', '#45B7D1'][i])
                
                for bar, value in zip(bars, values):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                           f'{value:.1f}', ha='center', va='bottom')
        
        ax.set_xlabel('Metryki Lighthouse')
        ax.set_ylabel('Wynik')
        ax.set_title('Porównanie wszystkich metryk Lighthouse - Next.js (trzy fazy rozwoju)', fontweight='bold')
        ax.set_xticks(x + width)
        ax.set_xticklabels(metrics_labels)
        ax.set_ylim(0, 100)
        ax.legend()
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_folder, '04_nextjs_wszystkie_metryki.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Trend rozwoju aplikacji - Porównanie metryk w czasie', fontsize=16, fontweight='bold')
    
    phases_order = ['basic', 'semi-advanced', 'advanced']
    
    for i, framework in enumerate(frameworks):
        ax = axes[i//2, i%2]
        
        performance_scores = []
        bundle_sizes = []
        
        for phase_name in phases_order:
            if framework in all_data[phase_name]:
                perf_score = 0
                if 'lighthouse' in all_data[phase_name][framework]:
                    for key, value in all_data[phase_name][framework]['lighthouse'].items():
                        if 'Home_performance' in key or 'home_performance' in key:
                            perf_score = value
                            break
                performance_scores.append(perf_score)
                
                bundle_size = 0
                if 'bundle' in all_data[phase_name][framework]:
                    bundle_size = all_data[phase_name][framework]['bundle']['totalSizeMB']
                bundle_sizes.append(bundle_size)
        
        if performance_scores and bundle_sizes:
            ax2 = ax.twinx()
            
            line1 = ax.plot([phases_labels[p] for p in phases_order], performance_scores, 'o-', color='#FF6B6B', linewidth=2, markersize=8, label='Wynik Wydajności')
            line2 = ax2.plot([phases_labels[p] for p in phases_order], bundle_sizes, 's-', color='#4ECDC4', linewidth=2, markersize=8, label='Rozmiar Bundle (MB)')
            
            ax.set_title(f'{framework}', fontweight='bold')
            ax.set_ylabel('Wynik Wydajności', color='#FF6B6B')
            ax2.set_ylabel('Rozmiar Bundle (MB)', color='#4ECDC4')
            ax.set_ylim(0, 100)
            
            for x, y in zip([phases_labels[p] for p in phases_order], performance_scores):
                ax.text(x, y + 2, f'{y:.1f}', ha='center', va='bottom', color='#FF6B6B')
            
            for x, y in zip([phases_labels[p] for p in phases_order], bundle_sizes):
                ax2.text(x, y + 0.1, f'{y:.2f}', ha='center', va='bottom', color='#4ECDC4')
            
            lines = line1 + line2
            labels = [l.get_label() for l in lines]
            ax.legend(lines, labels, loc='upper left')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '05_trend_rozwoju.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    fig, axes = plt.subplots(1, 3, figsize=(20, 8))
    fig.suptitle('Porównanie CSR vs SSR - Trzy fazy rozwoju aplikacji', fontsize=16, fontweight='bold')
    
    for i, phase_name in enumerate(phases.keys()):
        ax = axes[i]
        
        csr_frameworks = []
        ssr_frameworks = []
        csr_scores = []
        ssr_scores = []
        
        for framework in frameworks:
            if framework in all_data[phase_name] and 'lighthouse' in all_data[phase_name][framework]:
                home_performance = None
                for key, value in all_data[phase_name][framework]['lighthouse'].items():
                    if 'Home_performance' in key or 'home_performance' in key:
                        home_performance = value
                        break
                
                if home_performance:
                    if 'SSR' in framework:
                        ssr_frameworks.append(framework)
                        ssr_scores.append(home_performance)
                    else:
                        csr_frameworks.append(framework)
                        csr_scores.append(home_performance)
        
        if csr_frameworks and ssr_frameworks:
            x = np.arange(len(csr_frameworks + ssr_frameworks))
            all_scores = csr_scores + ssr_scores
            all_frameworks = csr_frameworks + ssr_frameworks
            
            colors = ['#FF6B6B'] * len(csr_frameworks) + ['#4ECDC4'] * len(ssr_frameworks)
            bars = ax.bar(x, all_scores, color=colors)
            
            ax.set_title(f'{phases_labels[phase_name]}', fontweight='bold')
            ax.set_ylabel('Wynik Wydajności')
            ax.set_ylim(0, 100)
            ax.set_xticks(x)
            ax.set_xticklabels(all_frameworks, rotation=45, ha='right')
            
            for bar, score in zip(bars, all_scores):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                       f'{score:.1f}', ha='center', va='bottom')
            
            from matplotlib.patches import Patch
            legend_elements = [Patch(facecolor='#FF6B6B', label='CSR'),
                             Patch(facecolor='#4ECDC4', label='SSR')]
            ax.legend(handles=legend_elements)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '06_csr_vs_ssr_porownanie.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Analiza wpływu rozmiaru bundle na wydajność - Trzy fazy rozwoju', fontsize=16, fontweight='bold')
    
    for i, framework in enumerate(frameworks):
        ax = axes[i//2, i%2]
        
        bundle_sizes = []
        performance_scores = []
        
        for phase_name in phases.keys():
            if framework in all_data[phase_name]:
                bundle_size = 0
                if 'bundle' in all_data[phase_name][framework]:
                    bundle_size = all_data[phase_name][framework]['bundle']['totalSizeMB']
                
                perf_score = 0
                if 'lighthouse' in all_data[phase_name][framework]:
                    for key, value in all_data[phase_name][framework]['lighthouse'].items():
                        if 'Home_performance' in key or 'home_performance' in key:
                            perf_score = value
                            break
                
                if bundle_size > 0 and perf_score > 0:
                    bundle_sizes.append(bundle_size)
                    performance_scores.append(perf_score)
        
        if bundle_sizes and performance_scores:
            ax.scatter(bundle_sizes, performance_scores, s=100, alpha=0.7, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
            
            for j, phase_name in enumerate(phases.keys()):
                if framework in all_data[phase_name]:
                    bundle_size = 0
                    perf_score = 0
                    if 'bundle' in all_data[phase_name][framework]:
                        bundle_size = all_data[phase_name][framework]['bundle']['totalSizeMB']
                    if 'lighthouse' in all_data[phase_name][framework]:
                        for key, value in all_data[phase_name][framework]['lighthouse'].items():
                            if 'Home_performance' in key or 'home_performance' in key:
                                perf_score = value
                                break
                    if bundle_size > 0 and perf_score > 0:
                        ax.annotate(phases_labels[phase_name], (bundle_size, perf_score), 
                                  xytext=(5, 5), textcoords='offset points', fontsize=8)
            
            ax.set_title(f'{framework}', fontweight='bold')
            ax.set_xlabel('Rozmiar Bundle (MB)')
            ax.set_ylabel('Wynik Wydajności')
            ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '07_wplyw_bundle_na_wydajnosc.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Porównanie Core Web Vitals - Trzy fazy rozwoju aplikacji', fontsize=16, fontweight='bold')
    
    cwv_metrics = {
        'firstContentfulPaint': 'First Contentful Paint (ms)',
        'largestContentfulPaint': 'Largest Contentful Paint (ms)',
        'firstInputDelay': 'First Input Delay (ms)',
        'cumulativeLayoutShift': 'Cumulative Layout Shift'
    }
    
    for i, (metric_key, metric_label) in enumerate(cwv_metrics.items()):
        ax = axes[i//2, i%2]
        
        frameworks_data = {}
        for framework in frameworks:
            frameworks_data[framework] = []
            for phase_name in phases.keys():
                if framework in all_data[phase_name] and 'lighthouse' in all_data[phase_name][framework]:
                    home_metric = None
                    for key, value in all_data[phase_name][framework]['lighthouse'].items():
                        if f'Home_{metric_key}' in key or f'home_{metric_key}' in key:
                            home_metric = value
                            break
                    frameworks_data[framework].append(home_metric if home_metric else 0)
        
        x = np.arange(len(phases))
        width = 0.2
        
        for j, framework in enumerate(frameworks):
            if frameworks_data[framework]:
                bars = ax.bar(x + j*width, frameworks_data[framework], width, 
                             label=framework, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'][j])
                
                for bar, value in zip(bars, frameworks_data[framework]):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + (max(frameworks_data[framework]) * 0.01),
                           f'{value:.1f}', ha='center', va='bottom', fontsize=8)
        
        ax.set_title(metric_label, fontweight='bold')
        ax.set_xlabel('Faza rozwoju')
        ax.set_ylabel(metric_label.split('(')[0].strip())
        ax.set_xticks(x + width * 1.5)
        ax.set_xticklabels([phases_labels[p] for p in phases.keys()])
        ax.legend()
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '08_core_web_vitals.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    if 'advanced' in all_data:
        fig, ax = plt.subplots(figsize=(12, 12), subplot_kw=dict(projection='polar'))
        
        metrics = ['performance', 'accessibility', 'bestPractices', 'seo']
        metrics_labels = ['Wydajność', 'Dostępność', 'Najlepsze\nPraktyki', 'SEO']
        
        angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
        angles += angles[:1] 
        
        for framework in frameworks:
            if framework in all_data['advanced'] and 'lighthouse' in all_data['advanced'][framework]:
                values = []
                for metric in metrics:
                    home_metric = 0
                    for key, value in all_data['advanced'][framework]['lighthouse'].items():
                        if f'Home_{metric}' in key or f'home_{metric}' in key:
                            home_metric = value
                            break
                    values.append(home_metric)
                
                values += values[:1]  
                
                ax.plot(angles, values, 'o-', linewidth=2, label=framework, markersize=8)
                ax.fill(angles, values, alpha=0.1)
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metrics_labels)
        ax.set_ylim(0, 100)
        ax.set_title('Porównanie wszystkich metryk Lighthouse - Faza Zaawansowana', fontsize=16, fontweight='bold', pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
        ax.grid(True)
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_folder, '09_wykres_radarowy.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    fig, ax = plt.subplots(figsize=(14, 10))
    
    framework_data = {}
    for framework in frameworks:
        framework_data[framework] = {
            'basic': {'performance': 0, 'bundle': 0},
            'semi-advanced': {'performance': 0, 'bundle': 0},
            'advanced': {'performance': 0, 'bundle': 0}
        }
        
        for phase_name in phases.keys():
            if framework in all_data[phase_name]:
                if 'lighthouse' in all_data[phase_name][framework]:
                    for key, value in all_data[phase_name][framework]['lighthouse'].items():
                        if 'Home_performance' in key or 'home_performance' in key:
                            framework_data[framework][phase_name]['performance'] = value
                            break
                
                if 'bundle' in all_data[phase_name][framework]:
                    framework_data[framework][phase_name]['bundle'] = all_data[phase_name][framework]['bundle']['totalSizeMB']
    
    performance_matrix = []
    bundle_matrix = []
    framework_names = []
    
    for framework in frameworks:
        framework_names.append(framework)
        perf_row = []
        bundle_row = []
        
        for phase_name in phases_order:
            perf_row.append(framework_data[framework][phase_name]['performance'])
            bundle_row.append(framework_data[framework][phase_name]['bundle'])
        
        performance_matrix.append(perf_row)
        bundle_matrix.append(bundle_row)
    
    im1 = ax.imshow(performance_matrix, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)
    
    ax.set_xticks(range(len(phases_order)))
    ax.set_yticks(range(len(frameworks)))
    ax.set_xticklabels([phases_labels[p] for p in phases_order])
    ax.set_yticklabels(framework_names)
    
    for i in range(len(frameworks)):
        for j in range(len(phases_order)):
            text = ax.text(j, i, f'{performance_matrix[i][j]:.1f}', 
                          ha="center", va="center", color="black", fontweight='bold')
    
    ax.set_title('Heatmapa Performance Score - Porównanie frameworków i faz rozwoju', fontsize=16, fontweight='bold')
    ax.set_xlabel('Faza rozwoju aplikacji')
    ax.set_ylabel('Framework')
    
    cbar = plt.colorbar(im1, ax=ax)
    cbar.set_label('Wynik Wydajności')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '10_heatmapa_wydajnosci.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    for phase_name in phases.keys():
        fig, ax = plt.subplots(figsize=(14, 8))
        
        frameworks_data = []
        performance_scores = []
        bundle_sizes = []
        
        for framework in frameworks:
            if framework in all_data[phase_name]:
                frameworks_data.append(framework)
                
                perf_score = 0
                if 'lighthouse' in all_data[phase_name][framework]:
                    for key, value in all_data[phase_name][framework]['lighthouse'].items():
                        if 'Home_performance' in key or 'home_performance' in key:
                            perf_score = value
                            break
                performance_scores.append(perf_score)
                
                bundle_size = 0
                if 'bundle' in all_data[phase_name][framework]:
                    bundle_size = all_data[phase_name][framework]['bundle']['totalSizeMB']
                bundle_sizes.append(bundle_size)
        
        if frameworks_data:
            x = np.arange(len(frameworks_data))
            width = 0.35
            
            bars1 = ax.bar(x - width/2, performance_scores, width, label='Wynik Wydajności', color='#FF6B6B')
            ax2 = ax.twinx()
            bars2 = ax2.bar(x + width/2, bundle_sizes, width, label='Rozmiar Bundle (MB)', color='#4ECDC4')
            
            for bar, score in zip(bars1, performance_scores):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                       f'{score:.1f}', ha='center', va='bottom', fontweight='bold')
            
            for bar, size in zip(bars2, bundle_sizes):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{size:.2f}MB', ha='center', va='bottom', fontweight='bold')
            
            ax.set_xlabel('Framework')
            ax.set_ylabel('Wynik Wydajności', color='#FF6B6B')
            ax2.set_ylabel('Rozmiar Bundle (MB)', color='#4ECDC4')
            ax.set_title(f'Porównanie wszystkich frameworków - {phases_labels[phase_name]}', fontsize=16, fontweight='bold')
            ax.set_xticks(x)
            ax.set_xticklabels(frameworks_data, rotation=45, ha='right')
            ax.set_ylim(0, 100)
            
            ax.legend(loc='upper left')
            ax2.legend(loc='upper right')
            
            plt.tight_layout()
            plt.savefig(os.path.join(output_folder, f'11_porownanie_frameworkow_{phase_name}.png'), dpi=300, bbox_inches='tight')
            plt.close()
    
    fig, axes = plt.subplots(1, 3, figsize=(20, 8))
    fig.suptitle('Rozkład rozmiaru bundle w trzech fazach rozwoju', fontsize=16, fontweight='bold')
    
    for i, phase_name in enumerate(phases.keys()):
        ax = axes[i]
        
        frameworks_data = []
        bundle_sizes = []
        
        for framework in frameworks:
            if framework in all_data[phase_name] and 'bundle' in all_data[phase_name][framework]:
                frameworks_data.append(framework)
                bundle_sizes.append(all_data[phase_name][framework]['bundle']['totalSizeMB'])
        
        if frameworks_data and bundle_sizes:
            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
            wedges, texts, autotexts = ax.pie(bundle_sizes, labels=frameworks_data, autopct='%1.1f%%', 
                                             colors=colors[:len(frameworks_data)], startangle=90)
            
            for j, (wedge, size) in enumerate(zip(wedges, bundle_sizes)):
                ax.text(0, 0, f'{size:.2f}MB', ha='center', va='center', fontweight='bold', fontsize=12)
                break 
            
            ax.set_title(f'{phases_labels[phase_name]}', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '12_rozklad_bundle.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    phases_order = ['basic', 'semi-advanced', 'advanced']
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    
    for i, framework in enumerate(frameworks):
        performance_scores = []
        
        for phase_name in phases_order:
            if framework in all_data[phase_name] and 'lighthouse' in all_data[phase_name][framework]:
                perf_score = 0
                for key, value in all_data[phase_name][framework]['lighthouse'].items():
                    if 'Home_performance' in key or 'home_performance' in key:
                        perf_score = value
                        break
                performance_scores.append(perf_score)
            else:
                performance_scores.append(0)
        
        if performance_scores:
            line = ax.plot([phases_labels[p] for p in phases_order], performance_scores, 
                          'o-', linewidth=3, markersize=10, label=framework, color=colors[i])
            
            for x, y in zip([phases_labels[p] for p in phases_order], performance_scores):
                ax.text(x, y + 2, f'{y:.1f}', ha='center', va='bottom', fontweight='bold')
    
    ax.set_xlabel('Faza rozwoju aplikacji')
    ax.set_ylabel('Wynik Wydajności')
    ax.set_title('Trend wydajności dla każdego frameworku', fontsize=16, fontweight='bold')
    ax.set_ylim(0, 100)
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '13_trend_wydajnosci_frameworkow.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    fig, axes = plt.subplots(1, 3, figsize=(20, 8))
    fig.suptitle('Porównanie CSR vs SSR - Wynik wydajności w trzech fazach', fontsize=16, fontweight='bold')
    
    for i, phase_name in enumerate(phases.keys()):
        ax = axes[i]
        
        csr_frameworks = []
        ssr_frameworks = []
        csr_scores = []
        ssr_scores = []
        
        for framework in frameworks:
            if framework in all_data[phase_name] and 'lighthouse' in all_data[phase_name][framework]:
                perf_score = 0
                for key, value in all_data[phase_name][framework]['lighthouse'].items():
                    if 'Home_performance' in key or 'home_performance' in key:
                        perf_score = value
                        break
                
                if 'SSR' in framework:
                    ssr_frameworks.append(framework)
                    ssr_scores.append(perf_score)
                else:
                    csr_frameworks.append(framework)
                    csr_scores.append(perf_score)
        
        if csr_frameworks and ssr_frameworks:
            x = np.arange(len(csr_frameworks + ssr_frameworks))
            width = 0.8
            
            all_scores = csr_scores + ssr_scores
            all_frameworks = csr_frameworks + ssr_frameworks
            
            colors = ['#FF6B6B'] * len(csr_frameworks) + ['#4ECDC4'] * len(ssr_frameworks)
            bars = ax.bar(x, all_scores, width, color=colors, alpha=0.8)
            
            for bar, score in zip(bars, all_scores):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                       f'{score:.1f}', ha='center', va='bottom', fontweight='bold')
            
            ax.set_title(f'{phases_labels[phase_name]}', fontweight='bold')
            ax.set_ylabel('Wynik Wydajności')
            ax.set_ylim(0, 100)
            ax.set_xticks(x)
            ax.set_xticklabels(all_frameworks, rotation=45, ha='right')
            
            from matplotlib.patches import Patch
            legend_elements = [Patch(facecolor='#FF6B6B', label='CSR', alpha=0.8),
                             Patch(facecolor='#4ECDC4', label='SSR', alpha=0.8)]
            ax.legend(handles=legend_elements)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '14_csr_vs_ssr_slupkowy.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    fig, ax = plt.subplots(figsize=(16, 10))
    
    frameworks_data = []
    basic_fcp = []
    semi_advanced_fcp = []
    advanced_fcp = []
    
    for framework in frameworks:
        frameworks_data.append(framework)
        
        fcp_basic = 0
        fcp_semi = 0
        fcp_advanced = 0
        
        if 'basic' in all_data and framework in all_data['basic'] and 'lighthouse' in all_data['basic'][framework]:
            for key, value in all_data['basic'][framework]['lighthouse'].items():
                if 'Home_firstContentfulPaint' in key or 'home_firstContentfulPaint' in key:
                    fcp_basic = value
                    break
        
        if 'semi-advanced' in all_data and framework in all_data['semi-advanced'] and 'lighthouse' in all_data['semi-advanced'][framework]:
            for key, value in all_data['semi-advanced'][framework]['lighthouse'].items():
                if 'Home_firstContentfulPaint' in key or 'home_firstContentfulPaint' in key:
                    fcp_semi = value
                    break
        
        if 'advanced' in all_data and framework in all_data['advanced'] and 'lighthouse' in all_data['advanced'][framework]:
            for key, value in all_data['advanced'][framework]['lighthouse'].items():
                if 'Home_firstContentfulPaint' in key or 'home_firstContentfulPaint' in key:
                    fcp_advanced = value
                    break
        
        basic_fcp.append(fcp_basic)
        semi_advanced_fcp.append(fcp_semi)
        advanced_fcp.append(fcp_advanced)
    
    x = np.arange(len(frameworks_data))
    width = 0.25
    
    bars1 = ax.bar(x - width, basic_fcp, width, label=phases_labels['basic'], color='#FF6B6B', alpha=0.8)
    bars2 = ax.bar(x, semi_advanced_fcp, width, label=phases_labels['semi-advanced'], color='#4ECDC4', alpha=0.8)
    bars3 = ax.bar(x + width, advanced_fcp, width, label=phases_labels['advanced'], color='#45B7D1', alpha=0.8)
    
    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                       f'{height:.0f}ms', ha='center', va='bottom', fontsize=9)
    
    ax.set_xlabel('Framework')
    ax.set_ylabel('First Contentful Paint (ms)')
    ax.set_title('Porównanie FCP - Najważniejsza metryka Core Web Vitals', fontsize=16, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(frameworks_data)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '15_fcp_prosty.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    fig, axes = plt.subplots(1, 3, figsize=(20, 8))
    fig.suptitle('Ranking frameworków według wydajności w trzech fazach rozwoju', fontsize=16, fontweight='bold')
    
    for i, phase_name in enumerate(phases.keys()):
        ax = axes[i]
        
        framework_scores = []
        framework_names = []
        
        for framework in frameworks:
            if framework in all_data[phase_name] and 'lighthouse' in all_data[phase_name][framework]:
                perf_score = 0
                for key, value in all_data[phase_name][framework]['lighthouse'].items():
                    if 'Home_performance' in key or 'home_performance' in key:
                        perf_score = value
                        break
                
                if perf_score > 0:
                    framework_scores.append(perf_score)
                    framework_names.append(framework)
        
        if framework_scores:
            sorted_data = sorted(zip(framework_scores, framework_names), reverse=True)
            scores, names = zip(*sorted_data)
            
            colors = ['#2ECC71', '#3498DB', '#E74C3C', '#F39C12'] 
            bars = ax.barh(range(len(scores)), scores, color=colors[:len(scores)], alpha=0.8)
            
            for j, (bar, score) in enumerate(zip(bars, scores)):
                width = bar.get_width()
                ax.text(width + 1, bar.get_y() + bar.get_height()/2, 
                       f'{score:.1f}', ha='left', va='center', fontweight='bold')
            
            ax.set_yticks(range(len(names)))
            ax.set_yticklabels(names)
            ax.set_xlabel('Wynik Wydajności')
            ax.set_title(f'{phases_labels[phase_name]}', fontweight='bold')
            ax.set_xlim(0, 100)
            ax.grid(True, alpha=0.3)
            
            for j, (score, name) in enumerate(zip(scores, names)):
                ax.text(-5, j, f'{j+1}.', ha='center', va='center', fontweight='bold', fontsize=14)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '16_ranking_wydajnosci.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    

if __name__ == "__main__":
    output_folder = 'tests/comparison_charts_new'
    os.makedirs(output_folder, exist_ok=True)
    
    
    create_comparison_charts(output_folder)
