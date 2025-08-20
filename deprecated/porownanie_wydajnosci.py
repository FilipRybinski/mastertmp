#!/usr/bin/env python3
"""
Porównanie Wydajności Frameworków Front-end - Praca Magisterska
Generuje kompletne wykresy akademickie do pracy magisterskiej
Temat: Comparison of the performance of front-end frameworks based on real-world sample applications
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set plotting style with Polish font support
plt.style.use('seaborn-v0_8')
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['legend.fontsize'] = 9
plt.rcParams['figure.titlesize'] = 14

class AnalizaWydajnosciPracaMagisterska:
    def __init__(self, results_file):
        self.results_file = results_file
        self.df = None
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Utwórz katalog results jeśli nie istnieje
        self.results_dir = 'results'
        if not os.path.exists(self.results_dir):
            os.makedirs(self.results_dir)
            logger.info(f"Utworzono katalog: {self.results_dir}")
        
    def load_data(self):
        """Wczytaj i przygotuj dane testowe"""
        logger.info(f"Wczytywanie danych z {self.results_file}")
        
        with open(self.results_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.df = pd.DataFrame(data)
        
        # Filtruj tylko udane testy
        self.df = self.df[self.df['success'] == True].copy()
        
        if self.df.empty:
            raise ValueError("Nie znaleziono udanych testów w danych")
        
        logger.info(f"Wczytano {len(self.df)} udanych wyników testów")
        return self.df
    
    def create_ranking_ogolny_frameworkow(self):
        """Wykres 1: Ogólny ranking wydajności frameworków"""
        logger.info("Tworzenie ogólnego rankingu frameworków...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Ranking Ogólny Wydajności Frameworków Front-end', fontsize=16, fontweight='bold')
        
        # 1. Średni czas wykonania - ranking
        ax1 = axes[0, 0]
        app_means = self.df.groupby('application_name')['execution_time'].mean().sort_values()
        
        colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#808080']  # Złoty, Srebrny, Brązowy, Szary
        bars = ax1.bar(range(len(app_means)), app_means.values, 
                       color=colors[:len(app_means)], alpha=0.8)
        
        ax1.set_title('Średni Czas Wykonania - Ranking Frameworków')
        ax1.set_xlabel('Framework')
        ax1.set_ylabel('Czas Wykonania (sekundy)')
        ax1.set_xticks(range(len(app_means)))
        ax1.set_xticklabels(app_means.index, rotation=45)
        
        # Dodaj etykiety z rankingiem
        for i, bar in enumerate(bars):
            height = bar.get_height()
            rank = f"{i+1}{' miejsce' if i == 0 else ' miejsce' if i == 1 else ' miejsce' if i == 2 else ' miejsce'}"
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{rank}\n{height:.3f}s', ha='center', va='bottom', fontweight='bold')
        
        # 2. Wskaźnik sukcesu testów
        ax2 = axes[0, 1]
        success_rates = self.df.groupby('application_name')['success'].mean() * 100
        success_rates = success_rates.sort_values(ascending=True)
        
        bars = ax2.barh(success_rates.index, success_rates.values, color='lightgreen', alpha=0.8)
        ax2.set_title('Wskaźnik Sukcesu Testów')
        ax2.set_xlabel('Wskaźnik Sukcesu (%)')
        ax2.set_xlim(0, 100)
        
        for bar in bars:
            width = bar.get_width()
            ax2.text(width + 1, bar.get_y() + bar.get_height()/2, f'{width:.1f}%', 
                    ha='left', va='center', fontweight='bold')
        
        # 3. Spójność wydajności (współczynnik zmienności)
        ax3 = axes[1, 0]
        cv_data = self.df.groupby('application_name')['execution_time'].agg(['mean', 'std']).round(3)
        cv_data['cv'] = (cv_data['std'] / cv_data['mean'] * 100).sort_values()
        
        bars = ax3.bar(range(len(cv_data)), cv_data['cv'].values, color='purple', alpha=0.8)
        ax3.set_title('Spójność Wydajności (Niższe = Lepsze)')
        ax3.set_xlabel('Framework')
        ax3.set_ylabel('Współczynnik Zmienności (%)')
        ax3.set_xticks(range(len(cv_data)))
        ax3.set_xticklabels(cv_data.index, rotation=45)
        
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # 4. Wskaźnik efektywności
        ax4 = axes[1, 1]
        efficiency_data = []
        labels = []
        
        for app in self.df['application_name'].unique():
            app_data = self.df[self.df['application_name'] == app]
            success_rate = app_data['success'].mean()
            avg_time = app_data['execution_time'].mean()
            efficiency = (success_rate / avg_time) * 1000
            efficiency_data.append(efficiency)
            labels.append(app)
        
        bars = ax4.bar(labels, efficiency_data, color='green', alpha=0.8)
        ax4.set_title('Wskaźnik Efektywności (Wyższe = Lepsze)')
        ax4.set_xlabel('Framework')
        ax4.set_ylabel('Wskaźnik Efektywności')
        ax4.tick_params(axis='x', rotation=45)
        
        for bar in bars:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'01_ranking_ogolny_frameworkow_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Ranking ogólny frameworków zapisany: {output_path}")
    
    def create_porownanie_csr_vs_ssr(self):
        """Wykres 2: Szczegółowe porównanie CSR vs SSR"""
        logger.info("Tworzenie porównania CSR vs SSR...")
        
        csr_frameworks = ['React CSR', 'Angular CSR']
        ssr_frameworks = ['Next.js SSR', 'Angular SSR']
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Porównanie Wydajności CSR vs SSR', fontsize=16, fontweight='bold')
        
        # 1. Średnia wydajność CSR vs SSR
        ax1 = axes[0, 0]
        csr_data = self.df[self.df['application_name'].isin(csr_frameworks)]
        ssr_data = self.df[self.df['application_name'].isin(ssr_frameworks)]
        
        csr_mean = csr_data['execution_time'].mean()
        ssr_mean = ssr_data['execution_time'].mean()
        
        bars = ax1.bar(['CSR', 'SSR'], [csr_mean, ssr_mean], 
                       color=['skyblue', 'lightcoral'], alpha=0.8)
        ax1.set_title('Średnia Wydajność: CSR vs SSR')
        ax1.set_ylabel('Średni Czas Wykonania (sekundy)')
        
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{height:.3f}s', ha='center', va='bottom', fontweight='bold')
        
        # 2. Rozkład wydajności
        ax2 = axes[0, 1]
        ax2.hist(csr_data['execution_time'], alpha=0.7, label='CSR', bins=20, color='skyblue', density=True)
        ax2.hist(ssr_data['execution_time'], alpha=0.7, label='SSR', bins=20, color='lightcoral', density=True)
        ax2.set_xlabel('Czas Wykonania (sekundy)')
        ax2.set_ylabel('Gęstość')
        ax2.set_title('Rozkład Wydajności: CSR vs SSR')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Wydajność według typu testu
        ax3 = axes[1, 0]
        typy_testow = ['DOM', 'CPU', 'Memory', 'Network', 'Animation']
        csr_by_type = []
        ssr_by_type = []
        
        for typ in typy_testow:
            csr_typ = csr_data[csr_data['test_name'].str.contains(typ, case=False)]['execution_time'].mean()
            ssr_typ = ssr_data[ssr_data['test_name'].str.contains(typ, case=False)]['execution_time'].mean()
            csr_by_type.append(csr_typ if not pd.isna(csr_typ) else 0)
            ssr_by_type.append(ssr_typ if not pd.isna(ssr_typ) else 0)
        
        x = np.arange(len(typy_testow))
        width = 0.35
        
        ax3.bar(x - width/2, csr_by_type, width, label='CSR', color='skyblue', alpha=0.8)
        ax3.bar(x + width/2, ssr_by_type, width, label='SSR', color='lightcoral', alpha=0.8)
        ax3.set_xlabel('Typ Testu')
        ax3.set_ylabel('Średni Czas Wykonania (sekundy)')
        ax3.set_title('Wydajność Według Typu Testu')
        ax3.set_xticks(x)
        ax3.set_xticklabels(typy_testow, rotation=45)
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 4. Poprawa wydajności z SSR
        ax4 = axes[1, 1]
        improvement_data = []
        labels = []
        
        for typ in typy_testow:
            csr_typ = csr_data[csr_data['test_name'].str.contains(typ, case=False)]['execution_time'].mean()
            ssr_typ = ssr_data[ssr_data['test_name'].str.contains(typ, case=False)]['execution_time'].mean()
            
            if not pd.isna(csr_typ) and not pd.isna(ssr_typ) and csr_typ > 0:
                improvement = ((csr_typ - ssr_typ) / csr_typ) * 100
                improvement_data.append(improvement)
                labels.append(typ)
        
        if improvement_data:
            bars = ax4.bar(labels, improvement_data, color='green', alpha=0.8)
            ax4.set_ylabel('Poprawa Wydajności (%)')
            ax4.set_title('Poprawa Wydajności SSR vs CSR')
            ax4.tick_params(axis='x', rotation=45)
            ax4.axhline(y=0, color='black', linestyle='-', alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                        f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'02_porownanie_csr_vs_ssr_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Porównanie CSR vs SSR zapisane: {output_path}")
    
    def create_porownanie_angular_vs_react(self):
        """Wykres 3: Szczegółowe porównanie Angular vs React"""
        logger.info("Tworzenie porównania Angular vs React...")
        
        angular_data = self.df[self.df['application_name'].str.contains('Angular', case=False)]
        react_data = self.df[self.df['application_name'].str.contains('React', case=False)]
        
        if angular_data.empty or react_data.empty:
            logger.warning("Brak danych Angular lub React do porównania")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Porównanie Wydajności Angular vs React', fontsize=16, fontweight='bold')
        
        # 1. Bezpośrednie porównanie czasów wykonania
        ax1 = axes[0, 0]
        all_means = pd.concat([
            angular_data.groupby('application_name')['execution_time'].mean(),
            react_data.groupby('application_name')['execution_time'].mean()
        ]).sort_values()
        
        colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#808080']
        bars = ax1.bar(range(len(all_means)), all_means.values, 
                       color=colors[:len(all_means)], alpha=0.8)
        
        ax1.set_title('Porównanie Czasu Wykonania - Angular vs React')
        ax1.set_xlabel('Framework')
        ax1.set_ylabel('Średni Czas (sekundy)')
        ax1.set_xticks(range(len(all_means)))
        ax1.set_xticklabels(all_means.index, rotation=45)
        
        for i, bar in enumerate(bars):
            height = bar.get_height()
            rank = f"{i+1}{' miejsce' if i == 0 else ' miejsce' if i == 1 else ' miejsce' if i == 2 else ' miejsce'}"
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{rank}\n{height:.3f}s', ha='center', va='bottom', fontweight='bold')
        
        # 2. Porównanie według kategorii testów
        ax2 = axes[0, 1]
        kategorie = ['DOM', 'CPU', 'Memory', 'Network', 'Animation']
        angular_by_cat = []
        react_by_cat = []
        
        for kat in kategorie:
            angular_kat = angular_data[angular_data['test_name'].str.contains(kat, case=False)]['execution_time'].mean()
            react_kat = react_data[react_data['test_name'].str.contains(kat, case=False)]['execution_time'].mean()
            angular_by_cat.append(angular_kat if not pd.isna(angular_kat) else 0)
            react_by_cat.append(react_kat if not pd.isna(react_kat) else 0)
        
        x = np.arange(len(kategorie))
        width = 0.35
        
        ax2.bar(x - width/2, angular_by_cat, width, label='Angular', color='red', alpha=0.8)
        ax2.bar(x + width/2, react_by_cat, width, label='React', color='blue', alpha=0.8)
        ax2.set_xlabel('Kategoria Testu')
        ax2.set_ylabel('Średni Czas (sekundy)')
        ax2.set_title('Wydajność Według Kategorii - Angular vs React')
        ax2.set_xticks(x)
        ax2.set_xticklabels(kategorie, rotation=45)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Analiza stabilności
        ax3 = axes[1, 0]
        stability_data = []
        labels = []
        
        for app in ['Angular CSR', 'Angular SSR', 'React CSR', 'Next.js SSR']:
            app_data = self.df[self.df['application_name'] == app]
            if not app_data.empty:
                cv = (app_data['execution_time'].std() / app_data['execution_time'].mean()) * 100
                stability_data.append(cv)
                labels.append(app)
        
        bars = ax3.bar(labels, stability_data, color='orange', alpha=0.8)
        ax3.set_title('Analiza Stabilności (Niższe = Lepsze)')
        ax3.set_xlabel('Framework')
        ax3.set_ylabel('Współczynnik Zmienności (%)')
        ax3.tick_params(axis='x', rotation=45)
        
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # 4. Heatmapa porównania
        ax4 = axes[1, 1]
        comparison_data = self.df[self.df['application_name'].isin(['Angular CSR', 'Angular SSR', 'React CSR', 'Next.js SSR'])]
        if not comparison_data.empty:
            pivot_data = comparison_data.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
            sns.heatmap(pivot_data, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax4, 
                        cbar_kws={'label': 'Czas Wykonania (sekundy)'})
            ax4.set_title('Heatmapa Porównania Angular vs React')
            ax4.set_xlabel('Nazwa Testu')
            ax4.set_ylabel('Framework')
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'03_porownanie_angular_vs_react_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Porównanie Angular vs React zapisane: {output_path}")
    
    def create_analiza_kategorii_testow(self):
        """Wykres 4: Analiza wydajności w kategoriach testów"""
        logger.info("Tworzenie analizy kategorii testów...")
        
        kategorie_testow = {
            'Operacje DOM': ['Add Simple Elements', 'Remove Simple Elements', 'Add Complex Elements', 
                           'Remove Complex Elements', 'Add Deep Nested Elements', 'Remove Deep Nested Elements',
                           'Add Dynamic Styled Elements', 'Remove Dynamic Styled Elements'],
            'Intensywne Obliczenia CPU': ['Array Operations', 'Mathematical Calculations', 'String Operations', 
                                        'Recursion Test', 'Promise Performance'],
            'Testy Pamięci': ['Memory Usage Check', 'Object Creation', 'Memory Leak Test'],
            'Testy Sieciowe': ['API Calls', 'Data Processing', 'Network Latency', 'Data Compression'],
            'Testy Animacji': ['CSS Animations', 'JavaScript Animations'],
            'Testy Przechowywania': ['LocalStorage', 'SessionStorage', 'IndexedDB'],
            'Zaawansowane Funkcje': ['Web Worker', 'Canvas Rendering', 'WebGL', 'Virtual Scrolling', 'Image Processing']
        }
        
        fig, axes = plt.subplots(3, 3, figsize=(20, 16))
        fig.suptitle('Analiza Wydajności w Kategoriach Testów', fontsize=16, fontweight='bold')
        
        axes = axes.flatten()
        
        for i, (kategoria, testy) in enumerate(kategorie_testow.items()):
            if i >= len(axes):
                break
                
            ax = axes[i]
            dane_kategorii = self.df[self.df['test_name'].isin(testy)]
            
            if not dane_kategorii.empty:
                kategoria_means = dane_kategorii.groupby('application_name')['execution_time'].mean().sort_values()
                
                colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#808080']
                bars = ax.bar(range(len(kategoria_means)), kategoria_means.values, 
                             color=colors[:len(kategoria_means)], alpha=0.8)
                
                ax.set_title(f'{kategoria} - Ranking')
                ax.set_xlabel('Framework')
                ax.set_ylabel('Średni Czas (sekundy)')
                ax.set_xticks(range(len(kategoria_means)))
                ax.set_xticklabels(kategoria_means.index, rotation=45)
                
                for j, bar in enumerate(bars):
                    height = bar.get_height()
                    rank = f"{j+1}{' miejsce' if j == 0 else ' miejsce' if j == 1 else ' miejsce' if j == 2 else ' miejsce'}"
                    ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                           f'{rank}\n{height:.3f}s', ha='center', va='bottom', fontweight='bold', fontsize=8)
            else:
                ax.text(0.5, 0.5, f'Brak danych dla {kategoria}', ha='center', va='center', 
                       transform=ax.transAxes, fontsize=12)
                ax.set_title(f'{kategoria}')
        
        for i in range(len(kategorie_testow), len(axes)):
            fig.delaxes(axes[i])
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'04_analiza_kategorii_testow_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Analiza kategorii testów zapisana: {output_path}")
    
    def create_heatmap_ranking_kompletny(self):
        """Wykres 5: Kompletna heatmapa rankingu"""
        logger.info("Tworzenie kompletnej heatmapy rankingu...")
        
        pivot_data = self.df.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
        ranking_data = pivot_data.rank(axis=1, method='min')
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 10))
        fig.suptitle('Kompletny Ranking Wydajności - Wszystkie Testy', fontsize=16, fontweight='bold')
        
        # 1. Heatmapa czasów wykonania
        sns.heatmap(pivot_data, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax1, 
                    cbar_kws={'label': 'Czas Wykonania (sekundy)'})
        ax1.set_title('Czasy Wykonania - Wszystkie Testy')
        ax1.set_xlabel('Nazwa Testu')
        ax1.set_ylabel('Framework')
        
        # 2. Heatmapa rankingu (1 = najlepszy, 4 = najgorszy)
        sns.heatmap(ranking_data, annot=True, fmt='.0f', cmap='RdYlGn_r', ax=ax2, 
                    cbar_kws={'label': 'Miejsce w Rankingu (1 = Najlepszy)'})
        ax2.set_title('Ranking Wydajności (1 = Najlepszy)')
        ax2.set_xlabel('Nazwa Testu')
        ax2.set_ylabel('Framework')
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'05_heatmap_ranking_kompletny_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Kompletna heatmapa rankingu zapisana: {output_path}")
    
    def create_analiza_statystyczna(self):
        """Wykres 6: Zaawansowana analiza statystyczna"""
        logger.info("Tworzenie zaawansowanej analizy statystycznej...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Zaawansowana Analiza Statystyczna Wydajności', fontsize=16, fontweight='bold')
        
        # 1. Rozkład wydajności
        ax1 = axes[0, 0]
        for app in self.df['application_name'].unique():
            app_data = self.df[self.df['application_name'] == app]['execution_time']
            ax1.hist(app_data, alpha=0.6, label=app, bins=15, density=True)
        
        ax1.set_title('Rozkład Wydajności Frameworków')
        ax1.set_xlabel('Czas Wykonania (sekundy)')
        ax1.set_ylabel('Gęstość')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Box plot porównanie
        ax2 = axes[0, 1]
        self.df.boxplot(column='execution_time', by='application_name', ax=ax2)
        ax2.set_title('Porównanie Rozkładów Wydajności')
        ax2.set_xlabel('Framework')
        ax2.set_ylabel('Czas Wykonania (sekundy)')
        ax2.tick_params(axis='x', rotation=45)
        
        # 3. Analiza outlierów
        ax3 = axes[1, 0]
        outlier_data = []
        labels = []
        
        for app in self.df['application_name'].unique():
            app_data = self.df[self.df['application_name'] == app]['execution_time']
            Q1 = app_data.quantile(0.25)
            Q3 = app_data.quantile(0.75)
            IQR = Q3 - Q1
            outliers = app_data[(app_data < Q1 - 1.5 * IQR) | (app_data > Q3 + 1.5 * IQR)]
            outlier_percentage = (len(outliers) / len(app_data)) * 100
            outlier_data.append(outlier_percentage)
            labels.append(app)
        
        bars = ax3.bar(labels, outlier_data, color='red', alpha=0.8)
        ax3.set_title('Analiza Outlierów')
        ax3.set_xlabel('Framework')
        ax3.set_ylabel('Procent Outlierów (%)')
        ax3.tick_params(axis='x', rotation=45)
        
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # 4. Trendy wydajności
        ax4 = axes[1, 1]
        for app in self.df['application_name'].unique():
            app_data = self.df[self.df['application_name'] == app]
            ax4.plot(range(len(app_data)), app_data['execution_time'].values, 
                    marker='o', label=app, linewidth=2, markersize=4)
        
        ax4.set_title('Trendy Wydajności w Czasie')
        ax4.set_xlabel('Indeks Testu')
        ax4.set_ylabel('Czas Wykonania (sekundy)')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'06_analiza_statystyczna_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Zaawansowana analiza statystyczna zapisana: {output_path}")
    
    def create_analiza_szczegolowa_testow(self):
        """Wykres 7: Szczegółowa analiza każdego testu"""
        logger.info("Tworzenie szczegółowej analizy każdego testu...")
        
        # Pobierz wszystkie unikalne testy
        wszystkie_testy = self.df['test_name'].unique()
        
        # Oblicz liczbę wykresów potrzebnych
        liczba_testow = len(wszystkie_testy)
        liczba_kolumn = 3
        liczba_wierszy = (liczba_testow + liczba_kolumn - 1) // liczba_kolumn
        
        fig, axes = plt.subplots(liczba_wierszy, liczba_kolumn, figsize=(20, 5 * liczba_wierszy))
        fig.suptitle('Szczegółowa Analiza Każdego Testu Wydajności', fontsize=16, fontweight='bold')
        
        if liczba_wierszy == 1:
            axes = axes.reshape(1, -1)
        elif liczba_kolumn == 1:
            axes = axes.reshape(-1, 1)
        
        for i, test_name in enumerate(wszystkie_testy):
            wiersz = i // liczba_kolumn
            kolumna = i % liczba_kolumn
            
            if liczba_wierszy == 1:
                ax = axes[kolumna]
            elif liczba_kolumn == 1:
                ax = axes[wiersz]
            else:
                ax = axes[wiersz, kolumna]
            
            # Dane dla konkretnego testu
            test_data = self.df[self.df['test_name'] == test_name]
            
            if not test_data.empty:
                # Średnie czasy dla każdej aplikacji
                app_means = test_data.groupby('application_name')['execution_time'].mean().sort_values()
                
                colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#808080']
                bars = ax.bar(range(len(app_means)), app_means.values, 
                             color=colors[:len(app_means)], alpha=0.8)
                
                ax.set_title(f'{test_name}', fontsize=10)
                ax.set_xlabel('Framework')
                ax.set_ylabel('Czas (sekundy)')
                ax.set_xticks(range(len(app_means)))
                ax.set_xticklabels(app_means.index, rotation=45, fontsize=8)
                
                # Dodaj etykiety z rankingiem
                for j, bar in enumerate(bars):
                    height = bar.get_height()
                    rank = f"{j+1}{' miejsce' if j == 0 else ' miejsce' if j == 1 else ' miejsce' if j == 2 else ' miejsce'}"
                    ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                           f'{rank}\n{height:.3f}s', ha='center', va='bottom', fontweight='bold', fontsize=8)
            else:
                ax.text(0.5, 0.5, f'Brak danych dla {test_name}', ha='center', va='center', 
                       transform=ax.transAxes, fontsize=10)
                ax.set_title(f'{test_name}', fontsize=10)
        
        # Ukryj puste wykresy
        for i in range(liczba_testow, liczba_wierszy * liczba_kolumn):
            wiersz = i // liczba_kolumn
            kolumna = i % liczba_kolumn
            
            if liczba_wierszy == 1:
                fig.delaxes(axes[kolumna])
            elif liczba_kolumn == 1:
                fig.delaxes(axes[wiersz])
            else:
                fig.delaxes(axes[wiersz, kolumna])
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'07_analiza_szczegolowa_testow_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Szczegółowa analiza testów zapisana: {output_path}")
    
    def create_porownanie_csr_ssr_szczegolowe(self):
        """Wykres 8: Szczegółowe porównanie CSR vs SSR dla każdego testu"""
        logger.info("Tworzenie szczegółowego porównania CSR vs SSR...")
        
        csr_frameworks = ['React CSR', 'Angular CSR']
        ssr_frameworks = ['Next.js SSR', 'Angular SSR']
        
        # Pobierz wszystkie unikalne testy
        wszystkie_testy = self.df['test_name'].unique()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Szczegółowe Porównanie CSR vs SSR - Analiza Każdego Testu', fontsize=16, fontweight='bold')
        
        # 1. Średnia wydajność CSR vs SSR dla każdego testu
        ax1 = axes[0, 0]
        csr_data = self.df[self.df['application_name'].isin(csr_frameworks)]
        ssr_data = self.df[self.df['application_name'].isin(ssr_frameworks)]
        
        test_names = []
        csr_means = []
        ssr_means = []
        
        for test_name in wszystkie_testy:
            csr_test = csr_data[csr_data['test_name'] == test_name]['execution_time'].mean()
            ssr_test = ssr_data[ssr_data['test_name'] == test_name]['execution_time'].mean()
            
            if not pd.isna(csr_test) and not pd.isna(ssr_test):
                test_names.append(test_name)
                csr_means.append(csr_test)
                ssr_means.append(ssr_test)
        
        x = np.arange(len(test_names))
        width = 0.35
        
        bars1 = ax1.bar(x - width/2, csr_means, width, label='CSR', color='skyblue', alpha=0.8)
        bars2 = ax1.bar(x + width/2, ssr_means, width, label='SSR', color='lightcoral', alpha=0.8)
        
        ax1.set_title('Średnia Wydajność CSR vs SSR dla Każdego Testu')
        ax1.set_xlabel('Nazwa Testu')
        ax1.set_ylabel('Czas Wykonania (sekundy)')
        ax1.set_xticks(x)
        ax1.set_xticklabels(test_names, rotation=45, ha='right')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Procentowa poprawa wydajności SSR vs CSR
        ax2 = axes[0, 1]
        improvement_data = []
        improvement_labels = []
        
        for i, test_name in enumerate(test_names):
            if csr_means[i] > 0:
                improvement = ((csr_means[i] - ssr_means[i]) / csr_means[i]) * 100
                improvement_data.append(improvement)
                improvement_labels.append(test_name)
        
        bars = ax2.bar(improvement_labels, improvement_data, 
                       color=['green' if x > 0 else 'red' for x in improvement_data], alpha=0.8)
        ax2.set_title('Poprawa Wydajności SSR vs CSR (%)')
        ax2.set_xlabel('Nazwa Testu')
        ax2.set_ylabel('Poprawa Wydajności (%)')
        ax2.tick_params(axis='x', rotation=45, ha='right')
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax2.grid(True, alpha=0.3)
        
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + (1 if height > 0 else -1),
                    f'{height:.1f}%', ha='center', va='bottom' if height > 0 else 'top', fontweight='bold')
        
        # 3. Rozkład wydajności CSR vs SSR
        ax3 = axes[1, 0]
        csr_times = csr_data['execution_time'].values
        ssr_times = ssr_data['execution_time'].values
        
        ax3.hist(csr_times, alpha=0.7, label='CSR', bins=20, color='skyblue', density=True)
        ax3.hist(ssr_times, alpha=0.7, label='SSR', bins=20, color='lightcoral', density=True)
        ax3.set_xlabel('Czas Wykonania (sekundy)')
        ax3.set_ylabel('Gęstość')
        ax3.set_title('Rozkład Wydajności CSR vs SSR')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 4. Statystyki CSR vs SSR
        ax4 = axes[1, 1]
        stats_data = {
            'Średni czas CSR': [csr_data['execution_time'].mean()],
            'Średni czas SSR': [ssr_data['execution_time'].mean()],
            'Min czas CSR': [csr_data['execution_time'].min()],
            'Min czas SSR': [ssr_data['execution_time'].min()],
            'Max czas CSR': [csr_data['execution_time'].max()],
            'Max czas SSR': [ssr_data['execution_time'].max()],
            'Std CSR': [csr_data['execution_time'].std()],
            'Std SSR': [ssr_data['execution_time'].std()]
        }
        
        stats_df = pd.DataFrame(stats_data)
        stats_df.plot(kind='bar', ax=ax4, color=['skyblue', 'lightcoral'] * 4)
        ax4.set_title('Statystyki CSR vs SSR')
        ax4.set_xlabel('Metryka')
        ax4.set_ylabel('Wartość')
        ax4.tick_params(axis='x', rotation=45)
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'08_porownanie_csr_ssr_szczegolowe_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Szczegółowe porównanie CSR vs SSR zapisane: {output_path}")
    
    def create_analiza_angular_react_szczegolowa(self):
        """Wykres 9: Szczegółowa analiza Angular vs React"""
        logger.info("Tworzenie szczegółowej analizy Angular vs React...")
        
        angular_data = self.df[self.df['application_name'].str.contains('Angular', case=False)]
        react_data = self.df[self.df['application_name'].str.contains('React', case=False)]
        
        if angular_data.empty or react_data.empty:
            logger.warning("Brak danych Angular lub React do szczegółowej analizy")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Szczegółowa Analiza Angular vs React', fontsize=16, fontweight='bold')
        
        # 1. Porównanie wydajności dla każdego testu
        ax1 = axes[0, 0]
        wszystkie_testy = self.df['test_name'].unique()
        
        angular_means = []
        react_means = []
        test_labels = []
        
        for test_name in wszystkie_testy:
            angular_test = angular_data[angular_data['test_name'] == test_name]['execution_time'].mean()
            react_test = react_data[react_data['test_name'] == test_name]['execution_time'].mean()
            
            if not pd.isna(angular_test) and not pd.isna(react_test):
                angular_means.append(angular_test)
                react_means.append(react_test)
                test_labels.append(test_name)
        
        x = np.arange(len(test_labels))
        width = 0.35
        
        bars1 = ax1.bar(x - width/2, angular_means, width, label='Angular', color='red', alpha=0.8)
        bars2 = ax1.bar(x + width/2, react_means, width, label='React', color='blue', alpha=0.8)
        
        ax1.set_title('Porównanie Wydajności Angular vs React dla Każdego Testu')
        ax1.set_xlabel('Nazwa Testu')
        ax1.set_ylabel('Czas Wykonania (sekundy)')
        ax1.set_xticks(x)
        ax1.set_xticklabels(test_labels, rotation=45, ha='right')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Procentowa różnica wydajności React vs Angular
        ax2 = axes[0, 1]
        difference_data = []
        difference_labels = []
        
        for i, test_name in enumerate(test_labels):
            if angular_means[i] > 0:
                difference = ((angular_means[i] - react_means[i]) / angular_means[i]) * 100
                difference_data.append(difference)
                difference_labels.append(test_name)
        
        bars = ax2.bar(difference_labels, difference_data, 
                       color=['green' if x > 0 else 'red' for x in difference_data], alpha=0.8)
        ax2.set_title('Różnica Wydajności React vs Angular (%)')
        ax2.set_xlabel('Nazwa Testu')
        ax2.set_ylabel('Różnica Wydajności (%)')
        ax2.tick_params(axis='x', rotation=45, ha='right')
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax2.grid(True, alpha=0.3)
        
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + (1 if height > 0 else -1),
                    f'{height:.1f}%', ha='center', va='bottom' if height > 0 else 'top', fontweight='bold')
        
        # 3. Analiza stabilności Angular vs React
        ax3 = axes[1, 0]
        stability_data = []
        stability_labels = []
        
        for app in ['Angular CSR', 'Angular SSR', 'React CSR', 'Next.js SSR']:
            app_data = self.df[self.df['application_name'] == app]
            if not app_data.empty:
                cv = (app_data['execution_time'].std() / app_data['execution_time'].mean()) * 100
                stability_data.append(cv)
                stability_labels.append(app)
        
        bars = ax3.bar(stability_labels, stability_data, color='orange', alpha=0.8)
        ax3.set_title('Analiza Stabilności (Niższe = Lepsze)')
        ax3.set_xlabel('Framework')
        ax3.set_ylabel('Współczynnik Zmienności (%)')
        ax3.tick_params(axis='x', rotation=45)
        ax3.grid(True, alpha=0.3)
        
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # 4. Rozkład wydajności Angular vs React
        ax4 = axes[1, 1]
        ax4.hist(angular_data['execution_time'], alpha=0.7, label='Angular', bins=20, color='red', density=True)
        ax4.hist(react_data['execution_time'], alpha=0.7, label='React', bins=20, color='blue', density=True)
        ax4.set_xlabel('Czas Wykonania (sekundy)')
        ax4.set_ylabel('Gęstość')
        ax4.set_title('Rozkład Wydajności Angular vs React')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'09_analiza_angular_react_szczegolowa_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Szczegółowa analiza Angular vs React zapisana: {output_path}")
    
    def create_analiza_kategorii_operacji(self):
        """Wykres 10: Analiza wydajności według kategorii operacji"""
        logger.info("Tworzenie analizy kategorii operacji...")
        
        kategorie_operacji = {
            'Operacje DOM': ['Add Simple Elements', 'Remove Simple Elements', 'Add Complex Elements', 
                           'Remove Complex Elements', 'Add Deep Nested Elements', 'Remove Deep Nested Elements',
                           'Add Dynamic Styled Elements', 'Remove Dynamic Styled Elements'],
            'Operacje CPU': ['Array Operations', 'Mathematical Calculations', 'String Operations', 
                           'Recursion Test', 'Promise Performance'],
            'Operacje Pamięci': ['Memory Usage Check', 'Object Creation', 'Memory Leak Test'],
            'Operacje Sieciowe': ['API Calls', 'Data Processing', 'Network Latency', 'Data Compression'],
            'Operacje Animacji': ['CSS Animations', 'JavaScript Animations'],
            'Operacje Przechowywania': ['LocalStorage', 'SessionStorage', 'IndexedDB'],
            'Operacje Zaawansowane': ['Web Worker', 'Canvas Rendering', 'WebGL', 'Virtual Scrolling', 'Image Processing']
        }
        
        fig, axes = plt.subplots(3, 3, figsize=(20, 16))
        fig.suptitle('Analiza Wydajności Według Kategorii Operacji', fontsize=16, fontweight='bold')
        
        axes = axes.flatten()
        
        for i, (kategoria, operacje) in enumerate(kategorie_operacji.items()):
            if i >= len(axes):
                break
                
            ax = axes[i]
            dane_kategorii = self.df[self.df['test_name'].isin(operacje)]
            
            if not dane_kategorii.empty:
                kategoria_means = dane_kategorii.groupby('application_name')['execution_time'].mean().sort_values()
                
                colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#808080']
                bars = ax.bar(range(len(kategoria_means)), kategoria_means.values, 
                             color=colors[:len(kategoria_means)], alpha=0.8)
                
                ax.set_title(f'{kategoria} - Ranking', fontsize=12)
                ax.set_xlabel('Framework')
                ax.set_ylabel('Średni Czas (sekundy)')
                ax.set_xticks(range(len(kategoria_means)))
                ax.set_xticklabels(kategoria_means.index, rotation=45, fontsize=9)
                
                for j, bar in enumerate(bars):
                    height = bar.get_height()
                    rank = f"{j+1}{' miejsce' if j == 0 else ' miejsce' if j == 1 else ' miejsce' if j == 2 else ' miejsce'}"
                    ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                           f'{rank}\n{height:.3f}s', ha='center', va='bottom', fontweight='bold', fontsize=8)
            else:
                ax.text(0.5, 0.5, f'Brak danych dla {kategoria}', ha='center', va='center', 
                       transform=ax.transAxes, fontsize=12)
                ax.set_title(f'{kategoria}', fontsize=12)
        
        for i in range(len(kategorie_operacji), len(axes)):
            fig.delaxes(axes[i])
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'10_analiza_kategorii_operacji_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Analiza kategorii operacji zapisana: {output_path}")
    
    def create_heatmap_ranking_detailed(self):
        """Wykres 11: Szczegółowa heatmapa rankingu z polskimi etykietami"""
        logger.info("Tworzenie szczegółowej heatmapy rankingu...")
        
        # Przygotuj dane
        pivot_data = self.df.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
        ranking_data = pivot_data.rank(axis=1, method='min')
        
        # Polskie nazwy testów
        polskie_nazwy = {
            'Add Simple Elements': 'Dodawanie Prostych Elementów',
            'Remove Simple Elements': 'Usuwanie Prostych Elementów',
            'Add Complex Elements': 'Dodawanie Złożonych Elementów',
            'Remove Complex Elements': 'Usuwanie Złożonych Elementów',
            'Add Deep Nested Elements': 'Dodawanie Głęboko Zagnieżdżonych Elementów',
            'Remove Deep Nested Elements': 'Usuwanie Głęboko Zagnieżdżonych Elementów',
            'Add Dynamic Styled Elements': 'Dodawanie Dynamicznych Elementów',
            'Remove Dynamic Styled Elements': 'Usuwanie Dynamicznych Elementów',
            'Array Operations': 'Operacje na Tablicach',
            'Mathematical Calculations': 'Obliczenia Matematyczne',
            'String Operations': 'Operacje na Ciągach',
            'Recursion Test': 'Test Rekurencji',
            'Promise Performance': 'Wydajność Promise',
            'Memory Usage Check': 'Sprawdzenie Użycia Pamięci',
            'Object Creation': 'Tworzenie Obiektów',
            'Memory Leak Test': 'Test Wycieku Pamięci',
            'API Calls': 'Wywołania API',
            'Data Processing': 'Przetwarzanie Danych',
            'Network Latency': 'Opóźnienie Sieciowe',
            'Data Compression': 'Kompresja Danych',
            'CSS Animations': 'Animacje CSS',
            'JavaScript Animations': 'Animacje JavaScript',
            'LocalStorage': 'Lokalne Przechowywanie',
            'SessionStorage': 'Przechowywanie Sesji',
            'IndexedDB': 'Baza Danych Indeksowana',
            'Web Worker': 'Web Worker',
            'Canvas Rendering': 'Renderowanie Canvas',
            'WebGL': 'WebGL',
            'Virtual Scrolling': 'Wirtualne Przewijanie',
            'Image Processing': 'Przetwarzanie Obrazów'
        }
        
        # Zmień nazwy kolumn na polskie
        pivot_data.columns = [polskie_nazwy.get(col, col) for col in pivot_data.columns]
        ranking_data.columns = [polskie_nazwy.get(col, col) for col in ranking_data.columns]
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(24, 10))
        fig.suptitle('Szczegółowy Ranking Wydajności - Wszystkie Operacje', fontsize=16, fontweight='bold')
        
        # 1. Heatmapa czasów wykonania
        sns.heatmap(pivot_data, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax1, 
                    cbar_kws={'label': 'Czas Wykonania (sekundy)'})
        ax1.set_title('Czasy Wykonania - Wszystkie Operacje')
        ax1.set_xlabel('Nazwa Operacji')
        ax1.set_ylabel('Framework')
        
        # 2. Heatmapa rankingu (1 = najlepszy, 4 = najgorszy)
        sns.heatmap(ranking_data, annot=True, fmt='.0f', cmap='RdYlGn_r', ax=ax2, 
                    cbar_kws={'label': 'Miejsce w Rankingu (1 = Najlepszy)'})
        ax2.set_title('Ranking Wydajności (1 = Najlepszy)')
        ax2.set_xlabel('Nazwa Operacji')
        ax2.set_ylabel('Framework')
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'11_heatmap_ranking_detailed_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Szczegółowa heatmapa rankingu zapisana: {output_path}")
    
    def create_analiza_statystyczna_zaawansowana(self):
        """Wykres 12: Zaawansowana analiza statystyczna z polskimi etykietami"""
        logger.info("Tworzenie zaawansowanej analizy statystycznej...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Zaawansowana Analiza Statystyczna Wydajności', fontsize=16, fontweight='bold')
        
        # 1. Rozkład wydajności z polskimi legendami
        ax1 = axes[0, 0]
        for app in self.df['application_name'].unique():
            app_data = self.df[self.df['application_name'] == app]['execution_time']
            ax1.hist(app_data, alpha=0.6, label=app, bins=15, density=True)
        
        ax1.set_title('Rozkład Wydajności Frameworków')
        ax1.set_xlabel('Czas Wykonania (sekundy)')
        ax1.set_ylabel('Gęstość')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Box plot porównanie z polskimi etykietami
        ax2 = axes[0, 1]
        self.df.boxplot(column='execution_time', by='application_name', ax=ax2)
        ax2.set_title('Porównanie Rozkładów Wydajności')
        ax2.set_xlabel('Framework')
        ax2.set_ylabel('Czas Wykonania (sekundy)')
        ax2.tick_params(axis='x', rotation=45)
        
        # 3. Analiza outlierów z polskimi etykietami
        ax3 = axes[1, 0]
        outlier_data = []
        labels = []
        
        for app in self.df['application_name'].unique():
            app_data = self.df[self.df['application_name'] == app]['execution_time']
            Q1 = app_data.quantile(0.25)
            Q3 = app_data.quantile(0.75)
            IQR = Q3 - Q1
            outliers = app_data[(app_data < Q1 - 1.5 * IQR) | (app_data > Q3 + 1.5 * IQR)]
            outlier_percentage = (len(outliers) / len(app_data)) * 100
            outlier_data.append(outlier_percentage)
            labels.append(app)
        
        bars = ax3.bar(labels, outlier_data, color='red', alpha=0.8)
        ax3.set_title('Analiza Wartości Odstających')
        ax3.set_xlabel('Framework')
        ax3.set_ylabel('Procent Wartości Odstających (%)')
        ax3.tick_params(axis='x', rotation=45)
        
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # 4. Trendy wydajności z polskimi etykietami
        ax4 = axes[1, 1]
        for app in self.df['application_name'].unique():
            app_data = self.df[self.df['application_name'] == app]
            ax4.plot(range(len(app_data)), app_data['execution_time'].values, 
                    marker='o', label=app, linewidth=2, markersize=4)
        
        ax4.set_title('Trendy Wydajności w Czasie')
        ax4.set_xlabel('Indeks Testu')
        ax4.set_ylabel('Czas Wykonania (sekundy)')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'12_analiza_statystyczna_zaawansowana_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Zaawansowana analiza statystyczna zapisana: {output_path}")
    
    def create_analiza_wydajnosci_operacji_dom(self):
        """Wykres 13: Szczegółowa analiza operacji DOM"""
        logger.info("Tworzenie szczegółowej analizy operacji DOM...")
        
        operacje_dom = [
            'Add Simple Elements', 'Remove Simple Elements', 
            'Add Complex Elements', 'Remove Complex Elements',
            'Add Deep Nested Elements', 'Remove Deep Nested Elements',
            'Add Dynamic Styled Elements', 'Remove Dynamic Styled Elements'
        ]
        
        dom_data = self.df[self.df['test_name'].isin(operacje_dom)]
        
        if dom_data.empty:
            logger.warning("Brak danych operacji DOM do analizy")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Szczegółowa Analiza Wydajności Operacji DOM', fontsize=16, fontweight='bold')
        
        # 1. Porównanie operacji dodawania vs usuwania
        ax1 = axes[0, 0]
        add_operations = dom_data[dom_data['test_name'].str.contains('Add')]
        remove_operations = dom_data[dom_data['test_name'].str.contains('Remove')]
        
        add_means = add_operations.groupby('application_name')['execution_time'].mean()
        remove_means = remove_operations.groupby('application_name')['execution_time'].mean()
        
        x = np.arange(len(add_means))
        width = 0.35
        
        bars1 = ax1.bar(x - width/2, add_means.values, width, label='Operacje Dodawania', color='green', alpha=0.8)
        bars2 = ax1.bar(x + width/2, remove_means.values, width, label='Operacje Usuwania', color='red', alpha=0.8)
        
        ax1.set_title('Porównanie Operacji Dodawania vs Usuwania')
        ax1.set_xlabel('Framework')
        ax1.set_ylabel('Czas Wykonania (sekundy)')
        ax1.set_xticks(x)
        ax1.set_xticklabels(add_means.index, rotation=45)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Ranking operacji DOM
        ax2 = axes[0, 1]
        dom_means = dom_data.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
        dom_means = dom_means.mean(axis=1).sort_values()
        
        colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#808080']
        bars = ax2.bar(range(len(dom_means)), dom_means.values, 
                       color=colors[:len(dom_means)], alpha=0.8)
        
        ax2.set_title('Ranking Wydajności Operacji DOM')
        ax2.set_xlabel('Framework')
        ax2.set_ylabel('Średni Czas Operacji DOM (sekundy)')
        ax2.set_xticks(range(len(dom_means)))
        ax2.set_xticklabels(dom_means.index, rotation=45)
        
        for i, bar in enumerate(bars):
            height = bar.get_height()
            rank = f"{i+1}{' miejsce' if i == 0 else ' miejsce' if i == 1 else ' miejsce' if i == 2 else ' miejsce'}"
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{rank}\n{height:.3f}s', ha='center', va='bottom', fontweight='bold')
        
        # 3. Analiza złożoności operacji DOM
        ax3 = axes[1, 0]
        complexity_data = {
            'Simple': dom_data[dom_data['test_name'].str.contains('Simple')]['execution_time'].mean(),
            'Complex': dom_data[dom_data['test_name'].str.contains('Complex')]['execution_time'].mean(),
            'Deep Nested': dom_data[dom_data['test_name'].str.contains('Deep Nested')]['execution_time'].mean(),
            'Dynamic Styled': dom_data[dom_data['test_name'].str.contains('Dynamic Styled')]['execution_time'].mean()
        }
        
        complexity_df = pd.DataFrame(complexity_data, index=['Średni Czas']).T
        complexity_df.plot(kind='bar', ax=ax3, color='purple', alpha=0.8)
        ax3.set_title('Analiza Złożoności Operacji DOM')
        ax3.set_xlabel('Typ Operacji DOM')
        ax3.set_ylabel('Średni Czas (sekundy)')
        ax3.tick_params(axis='x', rotation=45)
        ax3.grid(True, alpha=0.3)
        
        # 4. Heatmapa operacji DOM
        ax4 = axes[1, 1]
        dom_pivot = dom_data.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
        sns.heatmap(dom_pivot, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax4, 
                    cbar_kws={'label': 'Czas Wykonania (sekundy)'})
        ax4.set_title('Heatmapa Operacji DOM')
        ax4.set_xlabel('Typ Operacji DOM')
        ax4.set_ylabel('Framework')
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'13_analiza_wydajnosci_operacji_dom_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Szczegółowa analiza operacji DOM zapisana: {output_path}")
    
    def create_analiza_wydajnosci_operacji_cpu(self):
        """Wykres 14: Szczegółowa analiza operacji CPU"""
        logger.info("Tworzenie szczegółowej analizy operacji CPU...")
        
        operacje_cpu = [
            'Array Operations', 'Mathematical Calculations', 
            'String Operations', 'Recursion Test', 'Promise Performance'
        ]
        
        cpu_data = self.df[self.df['test_name'].isin(operacje_cpu)]
        
        if cpu_data.empty:
            logger.warning("Brak danych operacji CPU do analizy")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Szczegółowa Analiza Wydajności Operacji CPU', fontsize=16, fontweight='bold')
        
        # 1. Ranking operacji CPU
        ax1 = axes[0, 0]
        cpu_means = cpu_data.groupby('application_name')['execution_time'].mean().sort_values()
        
        colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#808080']
        bars = ax1.bar(range(len(cpu_means)), cpu_means.values, 
                       color=colors[:len(cpu_means)], alpha=0.8)
        
        ax1.set_title('Ranking Wydajności Operacji CPU')
        ax1.set_xlabel('Framework')
        ax1.set_ylabel('Średni Czas Operacji CPU (sekundy)')
        ax1.set_xticks(range(len(cpu_means)))
        ax1.set_xticklabels(cpu_means.index, rotation=45)
        
        for i, bar in enumerate(bars):
            height = bar.get_height()
            rank = f"{i+1}{' miejsce' if i == 0 else ' miejsce' if i == 1 else ' miejsce' if i == 2 else ' miejsce'}"
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{rank}\n{height:.3f}s', ha='center', va='bottom', fontweight='bold')
        
        # 2. Porównanie typów operacji CPU
        ax2 = axes[0, 1]
        cpu_by_type = cpu_data.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
        
        x = np.arange(len(cpu_by_type))
        width = 0.15
        
        for i, test_name in enumerate(cpu_by_type.columns):
            ax2.bar(x + i * width, cpu_by_type[test_name].values, width, 
                   label=test_name, alpha=0.8)
        
        ax2.set_title('Porównanie Typów Operacji CPU')
        ax2.set_xlabel('Framework')
        ax2.set_ylabel('Czas Wykonania (sekundy)')
        ax2.set_xticks(x + width * 2)
        ax2.set_xticklabels(cpu_by_type.index, rotation=45)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Analiza intensywności operacji CPU
        ax3 = axes[1, 0]
        intensity_data = {
            'Array Operations': cpu_data[cpu_data['test_name'] == 'Array Operations']['execution_time'].mean(),
            'Mathematical Calculations': cpu_data[cpu_data['test_name'] == 'Mathematical Calculations']['execution_time'].mean(),
            'String Operations': cpu_data[cpu_data['test_name'] == 'String Operations']['execution_time'].mean(),
            'Recursion Test': cpu_data[cpu_data['test_name'] == 'Recursion Test']['execution_time'].mean(),
            'Promise Performance': cpu_data[cpu_data['test_name'] == 'Promise Performance']['execution_time'].mean()
        }
        
        intensity_df = pd.DataFrame(intensity_data, index=['Średni Czas']).T
        intensity_df.plot(kind='bar', ax=ax3, color='blue', alpha=0.8)
        ax3.set_title('Intensywność Operacji CPU')
        ax3.set_xlabel('Typ Operacji CPU')
        ax3.set_ylabel('Średni Czas (sekundy)')
        ax3.tick_params(axis='x', rotation=45)
        ax3.grid(True, alpha=0.3)
        
        # 4. Heatmapa operacji CPU
        ax4 = axes[1, 1]
        cpu_pivot = cpu_data.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
        sns.heatmap(cpu_pivot, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax4, 
                    cbar_kws={'label': 'Czas Wykonania (sekundy)'})
        ax4.set_title('Heatmapa Operacji CPU')
        ax4.set_xlabel('Typ Operacji CPU')
        ax4.set_ylabel('Framework')
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'14_analiza_wydajnosci_operacji_cpu_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Szczegółowa analiza operacji CPU zapisana: {output_path}")
    
    def create_analiza_wydajnosci_operacji_pamieci(self):
        """Wykres 15: Szczegółowa analiza operacji pamięci"""
        logger.info("Tworzenie szczegółowej analizy operacji pamięci...")
        
        operacje_pamieci = [
            'Memory Usage Check', 'Object Creation', 'Memory Leak Test'
        ]
        
        memory_data = self.df[self.df['test_name'].isin(operacje_pamieci)]
        
        if memory_data.empty:
            logger.warning("Brak danych operacji pamięci do analizy")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Szczegółowa Analiza Wydajności Operacji Pamięci', fontsize=16, fontweight='bold')
        
        # 1. Ranking operacji pamięci
        ax1 = axes[0, 0]
        memory_means = memory_data.groupby('application_name')['execution_time'].mean().sort_values()
        
        colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#808080']
        bars = ax1.bar(range(len(memory_means)), memory_means.values, 
                       color=colors[:len(memory_means)], alpha=0.8)
        
        ax1.set_title('Ranking Wydajności Operacji Pamięci')
        ax1.set_xlabel('Framework')
        ax1.set_ylabel('Średni Czas Operacji Pamięci (sekundy)')
        ax1.set_xticks(range(len(memory_means)))
        ax1.set_xticklabels(memory_means.index, rotation=45)
        
        for i, bar in enumerate(bars):
            height = bar.get_height()
            rank = f"{i+1}{' miejsce' if i == 0 else ' miejsce' if i == 1 else ' miejsce' if i == 2 else ' miejsce'}"
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{rank}\n{height:.3f}s', ha='center', va='bottom', fontweight='bold')
        
        # 2. Porównanie typów operacji pamięci
        ax2 = axes[0, 1]
        memory_by_type = memory_data.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
        
        x = np.arange(len(memory_by_type))
        width = 0.25
        
        for i, test_name in enumerate(memory_by_type.columns):
            ax2.bar(x + i * width, memory_by_type[test_name].values, width, 
                   label=test_name, alpha=0.8)
        
        ax2.set_title('Porównanie Typów Operacji Pamięci')
        ax2.set_xlabel('Framework')
        ax2.set_ylabel('Czas Wykonania (sekundy)')
        ax2.set_xticks(x + width)
        ax2.set_xticklabels(memory_by_type.index, rotation=45)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Analiza efektywności zarządzania pamięcią
        ax3 = axes[1, 0]
        efficiency_data = {
            'Memory Usage Check': memory_data[memory_data['test_name'] == 'Memory Usage Check']['execution_time'].mean(),
            'Object Creation': memory_data[memory_data['test_name'] == 'Object Creation']['execution_time'].mean(),
            'Memory Leak Test': memory_data[memory_data['test_name'] == 'Memory Leak Test']['execution_time'].mean()
        }
        
        efficiency_df = pd.DataFrame(efficiency_data, index=['Średni Czas']).T
        efficiency_df.plot(kind='bar', ax=ax3, color='orange', alpha=0.8)
        ax3.set_title('Efektywność Zarządzania Pamięcią')
        ax3.set_xlabel('Typ Operacji Pamięci')
        ax3.set_ylabel('Średni Czas (sekundy)')
        ax3.tick_params(axis='x', rotation=45)
        ax3.grid(True, alpha=0.3)
        
        # 4. Heatmapa operacji pamięci
        ax4 = axes[1, 1]
        memory_pivot = memory_data.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
        sns.heatmap(memory_pivot, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax4, 
                    cbar_kws={'label': 'Czas Wykonania (sekundy)'})
        ax4.set_title('Heatmapa Operacji Pamięci')
        ax4.set_xlabel('Typ Operacji Pamięci')
        ax4.set_ylabel('Framework')
        
        plt.tight_layout()
        output_path = os.path.join(self.results_dir, f'15_analiza_wydajnosci_operacji_pamieci_{self.timestamp}.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"✅ Szczegółowa analiza operacji pamięci zapisana: {output_path}")
    
    def create_raport_akademicki(self):
        """Generuje raport akademicki do pracy magisterskiej"""
        logger.info("Generowanie raportu akademickiego...")
        
        report_filename = os.path.join(self.results_dir, f'raport_akademicki_{self.timestamp}.txt')
        
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write("RAPORT AKADEMICKI - PORÓWNANIE WYDAJNOŚCI FRAMEWORKÓW FRONT-END\n")
            f.write("=" * 70 + "\n\n")
            f.write("Temat pracy: Comparison of the performance of front-end frameworks based on real-world sample applications\n")
            f.write(f"Wygenerowano: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Źródło danych: {self.results_file}\n\n")
            
            # Ogólne statystyki
            f.write("1. OGÓLNE STATYSTYKI BADAŃ:\n")
            f.write("-" * 40 + "\n")
            f.write(f"Łączna liczba testów: {len(self.df)}\n")
            f.write(f"Testowane frameworky: {len(self.df['application_name'].unique())}\n")
            f.write(f"Typy testów: {len(self.df['test_name'].unique())}\n")
            f.write(f"Frameworky testowane: {', '.join(self.df['application_name'].unique())}\n\n")
            
            # Ranking ogólny
            f.write("2. RANKING OGÓLNY WYDAJNOŚCI:\n")
            f.write("-" * 40 + "\n")
            app_summary = self.df.groupby('application_name').agg({
                'execution_time': ['mean', 'std', 'min', 'max'],
                'success': ['count', 'sum']
            }).round(3)
            
            app_summary = app_summary.sort_values(('execution_time', 'mean'))
            
            for i, app in enumerate(app_summary.index):
                rank = f"{i+1}{' miejsce' if i == 0 else ' miejsce' if i == 1 else ' miejsce' if i == 2 else ' miejsce'}"
                f.write(f"\n{rank}: {app}\n")
                f.write(f"  Średni czas wykonania: {app_summary.loc[app, ('execution_time', 'mean')]:.3f}s\n")
                f.write(f"  Odchylenie standardowe: {app_summary.loc[app, ('execution_time', 'std')]:.3f}s\n")
                f.write(f"  Minimalny czas: {app_summary.loc[app, ('execution_time', 'min')]:.3f}s\n")
                f.write(f"  Maksymalny czas: {app_summary.loc[app, ('execution_time', 'max')]:.3f}s\n")
                f.write(f"  Liczba testów: {app_summary.loc[app, ('success', 'count')]}\n")
                f.write(f"  Udane testy: {app_summary.loc[app, ('success', 'sum')]}\n")
                success_rate = (app_summary.loc[app, ('success', 'sum')] / app_summary.loc[app, ('success', 'count')]) * 100
                f.write(f"  Wskaźnik sukcesu: {success_rate:.1f}%\n")
                
                efficiency = (success_rate / app_summary.loc[app, ('execution_time', 'mean')]) * 1000
                f.write(f"  Wskaźnik efektywności: {efficiency:.1f}\n")
            
            # Analiza CSR vs SSR
            f.write("\n\n3. ANALIZA CSR vs SSR:\n")
            f.write("-" * 30 + "\n")
            csr_frameworks = ['React CSR', 'Angular CSR']
            ssr_frameworks = ['Next.js SSR', 'Angular SSR']
            
            csr_data = self.df[self.df['application_name'].isin(csr_frameworks)]
            ssr_data = self.df[self.df['application_name'].isin(ssr_frameworks)]
            
            if not csr_data.empty and not ssr_data.empty:
                csr_mean = csr_data['execution_time'].mean()
                ssr_mean = ssr_data['execution_time'].mean()
                improvement = ((csr_mean - ssr_mean) / csr_mean) * 100 if csr_mean > 0 else 0
                
                f.write(f"Średnia wydajność CSR: {csr_mean:.3f}s\n")
                f.write(f"Średnia wydajność SSR: {ssr_mean:.3f}s\n")
                f.write(f"Poprawa wydajności SSR vs CSR: {improvement:.1f}%\n")
                f.write(f"Wniosek: {'SSR jest szybszy' if improvement > 0 else 'CSR jest szybszy'}\n")
            
            # Analiza Angular vs React
            f.write("\n\n4. ANALIZA ANGULAR vs REACT:\n")
            f.write("-" * 30 + "\n")
            angular_data = self.df[self.df['application_name'].str.contains('Angular', case=False)]
            react_data = self.df[self.df['application_name'].str.contains('React', case=False)]
            
            if not angular_data.empty and not react_data.empty:
                angular_mean = angular_data['execution_time'].mean()
                react_mean = react_data['execution_time'].mean()
                angular_vs_react = ((angular_mean - react_mean) / angular_mean) * 100 if angular_mean > 0 else 0
                
                f.write(f"Średnia wydajność Angular: {angular_mean:.3f}s\n")
                f.write(f"Średnia wydajność React: {react_mean:.3f}s\n")
                f.write(f"Różnica wydajności: {angular_vs_react:.1f}%\n")
                f.write(f"Wniosek: {'React jest szybszy' if angular_vs_react > 0 else 'Angular jest szybszy'}\n")
            
            # Najlepsze i najgorsze testy
            f.write("\n\n5. TOP 10 NAJSZYBSZYCH TESTÓW:\n")
            f.write("-" * 35 + "\n")
            top_tests = self.df.groupby(['test_name', 'application_name'])['execution_time'].mean().nsmallest(10)
            for (test_name, app_name), execution_time in top_tests.items():
                f.write(f"{test_name} ({app_name}): {execution_time:.3f}s\n")
            
            f.write("\n\n6. TOP 10 NAJWOLNIEJSZYCH TESTÓW:\n")
            f.write("-" * 35 + "\n")
            slow_tests = self.df.groupby(['test_name', 'application_name'])['execution_time'].mean().nlargest(10)
            for (test_name, app_name), execution_time in slow_tests.items():
                f.write(f"{test_name} ({app_name}): {execution_time:.3f}s\n")
            
            # Wnioski
            f.write("\n\n7. WNIOSKI I REKOMENDACJE:\n")
            f.write("-" * 35 + "\n")
            f.write("• Framework z najlepszą ogólną wydajnością: " + app_summary.index[0] + "\n")
            f.write("• Framework z najgorszą ogólną wydajnością: " + app_summary.index[-1] + "\n")
            f.write("• Najbardziej stabilny framework: " + app_summary.sort_values(('execution_time', 'std')).index[0] + "\n")
            f.write("• Framework z najwyższym wskaźnikiem sukcesu: " + self.df.groupby('application_name')['success'].mean().idxmax() + "\n")
            
            if not csr_data.empty and not ssr_data.empty:
                if improvement > 0:
                    f.write("• SSR wykazuje lepszą wydajność niż CSR\n")
                else:
                    f.write("• CSR wykazuje lepszą wydajność niż SSR\n")
            
            if not angular_data.empty and not react_data.empty:
                if angular_vs_react > 0:
                    f.write("• React wykazuje lepszą wydajność niż Angular\n")
                else:
                    f.write("• Angular wykazuje lepszą wydajność niż React\n")
        
        logger.info(f"✅ Raport akademicki zapisany: {report_filename}")
    
    def run_analiza_kompletna(self):
        """Uruchamia kompletną analizę do pracy magisterskiej"""
        logger.info("Rozpoczynanie kompleksowej analizy do pracy magisterskiej...")
        
        try:
            # Wczytaj dane
            self.load_data()
            
            # Generuj wszystkie wykresy akademickie
            self.create_ranking_ogolny_frameworkow()
            self.create_porownanie_csr_vs_ssr()
            self.create_porownanie_angular_vs_react()
            self.create_analiza_kategorii_testow()
            self.create_heatmap_ranking_kompletny()
            self.create_analiza_statystyczna()
            
            # Nowe szczegółowe wykresy
            self.create_analiza_szczegolowa_testow()
            self.create_porownanie_csr_ssr_szczegolowe()
            self.create_analiza_angular_react_szczegolowa()
            self.create_analiza_kategorii_operacji()
            self.create_heatmap_ranking_detailed()
            self.create_analiza_statystyczna_zaawansowana()
            
            # Dodatkowe szczegółowe analizy
            self.create_analiza_wydajnosci_operacji_dom()
            self.create_analiza_wydajnosci_operacji_cpu()
            self.create_analiza_wydajnosci_operacji_pamieci()
            
            # Generuj raport akademicki
            self.create_raport_akademicki()
            
            logger.info("🎉 Kompletna analiza do pracy magisterskiej zakończona!")
            logger.info(f"📊 Wygenerowane wykresy akademickie w katalogu: {self.results_dir}")
            logger.info("📈 Wszystkie pliki gotowe do pracy magisterskiej")
            logger.info("📋 Łącznie wygenerowano 15 szczegółowych wykresów akademickich")
            
        except Exception as e:
            logger.error(f"Błąd podczas analizy: {str(e)}")
            raise

def main():
    """Funkcja główna"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generuj wykresy akademickie do pracy magisterskiej')
    parser.add_argument('--results', type=str, default='performance_test_results_20250803_173855.json',
                       help='Ścieżka do pliku JSON z wynikami testów wydajności')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.results):
        logger.error(f"Nie znaleziono pliku wyników: {args.results}")
        return 1
    
    # Utwórz analizator i uruchom analizę
    analyzer = AnalizaWydajnosciPracaMagisterska(args.results)
    analyzer.run_analiza_kompletna()
    
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main()) 