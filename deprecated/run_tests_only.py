#!/usr/bin/env python3
"""
Master's Thesis: Front-end Framework Performance Comparison
Comprehensive chart generation for academic research
"""

import subprocess
import sys
import logging
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os
import numpy as np
import argparse
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
import gzip
import subprocess
import shutil
from pathlib import Path
import socket
import psutil
from selenium.webdriver.support import expected_conditions as EC

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set academic plotting style with improved readability
try:
    plt.style.use('seaborn-v0_8')
except:
    plt.style.use('seaborn')
plt.rcParams['font.size'] = 12  # Zwiększone z 10
plt.rcParams['axes.titlesize'] = 14  # Zwiększone z 12
plt.rcParams['axes.labelsize'] = 12  # Zwiększone z 10
plt.rcParams['xtick.labelsize'] = 10  # Zwiększone z 9
plt.rcParams['ytick.labelsize'] = 10  # Zwiększone z 9
plt.rcParams['legend.fontsize'] = 11  # Zwiększone z 9
plt.rcParams['figure.titlesize'] = 16  # Zwiększone z 14
plt.rcParams['figure.dpi'] = 300  # Wyższa rozdzielczość
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['savefig.bbox'] = 'tight'
plt.rcParams['axes.grid'] = True
plt.rcParams['grid.alpha'] = 0.3
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False

# Polish translations for chart elements
POLISH_TRANSLATIONS = {
    # Framework names
    'React CSR': 'React CSR',
    'Next.js SSR': 'Next.js SSR', 
    'Angular CSR': 'Angular CSR',
    'Angular SSR': 'Angular SSR',
    
    # Chart titles
    'Statistical Reliability Analysis from Multiple Test Runs': 'Analiza Statystycznej Wiarygodności z Wielu Uruchomień Testów',
    'Average Confidence Intervals by Framework': 'Średnie Przedziały Ufności według Frameworka',
    'Test Success Rate by Framework': 'Wskaźnik Sukcesu Testów według Frameworka',
    'Performance Consistency (Coefficient of Variation)': 'Spójność Wydajności (Współczynnik Zmienności)',
    'Performance Range Analysis': 'Analiza Zakresu Wydajności',
    'CSR vs SSR Performance Analysis': 'Analiza Wydajności CSR vs SSR',
    'CSR vs SSR Performance Comparison': 'Porównanie Wydajności CSR vs SSR',
    'Performance Distribution: CSR vs SSR': 'Rozkład Wydajności: CSR vs SSR',
    'Performance by Test Category': 'Wydajność według Kategorii Testu',
    'Test Success Rate: CSR vs SSR': 'Wskaźnik Sukcesu Testów: CSR vs SSR',
    'Performance Consistency (Lower is Better)': 'Spójność Wydajności (Niższe jest Lepsze)',
    'SSR Performance Improvement vs CSR': 'Poprawa Wydajności SSR vs CSR',
    'Comprehensive Performance Metrics Comparison': 'Kompleksowe Porównanie Metryk Wydajności',
    'Overall Performance Ranking': 'Ogólny Ranking Wydajności',
    'Performance Heatmap: Framework vs Test': 'Mapa Cieplna Wydajności: Framework vs Test',
    'Performance Statistics by Framework': 'Statystyki Wydajności według Frameworka',
    'Performance Trend Across Tests': 'Trend Wydajności w Testach',
    'Performance Analysis by Test Category': 'Analiza Wydajności według Kategorii Testu',
    'Framework Ranking and Detailed Analysis': 'Ranking Frameworków i Szczegółowa Analiza',
    'Performance Ranking with 95% Confidence Intervals': 'Ranking Wydajności z 95% Przedziałami Ufności',
    'Performance by Test Type': 'Wydajność według Typu Testu',
    'Framework Performance Metrics': 'Metryki Wydajności Frameworków',
    'Performance Improvement Potential': 'Potencjał Poprawy Wydajności',
    'Statistical Analysis of Framework Performance': 'Analiza Statystyczna Wydajności Frameworków',
    'Performance Distribution Comparison': 'Porównanie Rozkładu Wydajności',
    'Performance Consistency (Coefficient of Variation)': 'Spójność Wydajności (Współczynnik Zmienności)',
    'Performance Correlation Analysis': 'Analiza Korelacji Wydajności',
    'Performance Outliers Analysis': 'Analiza Wartości Odstających Wydajności',
    'Load Testing and Stress Analysis': 'Analiza Testów Obciążeniowych i Stresowych',
    'Performance Under Different Load Levels': 'Wydajność przy Różnych Poziomach Obciążenia',
    'Performance Degradation Analysis': 'Analiza Degradacji Wydajności',
    'Resource Utilization Efficiency': 'Efektywność Wykorzystania Zasobów',
    'Framework Stability Score': 'Wynik Stabilności Frameworka',
    'Bundle Size and Optimization Analysis': 'Analiza Rozmiaru Bundle i Optymalizacji',
    'Bundle Size Comparison': 'Porównanie Rozmiaru Bundle',
    'Gzip Compression Efficiency': 'Efektywność Kompresji Gzip',
    'Performance vs Bundle Size Correlation': 'Korelacja Wydajności vs Rozmiar Bundle',
    'Bundle Size vs Gzip Size': 'Rozmiar Bundle vs Rozmiar Gzip',
    'Comprehensive Performance Summary Dashboard': 'Kompleksowy Dashboard Podsumowania Wydajności',
    'Overall Performance Summary': 'Ogólne Podsumowanie Wydajności',
    'Performance by Rendering Type': 'Wydajność według Typu Renderowania',
    'Test Success Rate Comparison': 'Porównanie Wskaźnika Sukcesu Testów',
    'Performance Consistency Ranking': 'Ranking Spójności Wydajności',
    'Real Performance Metrics Analysis': 'Analiza Rzeczywistych Metryk Wydajności',
    'Memory Usage by Framework and Test': 'Użycie Pamięci według Frameworka i Testu',
    'System Resource Usage': 'Użycie Zasobów Systemowych',
    'DOM Complexity (Total Elements)': 'Złożoność DOM (Łączna Liczba Elementów)',
    'Page Load Performance': 'Wydajność Ładowania Strony',
    'System Performance Dashboard - Real Metrics': 'Dashboard Wydajności Systemu - Rzeczywiste Metryki',
    'Memory Usage Trends by Framework': 'Trendy Użycia Pamięci według Frameworka',
    'Average CPU Usage by Framework': 'Średnie Użycie CPU według Frameworka',
    'Average DOM Complexity by Framework': 'Średnia Złożoność DOM według Frameworka',
    'Average Resource Loading Time by Framework': 'Średni Czas Ładowania Zasobów według Frameworka',
    'System Memory Usage by Framework': 'Użycie Pamięci Systemowej według Frameworka',
    'Execution Time vs Memory Usage': 'Czas Wykonania vs Użycie Pamięci',
    
    # Axis labels
    'Framework': 'Framework',
    'Test': 'Test',
    'Test Name': 'Nazwa Testu',
    'Test Type': 'Typ Testu',
    'Test Category': 'Kategoria Testu',
    'Test Index': 'Indeks Testu',
    'Rank': 'Ranking',
    'Execution Time (seconds)': 'Czas Wykonania (sekundy)',
    'Average Execution Time (seconds)': 'Średni Czas Wykonania (sekundy)',
    '95% Confidence Interval (seconds)': '95% Przedział Ufności (sekundy)',
    'Success Rate (%)': 'Wskaźnik Sukcesu (%)',
    'CV (%) - Lower is more consistent': 'CV (%) - Niższe oznacza większą spójność',
    'Performance Range (seconds)': 'Zakres Wydajności (sekundy)',
    'Performance Improvement (%)': 'Poprawa Wydajności (%)',
    'Bundle Size (KB)': 'Rozmiar Bundle (KB)',
    'Gzipped Size (KB)': 'Rozmiar Gzip (KB)',
    'Compression Ratio (%)': 'Współczynnik Kompresji (%)',
    'Size (KB)': 'Rozmiar (KB)',
    'Memory Usage (MB)': 'Użycie Pamięci (MB)',
    'CPU Usage (%)': 'Użycie CPU (%)',
    'Memory Usage (%)': 'Użycie Pamięci (%)',
    'Usage Percentage': 'Procent Użycia',
    'Number of DOM Elements': 'Liczba Elementów DOM',
    'Load Time (seconds)': 'Czas Ładowania (sekundy)',
    'Average DOM Elements': 'Średnia Liczba Elementów DOM',
    'Average Resource Load Time (ms)': 'Średni Czas Ładowania Zasobów (ms)',
    'Efficiency Score (Higher is Better)': 'Wynik Efektywności (Wyższy jest Lepszy)',
    'Stability Score (Higher is Better)': 'Wynik Stabilności (Wyższy jest Lepszy)',
    'Performance Degradation (%)': 'Degradacja Wydajności (%)',
    'Outlier Percentage (%)': 'Procent Wartości Odstających (%)',
    'Improvement Potential (%)': 'Potencjał Poprawy (%)',
    'Score (Normalized)': 'Wynik (Znormalizowany)',
    'Efficiency Score': 'Wynik Efektywności',
    'Stability Score': 'Wynik Stabilności',
    
    # Legend labels
    'CSR': 'CSR',
    'SSR': 'SSR',
    'Original Size': 'Rozmiar Oryginalny',
    'Gzipped Size': 'Rozmiar Gzip',
    'Mean': 'Średnia',
    'Std Dev': 'Odchylenie Standardowe',
    'Min': 'Minimum',
    'Max': 'Maksimum',
    'CPU %': 'CPU %',
    'Memory %': 'Pamięć %',
    'Load Level': 'Poziom Obciążenia',
    'Light': 'Lekkie',
    'Medium': 'Średnie',
    'Heavy': 'Ciężkie',
    'Metric': 'Metryka',
    'Speed': 'Szybkość',
    'Consistency': 'Spójność',
    'Success Rate': 'Wskaźnik Sukcesu',
    'Reliability': 'Niezawodność',
    'Framework': 'Framework',
    'Test Type': 'Typ Testu',
    
    # Categories
    'DOM Operations': 'Operacje DOM',
    'CPU Intensive': 'Intensywne CPU',
    'Memory Tests': 'Testy Pamięci',
    'Network Tests': 'Testy Sieciowe',
    'Animation Tests': 'Testy Animacji',
    'Storage Tests': 'Testy Przechowywania',
    'Advanced Features': 'Zaawansowane Funkcje',
    'Simple': 'Proste',
    'Complex': 'Złożone',
    'Array': 'Tablica',
    'Memory': 'Pamięć',
    'Animation': 'Animacja',
    'Storage': 'Przechowywanie',
    
    # Test names (partial translations)
    'Add Simple Elements': 'Dodaj Proste Elementy',
    'Remove Simple Elements': 'Usuń Proste Elementy',
    'Add Complex Elements': 'Dodaj Złożone Elementy',
    'Remove Complex Elements': 'Usuń Złożone Elementy',
    'Add Deep Nested Elements': 'Dodaj Głęboko Zagnieżdżone Elementy',
    'Remove Deep Nested Elements': 'Usuń Głęboko Zagnieżdżone Elementy',
    'Add Dynamic Styled Elements': 'Dodaj Dynamiczne Stylizowane Elementy',
    'Remove Dynamic Styled Elements': 'Usuń Dynamiczne Stylizowane Elementy',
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
    'LocalStorage': 'LocalStorage',
    'SessionStorage': 'SessionStorage',
    'IndexedDB': 'IndexedDB',
    'Web Worker': 'Web Worker',
    'Canvas Rendering': 'Renderowanie Canvas',
    'WebGL': 'WebGL',
    'Virtual Scrolling': 'Wirtualne Przewijanie',
    'Image Processing': 'Przetwarzanie Obrazów',
    
    # Additional translations for better readability
    'Density': 'Gęstość',
    'Ranking': 'Ranking',
    'Framework Rank': 'Ranking Frameworka',
    'Test Index': 'Indeks Testu',
    'Test Category': 'Kategoria Testu',
    'Test Type': 'Typ Testu',
    'Test Name': 'Nazwa Testu',
    'Test': 'Test',
    'Framework': 'Framework',
    'Framework - Test': 'Framework - Test',
    'Execution Time (seconds)': 'Czas Wykonania (sekundy)',
    'Average Execution Time (seconds)': 'Średni Czas Wykonania (sekundy)',
    '95% Confidence Interval (seconds)': '95% Przedział Ufności (sekundy)',
    'Success Rate (%)': 'Wskaźnik Sukcesu (%)',
    'CV (%) - Lower is more consistent': 'CV (%) - Niższe oznacza większą spójność',
    'Performance Range (seconds)': 'Zakres Wydajności (sekundy)',
    'Performance Improvement (%)': 'Poprawa Wydajności (%)',
    'Bundle Size (KB)': 'Rozmiar Bundle (KB)',
    'Gzipped Size (KB)': 'Rozmiar Gzip (KB)',
    'Compression Ratio (%)': 'Współczynnik Kompresji (%)',
    'Size (KB)': 'Rozmiar (KB)',
    'Memory Usage (MB)': 'Użycie Pamięci (MB)',
    'CPU Usage (%)': 'Użycie CPU (%)',
    'Memory Usage (%)': 'Użycie Pamięci (%)',
    'Usage Percentage': 'Procent Użycia',
    'Number of DOM Elements': 'Liczba Elementów DOM',
    'Load Time (seconds)': 'Czas Ładowania (sekundy)',
    'Average DOM Elements': 'Średnia Liczba Elementów DOM',
    'Average Resource Load Time (ms)': 'Średni Czas Ładowania Zasobów (ms)',
    'Efficiency Score (Higher is Better)': 'Wynik Efektywności (Wyższy jest Lepszy)',
    'Stability Score (Higher is Better)': 'Wynik Stabilności (Wyższy jest Lepszy)',
    'Performance Degradation (%)': 'Degradacja Wydajności (%)',
    'Outlier Percentage (%)': 'Procent Wartości Odstających (%)',
    'Improvement Potential (%)': 'Potencjał Poprawy (%)',
    'Score (Normalized)': 'Wynik (Znormalizowany)',
    'Efficiency Score': 'Wynik Efektywności',
    'Stability Score': 'Wynik Stabilności',
    
    # Legend labels
    'CSR': 'CSR',
    'SSR': 'SSR',
    'Original Size': 'Rozmiar Oryginalny',
    'Gzipped Size': 'Rozmiar Gzip',
    'Mean': 'Średnia',
    'Std Dev': 'Odchylenie Standardowe',
    'Min': 'Minimum',
    'Max': 'Maksimum',
    'CPU %': 'CPU %',
    'Memory %': 'Pamięć %',
    'Load Level': 'Poziom Obciążenia',
    'Light': 'Lekkie',
    'Medium': 'Średnie',
    'Heavy': 'Ciężkie',
    'Metric': 'Metryka',
    'Speed': 'Szybkość',
    'Consistency': 'Spójność',
    'Success Rate': 'Wskaźnik Sukcesu',
    'Reliability': 'Niezawodność',
    'Framework': 'Framework',
    'Test Type': 'Typ Testu',
    
    # Categories
    'DOM Operations': 'Operacje DOM',
    'CPU Intensive': 'Intensywne CPU',
    'Memory Tests': 'Testy Pamięci',
    'Network Tests': 'Testy Sieciowe',
    'Animation Tests': 'Testy Animacji',
    'Storage Tests': 'Testy Przechowywania',
    'Advanced Features': 'Zaawansowane Funkcje',
    'Simple': 'Proste',
    'Complex': 'Złożone',
    'Array': 'Tablica',
    'Memory': 'Pamięć',
    'Animation': 'Animacja',
    'Storage': 'Przechowywanie',
    
    # Test names (partial translations)
    'Add Simple Elements': 'Dodaj Proste Elementy',
    'Remove Simple Elements': 'Usuń Proste Elementy',
    'Add Complex Elements': 'Dodaj Złożone Elementy',
    'Remove Complex Elements': 'Usuń Złożone Elementy',
    'Add Deep Nested Elements': 'Dodaj Głęboko Zagnieżdżone Elementy',
    'Remove Deep Nested Elements': 'Usuń Głęboko Zagnieżdżone Elementy',
    'Add Dynamic Styled Elements': 'Dodaj Dynamiczne Stylizowane Elementy',
    'Remove Dynamic Styled Elements': 'Usuń Dynamiczne Stylizowane Elementy',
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
    'LocalStorage': 'LocalStorage',
    'SessionStorage': 'SessionStorage',
    'IndexedDB': 'IndexedDB',
    'Web Worker': 'Web Worker',
    'Canvas Rendering': 'Renderowanie Canvas',
    'WebGL': 'WebGL',
    'Virtual Scrolling': 'Wirtualne Przewijanie',
    'Image Processing': 'Przetwarzanie Obrazów'
}

def translate_to_polish(text):
    """Translate text to Polish using the translation dictionary"""
    return POLISH_TRANSLATIONS.get(text, text)

def ensure_results_folder():
    """Ensure the results folder exists and return its path"""
    results_folder = "results"
    if not os.path.exists(results_folder):
        os.makedirs(results_folder)
        logger.info(f"📁 Created results folder: {results_folder}")
    return results_folder

def create_statistical_reliability_charts(df, timestamp):
    """Create charts showing statistical reliability from multiple test runs"""
    logger.info("Creating statistical reliability charts...")
    
    results_folder = ensure_results_folder()
    
    # 1. Confidence intervals for each framework
    if 'standard_deviation' in df.columns and 'run_count' in df.columns:
        # Calculate confidence intervals (95%)
        df['confidence_interval'] = 1.96 * (df['standard_deviation'] / np.sqrt(df['run_count']))
        
        # Group by framework and calculate average confidence intervals
        framework_ci = df.groupby('application_name')['confidence_interval'].mean().sort_values()
        
        # Create individual chart
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Use better colors and spacing
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
        bars = ax.bar(range(len(framework_ci)), framework_ci.values, 
                       color=colors[:len(framework_ci)], alpha=0.8, edgecolor='black', linewidth=0.5)
        ax.set_title(translate_to_polish('Average Confidence Intervals by Framework'), fontweight='bold', fontsize=16)
        ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
        ax.set_ylabel(translate_to_polish('95% Confidence Interval (seconds)'), fontsize=14)
        ax.set_xticks(range(len(framework_ci)))
        ax.set_xticklabels(framework_ci.index, rotation=45, ha='right', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels with better positioning
        for i, bar in enumerate(bars):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.001,
                    f'{height:.3f}s', ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        plt.tight_layout()
        plt.savefig(os.path.join(results_folder, f'confidence_intervals_{timestamp}.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    # 2. Success rate by number of runs
    if 'successful_runs' in df.columns and 'run_count' in df.columns:
        df['success_rate'] = (df['successful_runs'] / df['run_count']) * 100
        success_by_framework = df.groupby('application_name')['success_rate'].mean().sort_values(ascending=False)
        
        # Create individual chart
        fig, ax = plt.subplots(figsize=(12, 8))
        
        colors = ['#27ae60', '#e67e22', '#8e44ad', '#34495e']
        bars = ax.bar(range(len(success_by_framework)), success_by_framework.values,
                       color=colors[:len(success_by_framework)], alpha=0.8, edgecolor='black', linewidth=0.5)
        ax.set_title(translate_to_polish('Test Success Rate by Framework'), fontweight='bold', fontsize=16)
        ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
        ax.set_ylabel(translate_to_polish('Success Rate (%)'), fontsize=14)
        ax.set_xticks(range(len(success_by_framework)))
        ax.set_xticklabels(success_by_framework.index, rotation=45, ha='right', fontsize=12)
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for i, bar in enumerate(bars):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        plt.tight_layout()
        plt.savefig(os.path.join(results_folder, f'success_rate_{timestamp}.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    # 3. Performance consistency (coefficient of variation)
    if 'standard_deviation' in df.columns and 'average_execution_time' in df.columns:
        df['coefficient_of_variation'] = (df['standard_deviation'] / df['average_execution_time']) * 100
        cv_by_framework = df.groupby('application_name')['coefficient_of_variation'].mean().sort_values()
        
        # Create individual chart
        fig, ax = plt.subplots(figsize=(12, 8))
        
        colors = ['#e74c3c', '#f39c12', '#3498db', '#2ecc71']
        bars = ax.bar(range(len(cv_by_framework)), cv_by_framework.values,
                       color=colors[:len(cv_by_framework)], alpha=0.8, edgecolor='black', linewidth=0.5)
        ax.set_title(translate_to_polish('Performance Consistency (Coefficient of Variation)'), fontweight='bold', fontsize=16)
        ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
        ax.set_ylabel(translate_to_polish('CV (%) - Lower is more consistent'), fontsize=14)
        ax.set_xticks(range(len(cv_by_framework)))
        ax.set_xticklabels(cv_by_framework.index, rotation=45, ha='right', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for i, bar in enumerate(bars):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        plt.tight_layout()
        plt.savefig(os.path.join(results_folder, f'performance_consistency_{timestamp}.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    # 4. Performance range analysis
    if 'min_execution_time' in df.columns and 'max_execution_time' in df.columns:
        df['performance_range'] = df['max_execution_time'] - df['min_execution_time']
        range_by_framework = df.groupby('application_name')['performance_range'].mean().sort_values()
        
        # Create individual chart
        fig, ax = plt.subplots(figsize=(12, 8))
        
        colors = ['#9b59b6', '#e67e22', '#3498db', '#2ecc71']
        bars = ax.bar(range(len(range_by_framework)), range_by_framework.values,
                       color=colors[:len(range_by_framework)], alpha=0.8, edgecolor='black', linewidth=0.5)
        ax.set_title(translate_to_polish('Performance Range Analysis'), fontweight='bold', fontsize=16)
        ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
        ax.set_ylabel(translate_to_polish('Performance Range (seconds)'), fontsize=14)
        ax.set_xticks(range(len(range_by_framework)))
        ax.set_xticklabels(range_by_framework.index, rotation=45, ha='right', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for i, bar in enumerate(bars):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.001,
                    f'{height:.3f}s', ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_range_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()

def create_academic_charts(results_file):
    """Create comprehensive academic charts for master's thesis"""
    try:
        # Load results
        with open(results_file, 'r', encoding='utf-8') as f:
            results_data = json.load(f)
        
        # Convert to DataFrame
        df = pd.DataFrame(results_data)
        
        # Filter successful tests
        successful_tests = df[df['success'] == True].copy()
        
        if successful_tests.empty:
            logger.warning("No successful tests found for chart generation")
            return
        
        # Create timestamp for file naming
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create comprehensive academic charts
        create_csr_vs_ssr_analysis(successful_tests, timestamp)
        create_performance_metrics_comparison(successful_tests, timestamp)
        create_test_category_performance(successful_tests, timestamp)
        create_framework_ranking_analysis(successful_tests, timestamp)
        create_statistical_analysis(successful_tests, timestamp)
        create_load_testing_analysis(successful_tests, timestamp)
        create_bundle_size_analysis(successful_tests, timestamp)
        create_comprehensive_summary(successful_tests, timestamp)
        create_statistical_reliability_charts(successful_tests, timestamp)  # New chart
        
        logger.info("All academic charts generated successfully!")
        
    except Exception as e:
        logger.error(f"Error creating academic charts: {str(e)}")

def create_csr_vs_ssr_analysis(df, timestamp):
    """Create CSR vs SSR performance analysis charts"""
    logger.info("Creating CSR vs SSR analysis charts...")
    
    results_folder = ensure_results_folder()
    
    # Categorize frameworks by rendering type
    csr_frameworks = ['React CSR', 'Angular CSR']
    ssr_frameworks = ['Next.js SSR', 'Angular SSR']
    
    # 1. Average execution time comparison
    csr_data = df[df['application_name'].isin(csr_frameworks)]
    ssr_data = df[df['application_name'].isin(ssr_frameworks)]
    
    csr_mean = csr_data.groupby('application_name')['execution_time'].mean()
    ssr_mean = ssr_data.groupby('application_name')['execution_time'].mean()
    
    fig, ax = plt.subplots(figsize=(12, 8))
    x = np.arange(2)
    width = 0.35
    
    # Lepsze kolory
    bars1 = ax.bar(x - width/2, csr_mean.values, width, label='CSR', 
                     color='#3498db', alpha=0.8, edgecolor='black', linewidth=0.5)
    bars2 = ax.bar(x + width/2, ssr_mean.values, width, label='SSR', 
                     color='#e74c3c', alpha=0.8, edgecolor='black', linewidth=0.5)
    
    ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
    ax.set_ylabel(translate_to_polish('Average Execution Time (seconds)'), fontsize=14)
    ax.set_title(translate_to_polish('CSR vs SSR Performance Comparison'), fontweight='bold', fontsize=16)
    ax.set_xticks(x)
    ax.set_xticklabels(['React', 'Angular'], fontsize=12)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add value labels with better formatting
    for i, (csr_val, ssr_val) in enumerate(zip(csr_mean.values, ssr_mean.values)):
        ax.text(i - width/2, csr_val + 0.01, f'{csr_val:.3f}s', 
                ha='center', va='bottom', fontweight='bold', fontsize=12)
        ax.text(i + width/2, ssr_val + 0.01, f'{ssr_val:.3f}s', 
                ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'csr_vs_ssr_comparison_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. Performance distribution comparison
    all_csr = csr_data['execution_time']
    all_ssr = ssr_data['execution_time']
    
    fig, ax = plt.subplots(figsize=(12, 8))
    config = get_adaptive_chart_config(len(all_csr) + len(all_ssr))
    ax.hist(all_csr, alpha=0.7, label='CSR', bins=config['histogram_bins'], 
             color='#3498db', density=True, edgecolor='black', linewidth=0.5)
    ax.hist(all_ssr, alpha=0.7, label='SSR', bins=config['histogram_bins'], 
             color='#e74c3c', density=True, edgecolor='black', linewidth=0.5)
    ax.set_xlabel(translate_to_polish('Execution Time (seconds)'), fontsize=14)
    ax.set_ylabel('Density', fontsize=14)
    ax.set_title(translate_to_polish('Performance Distribution: CSR vs SSR'), fontweight='bold', fontsize=16)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_distribution_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 3. Performance by test category
    test_categories = ['DOM', 'CPU', 'Memory', 'Network', 'Animation']
    csr_by_category = []
    ssr_by_category = []
    
    for category in test_categories:
        csr_cat = csr_data[csr_data['test_name'].str.contains(category, case=False)]['execution_time'].mean()
        ssr_cat = ssr_data[ssr_data['test_name'].str.contains(category, case=False)]['execution_time'].mean()
        csr_by_category.append(csr_cat if not pd.isna(csr_cat) else 0)
        ssr_by_category.append(ssr_cat if not pd.isna(ssr_cat) else 0)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    x_cat = np.arange(len(test_categories))
    bars1 = ax.bar(x_cat - width/2, csr_by_category, width, label='CSR', 
                     color='#3498db', alpha=0.8, edgecolor='black', linewidth=0.5)
    bars2 = ax.bar(x_cat + width/2, ssr_by_category, width, label='SSR', 
                     color='#e74c3c', alpha=0.8, edgecolor='black', linewidth=0.5)
    ax.set_xlabel(translate_to_polish('Test Category'), fontsize=14)
    ax.set_ylabel(translate_to_polish('Average Execution Time (seconds)'), fontsize=14)
    ax.set_title(translate_to_polish('Performance by Test Category'), fontweight='bold', fontsize=16)
    ax.set_xticks(x_cat)
    ax.set_xticklabels(test_categories, rotation=45, ha='right', fontsize=12)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_by_category_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 4. Success rate comparison
    csr_success = (csr_data['success'].sum() / len(csr_data)) * 100
    ssr_success = (ssr_data['success'].sum() / len(ssr_data)) * 100
    
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = ['#3498db', '#e74c3c']
    bars = ax.bar(['CSR', 'SSR'], [csr_success, ssr_success], 
                   color=colors, alpha=0.8, edgecolor='black', linewidth=0.5)
    ax.set_ylabel(translate_to_polish('Success Rate (%)'), fontsize=14)
    ax.set_title(translate_to_polish('Test Success Rate: CSR vs SSR'), fontweight='bold', fontsize=16)
    ax.set_ylim(0, 100)
    ax.grid(True, alpha=0.3, axis='y')
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'success_rate_csr_ssr_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 5. Performance consistency
    csr_cv = (csr_data['execution_time'].std() / csr_data['execution_time'].mean()) * 100
    ssr_cv = (ssr_data['execution_time'].std() / ssr_data['execution_time'].mean()) * 100
    
    fig, ax = plt.subplots(figsize=(10, 8))
    bars = ax.bar(['CSR', 'SSR'], [csr_cv, ssr_cv], 
                   color=colors, alpha=0.8, edgecolor='black', linewidth=0.5)
    ax.set_ylabel(translate_to_polish('Coefficient of Variation (%)'), fontsize=14)
    ax.set_title(translate_to_polish('Performance Consistency (Lower is Better)'), fontweight='bold', fontsize=16)
    ax.grid(True, alpha=0.3, axis='y')
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_consistency_csr_ssr_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 6. Performance improvement with SSR
    improvement_data = []
    labels = []
    
    for category in test_categories:
        csr_cat = csr_data[csr_data['test_name'].str.contains(category, case=False)]['execution_time'].mean()
        ssr_cat = ssr_data[ssr_data['test_name'].str.contains(category, case=False)]['execution_time'].mean()
        
        if not pd.isna(csr_cat) and not pd.isna(ssr_cat) and csr_cat > 0:
            improvement = ((csr_cat - ssr_cat) / csr_cat) * 100
            improvement_data.append(improvement)
            labels.append(category)
    
    if improvement_data:
        fig, ax = plt.subplots(figsize=(12, 8))
        colors = ['#27ae60' if x > 0 else '#e74c3c' for x in improvement_data]
        bars = ax.bar(labels, improvement_data, color=colors, alpha=0.8, 
                       edgecolor='black', linewidth=0.5)
        ax.set_ylabel(translate_to_polish('Performance Improvement (%)'), fontsize=14)
        ax.set_title(translate_to_polish('SSR Performance Improvement vs CSR'), fontweight='bold', fontsize=16)
        ax.tick_params(axis='x', rotation=45, labelsize=12)
        ax.axhline(y=0, color='black', linestyle='-', alpha=0.5, linewidth=1)
        ax.grid(True, alpha=0.3, axis='y')
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'ssr_improvement_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()

def create_performance_metrics_comparison(df, timestamp):
    """Create comprehensive performance metrics comparison"""
    logger.info("Creating performance metrics comparison...")
    
    results_folder = ensure_results_folder()
    
    # 1. Overall performance ranking
    performance_ranking = df.groupby('application_name')['execution_time'].mean().sort_values()
    
    fig, ax = plt.subplots(figsize=(12, 8))
    colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#808080']  # Złoty, srebrny, brązowy, szary
    bars = ax.barh(performance_ranking.index, performance_ranking.values, 
                    color=colors[:len(performance_ranking)], alpha=0.8, edgecolor='black', linewidth=0.5)
    ax.set_xlabel(translate_to_polish('Average Execution Time (seconds)'), fontsize=14)
    ax.set_title(translate_to_polish('Overall Performance Ranking'), fontweight='bold', fontsize=16)
    ax.grid(True, alpha=0.3, axis='x')
    
    for i, bar in enumerate(bars):
        width = bar.get_width()
        rank_text = f"{i+1}{'st' if i == 0 else 'nd' if i == 1 else 'rd' if i == 2 else 'th'}"
        ax.text(width + 0.01, bar.get_y() + bar.get_height()/2, 
                f'{rank_text}\n{width:.3f}s', ha='left', va='center', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_ranking_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. Performance heatmap
    pivot_data = df.groupby(['application_name', 'test_name'])['execution_time'].mean().unstack()
    
    fig, ax = plt.subplots(figsize=(14, 10))
    sns.heatmap(pivot_data, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax, 
                cbar_kws={'label': translate_to_polish('Execution Time (seconds)')})
    ax.set_title(translate_to_polish('Performance Heatmap: Framework vs Test'), fontweight='bold', fontsize=16)
    ax.set_xlabel(translate_to_polish('Test Name'), fontsize=14)
    ax.set_ylabel(translate_to_polish('Framework'), fontsize=14)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_heatmap_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 3. Performance statistics
    stats_summary = df.groupby('application_name')['execution_time'].agg(['mean', 'std', 'min', 'max']).round(3)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    x = range(len(stats_summary))
    width = 0.2
    
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
    bars1 = ax.bar([i - width*1.5 for i in x], stats_summary['mean'], width, 
                     label=translate_to_polish('Mean'), alpha=0.8, color=colors[0], 
                     edgecolor='black', linewidth=0.5)
    bars2 = ax.bar([i - width*0.5 for i in x], stats_summary['std'], width, 
                     label=translate_to_polish('Std Dev'), alpha=0.8, color=colors[1], 
                     edgecolor='black', linewidth=0.5)
    bars3 = ax.bar([i + width*0.5 for i in x], stats_summary['min'], width, 
                     label=translate_to_polish('Min'), alpha=0.8, color=colors[2], 
                     edgecolor='black', linewidth=0.5)
    bars4 = ax.bar([i + width*1.5 for i in x], stats_summary['max'], width, 
                     label=translate_to_polish('Max'), alpha=0.8, color=colors[3], 
                     edgecolor='black', linewidth=0.5)
    
    ax.set_title(translate_to_polish('Performance Statistics by Framework'), fontweight='bold', fontsize=16)
    ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
    ax.set_ylabel(translate_to_polish('Execution Time (seconds)'), fontsize=14)
    ax.set_xticks(x)
    ax.set_xticklabels(stats_summary.index, rotation=45, ha='right', fontsize=12)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_statistics_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 4. Performance trend analysis
    fig, ax = plt.subplots(figsize=(14, 8))
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
    for i, app in enumerate(df['application_name'].unique()):
        app_data = df[df['application_name'] == app]
        ax.plot(range(len(app_data)), app_data['execution_time'].values, 
                marker='o', label=app, linewidth=2, markersize=4, color=colors[i % len(colors)])
    ax.set_title(translate_to_polish('Performance Trend Across Tests'), fontweight='bold', fontsize=16)
    ax.set_xlabel(translate_to_polish('Test Index'), fontsize=14)
    ax.set_ylabel(translate_to_polish('Execution Time (seconds)'), fontsize=14)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_trend_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()

def create_test_category_performance(df, timestamp):
    """Create detailed test category performance analysis"""
    logger.info("Creating test category performance analysis...")
    
    test_categories = {
        'DOM Operations': ['Add Simple Elements', 'Remove Simple Elements', 'Add Complex Elements', 'Remove Complex Elements',
                          'Add Deep Nested Elements', 'Remove Deep Nested Elements', 'Add Dynamic Styled Elements', 'Remove Dynamic Styled Elements'],
        'CPU Intensive': ['Array Operations', 'Mathematical Calculations', 'String Operations', 'Recursion Test', 'Promise Performance'],
        'Memory Tests': ['Memory Usage Check', 'Object Creation', 'Memory Leak Test'],
        'Network Tests': ['API Calls', 'Data Processing', 'Network Latency', 'Data Compression'],
        'Animation Tests': ['CSS Animations', 'JavaScript Animations'],
        'Storage Tests': ['LocalStorage', 'SessionStorage', 'IndexedDB'],
        'Advanced Features': ['Web Worker', 'Canvas Rendering', 'WebGL', 'Virtual Scrolling', 'Image Processing']
    }
    
    fig, axes = plt.subplots(3, 3, figsize=(20, 16))
    fig.suptitle('Performance Analysis by Test Category', fontsize=16, fontweight='bold')
    
    axes = axes.flatten()
    
    for i, (category, tests) in enumerate(test_categories.items()):
        if i >= len(axes):
            break
            
        ax = axes[i]
        category_data = df[df['test_name'].isin(tests)]
        
        if not category_data.empty:
            # Create box plot for this category
            category_data.boxplot(column='execution_time', by='application_name', ax=ax)
            ax.set_title(f'{category} Performance')
            ax.set_xlabel('Framework')
            ax.set_ylabel('Execution Time (seconds)')
            ax.tick_params(axis='x', rotation=45)
            
            # Add mean values as text
            means = category_data.groupby('application_name')['execution_time'].mean()
            for j, (app, mean_val) in enumerate(means.items()):
                ax.text(j + 1, mean_val + 0.1, f'{mean_val:.2f}s', 
                       ha='center', va='bottom', fontweight='bold', fontsize=8)
        else:
            ax.text(0.5, 0.5, f'No data for {category}', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=12)
            ax.set_title(f'{category}')
    
    # Remove empty subplots
    for i in range(len(test_categories), len(axes)):
        fig.delaxes(axes[i])
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'test_category_performance_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()

def create_framework_ranking_analysis(df, timestamp):
    """Create framework ranking and detailed analysis"""
    logger.info("Creating framework ranking analysis...")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Framework Ranking and Detailed Analysis', fontsize=16, fontweight='bold')
    
    # 1. Performance ranking with confidence intervals
    ax1 = axes[0, 0]
    ranking_data = df.groupby('application_name')['execution_time'].agg(['mean', 'std', 'count']).round(3)
    ranking_data = ranking_data.sort_values('mean')
    
    # Calculate confidence intervals (95%)
    ranking_data['ci'] = 1.96 * (ranking_data['std'] / np.sqrt(ranking_data['count']))
    
    bars = ax1.bar(range(len(ranking_data)), ranking_data['mean'], 
                   yerr=ranking_data['ci'], capsize=5, alpha=0.8)
    ax1.set_title('Performance Ranking with 95% Confidence Intervals')
    ax1.set_xlabel('Rank')
    ax1.set_ylabel('Average Execution Time (seconds)')
    ax1.set_xticks(range(len(ranking_data)))
    ax1.set_xticklabels([f'{i+1}st' if i == 0 else f'{i+1}nd' if i == 1 else f'{i+1}rd' if i == 2 else f'{i+1}th' 
                         for i in range(len(ranking_data))])
    
    for i, bar in enumerate(bars):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + ranking_data.iloc[i]['ci'] + 0.01,
                f'{ranking_data.index[i]}\n{height:.3f}s', ha='center', va='bottom', fontweight='bold')
    
    # 2. Performance by test type
    ax2 = axes[0, 1]
    test_types = ['Simple', 'Complex', 'Array', 'Memory', 'Animation', 'Storage']
    performance_by_type = {}
    
    for test_type in test_types:
        type_data = df[df['test_name'].str.contains(test_type, case=False)]
        if not type_data.empty:
            performance_by_type[test_type] = type_data.groupby('application_name')['execution_time'].mean()
    
    if performance_by_type:
        performance_df = pd.DataFrame(performance_by_type).T
        performance_df.plot(kind='bar', ax=ax2, alpha=0.8)
        ax2.set_title('Performance by Test Type')
        ax2.set_xlabel('Test Type')
        ax2.set_ylabel('Average Execution Time (seconds)')
        ax2.legend(title='Framework', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax2.tick_params(axis='x', rotation=45)
    
    # 3. Performance metrics radar chart (simplified as bar chart)
    ax3 = axes[1, 0]
    metrics = ['Speed', 'Consistency', 'Success Rate', 'Reliability']
    framework_scores = {}
    
    for app in df['application_name'].unique():
        app_data = df[df['application_name'] == app]
        speed_score = 1 / (app_data['execution_time'].mean() + 0.001)  # Inverse of time
        consistency_score = 1 / (app_data['execution_time'].std() + 0.001)  # Inverse of std
        success_score = app_data['success'].mean()
        reliability_score = 1 - (app_data['execution_time'].max() - app_data['execution_time'].min()) / app_data['execution_time'].mean()
        
        framework_scores[app] = [speed_score, consistency_score, success_score, reliability_score]
    
    if framework_scores:
        scores_df = pd.DataFrame(framework_scores, index=metrics).T
        scores_df.plot(kind='bar', ax=ax3, alpha=0.8)
        ax3.set_title('Framework Performance Metrics')
        ax3.set_xlabel('Framework')
        ax3.set_ylabel('Score (Normalized)')
        ax3.legend(title='Metric', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax3.tick_params(axis='x', rotation=45)
    
    # 4. Performance improvement potential
    ax4 = axes[1, 1]
    improvement_data = df.groupby('application_name')['execution_time'].agg(['mean', 'std']).round(3)
    improvement_data['improvement_potential'] = improvement_data['std'] / improvement_data['mean'] * 100
    
    bars = ax4.bar(improvement_data.index, improvement_data['improvement_potential'], 
                   color='orange', alpha=0.8)
    ax4.set_title('Performance Improvement Potential')
    ax4.set_xlabel('Framework')
    ax4.set_ylabel('Improvement Potential (%)')
    ax4.tick_params(axis='x', rotation=45)
    
    for bar in bars:
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'framework_ranking_analysis_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()

def create_statistical_analysis(df, timestamp):
    """Create comprehensive statistical analysis"""
    logger.info("Creating statistical analysis...")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Statistical Analysis of Framework Performance', fontsize=16, fontweight='bold')
    
    # 1. Performance distribution comparison
    ax1 = axes[0, 0]
    for app in df['application_name'].unique():
        app_data = df[df['application_name'] == app]['execution_time']
        ax1.hist(app_data, alpha=0.6, label=app, bins=15, density=True)
    
    ax1.set_title('Performance Distribution Comparison')
    ax1.set_xlabel('Execution Time (seconds)')
    ax1.set_ylabel('Density')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Performance consistency analysis
    ax2 = axes[0, 1]
    cv_data = df.groupby('application_name')['execution_time'].agg(['mean', 'std']).round(3)
    cv_data['cv'] = (cv_data['std'] / cv_data['mean'] * 100).sort_values(ascending=True)
    
    bars = ax2.barh(cv_data['cv'].index, cv_data['cv'].values, color='purple', alpha=0.8)
    ax2.set_title('Performance Consistency (Coefficient of Variation)')
    ax2.set_xlabel('CV (%) - Lower is more consistent')
    
    for bar in bars:
        width = bar.get_width()
        ax2.text(width + 0.5, bar.get_y() + bar.get_height()/2, f'{width:.1f}%', 
                ha='left', va='center', fontweight='bold')
    
    # 3. Performance correlation analysis
    ax3 = axes[1, 0]
    # Create correlation matrix for different test types
    test_types = ['DOM', 'CPU', 'Memory', 'Network', 'Animation']
    correlation_data = []
    
    for app in df['application_name'].unique():
        app_data = df[df['application_name'] == app]
        correlations = []
        for test_type in test_types:
            type_data = app_data[app_data['test_name'].str.contains(test_type, case=False)]
            if len(type_data) > 1:
                # Calculate correlation with test index
                correlations.append(type_data['execution_time'].corr(pd.Series(range(len(type_data)))))
            else:
                correlations.append(0)
        correlation_data.append(correlations)
    
    if correlation_data:
        correlation_df = pd.DataFrame(correlation_data, index=df['application_name'].unique(), columns=test_types)
        sns.heatmap(correlation_df, annot=True, fmt='.2f', cmap='RdBu_r', ax=ax3, center=0)
        ax3.set_title('Performance Correlation Analysis')
        ax3.set_xlabel('Test Type')
        ax3.set_ylabel('Framework')
    
    # 4. Performance outliers analysis
    ax4 = axes[1, 1]
    outlier_data = []
    labels = []
    
    for app in df['application_name'].unique():
        app_data = df[df['application_name'] == app]['execution_time']
        Q1 = app_data.quantile(0.25)
        Q3 = app_data.quantile(0.75)
        IQR = Q3 - Q1
        outliers = app_data[(app_data < Q1 - 1.5 * IQR) | (app_data > Q3 + 1.5 * IQR)]
        outlier_percentage = (len(outliers) / len(app_data)) * 100
        outlier_data.append(outlier_percentage)
        labels.append(app)
    
    bars = ax4.bar(labels, outlier_data, color='red', alpha=0.8)
    ax4.set_title('Performance Outliers Analysis')
    ax4.set_xlabel('Framework')
    ax4.set_ylabel('Outlier Percentage (%)')
    ax4.tick_params(axis='x', rotation=45)
    
    for bar in bars:
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'statistical_analysis_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()

def create_load_testing_analysis(df, timestamp):
    """Create load testing and stress analysis"""
    logger.info("Creating load testing analysis...")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Load Testing and Stress Analysis', fontsize=16, fontweight='bold')
    
    # 1. Performance under different test loads
    ax1 = axes[0, 0]
    # Simulate different load levels by grouping tests
    load_levels = ['Light', 'Medium', 'Heavy']
    load_performance = {}
    
    for app in df['application_name'].unique():
        app_data = df[df['application_name'] == app]
        # Divide tests into load levels based on execution time
        sorted_tests = app_data.sort_values('execution_time')
        n = len(sorted_tests)
        light_load = sorted_tests.head(n//3)['execution_time'].mean()
        medium_load = sorted_tests.iloc[n//3:2*n//3]['execution_time'].mean()
        heavy_load = sorted_tests.tail(n//3)['execution_time'].mean()
        
        load_performance[app] = [light_load, medium_load, heavy_load]
    
    if load_performance:
        load_df = pd.DataFrame(load_performance, index=load_levels).T
        load_df.plot(kind='bar', ax=ax1, alpha=0.8)
        ax1.set_title('Performance Under Different Load Levels')
        ax1.set_xlabel('Framework')
        ax1.set_ylabel('Average Execution Time (seconds)')
        ax1.legend(title='Load Level')
        ax1.tick_params(axis='x', rotation=45)
    
    # 2. Performance degradation analysis
    ax2 = axes[0, 1]
    degradation_data = []
    labels = []
    
    for app in df['application_name'].unique():
        app_data = df[df['application_name'] == app]
        if len(app_data) > 1:
            # Calculate performance degradation over time (test sequence)
            sorted_data = app_data.sort_values('timestamp')
            first_half = sorted_data.head(len(sorted_data)//2)['execution_time'].mean()
            second_half = sorted_data.tail(len(sorted_data)//2)['execution_time'].mean()
            
            if first_half > 0:
                degradation = ((second_half - first_half) / first_half) * 100
                degradation_data.append(degradation)
                labels.append(app)
    
    if degradation_data:
        bars = ax2.bar(labels, degradation_data, color='orange', alpha=0.8)
        ax2.set_title('Performance Degradation Analysis')
        ax2.set_xlabel('Framework')
        ax2.set_ylabel('Performance Degradation (%)')
        ax2.tick_params(axis='x', rotation=45)
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
    
    # 3. Resource utilization efficiency
    ax3 = axes[1, 0]
    efficiency_data = []
    labels = []
    
    for app in df['application_name'].unique():
        app_data = df[df['application_name'] == app]
        # Calculate efficiency as inverse of execution time weighted by success rate
        success_rate = app_data['success'].mean()
        avg_time = app_data['execution_time'].mean()
        efficiency = (success_rate / avg_time) * 1000  # Scale factor
        efficiency_data.append(efficiency)
        labels.append(app)
    
    bars = ax3.bar(labels, efficiency_data, color='green', alpha=0.8)
    ax3.set_title('Resource Utilization Efficiency')
    ax3.set_xlabel('Framework')
    ax3.set_ylabel('Efficiency Score (Higher is Better)')
    ax3.tick_params(axis='x', rotation=45)
    
    for bar in bars:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{height:.1f}', ha='center', va='bottom', fontweight='bold')
    
    # 4. Stability analysis
    ax4 = axes[1, 1]
    stability_data = []
    labels = []
    
    for app in df['application_name'].unique():
        app_data = df[df['application_name'] == app]
        # Calculate stability as success rate minus coefficient of variation
        success_rate = app_data['success'].mean() * 100
        cv = (app_data['execution_time'].std() / app_data['execution_time'].mean()) * 100
        stability = success_rate - cv
        stability_data.append(stability)
        labels.append(app)
    
    bars = ax4.bar(labels, stability_data, color='blue', alpha=0.8)
    ax4.set_title('Framework Stability Score')
    ax4.set_xlabel('Framework')
    ax4.set_ylabel('Stability Score (Higher is Better)')
    ax4.tick_params(axis='x', rotation=45)
    
    for bar in bars:
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{height:.1f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'load_testing_analysis_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()

def measure_bundle_sizes():
    """Measure actual bundle sizes from all project directories"""
    logger.info("Measuring actual bundle sizes from project directories...")
    
    bundle_data = {}
    project_dirs = {
        'React CSR': 'react',
        'Next.js SSR': 'nextjs', 
        'Angular CSR': 'angular',
        'Angular SSR': 'angular-ssr'
    }
    
    for framework, project_dir in project_dirs.items():
        try:
            # Next.js uses .next folder, others use dist
            if framework == 'Next.js SSR':
                dist_path = Path(project_dir) / '.next'
            else:
                dist_path = Path(project_dir) / 'dist'
                
            if not dist_path.exists():
                logger.warning(f"Build directory not found for {framework}, building...")
                build_project(project_dir)
            
            if dist_path.exists():
                bundle_size = calculate_bundle_size(dist_path)
                gzip_size = calculate_gzip_size(dist_path)
                bundle_data[framework] = {
                    'bundle_size': bundle_size,
                    'gzip_size': gzip_size,
                    'compression_ratio': ((bundle_size - gzip_size) / bundle_size * 100) if bundle_size > 0 else 0
                }
                logger.info(f"{framework}: Bundle={bundle_size}KB, Gzip={gzip_size}KB, Compression={bundle_data[framework]['compression_ratio']:.1f}%")
            else:
                logger.error(f"Could not build {framework}")
                bundle_data[framework] = {'bundle_size': 0, 'gzip_size': 0, 'compression_ratio': 0}
                
        except Exception as e:
            logger.error(f"Error measuring bundle size for {framework}: {e}")
            bundle_data[framework] = {'bundle_size': 0, 'gzip_size': 0, 'compression_ratio': 0}
    
    return bundle_data

def build_project(project_dir):
    """Build a project to generate dist files"""
    try:
        if project_dir == 'react':
            subprocess.run(['npm', 'run', 'build'], cwd=project_dir, check=True, capture_output=True)
        elif project_dir == 'nextjs':
            subprocess.run(['npm', 'run', 'build'], cwd=project_dir, check=True, capture_output=True)
        elif project_dir in ['angular', 'angular-ssr']:
            subprocess.run(['npm', 'run', 'build'], cwd=project_dir, check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        logger.error(f"Build failed for {project_dir}: {e}")

def calculate_bundle_size(dist_path):
    """Calculate total bundle size in KB"""
    total_size = 0
    try:
        for file_path in dist_path.rglob('*'):
            if file_path.is_file() and file_path.suffix in ['.js', '.css', '.html']:
                total_size += file_path.stat().st_size
        return total_size / 1024  # Convert to KB
    except Exception as e:
        logger.error(f"Error calculating bundle size: {e}")
        return 0

def calculate_gzip_size(dist_path):
    """Calculate gzipped bundle size in KB"""
    total_gzip_size = 0
    try:
        for file_path in dist_path.rglob('*'):
            if file_path.is_file() and file_path.suffix in ['.js', '.css', '.html']:
                with open(file_path, 'rb') as f:
                    content = f.read()
                    gzipped = gzip.compress(content)
                    total_gzip_size += len(gzipped)
        return total_gzip_size / 1024  # Convert to KB
    except Exception as e:
        logger.error(f"Error calculating gzip size: {e}")
        return 0

def create_bundle_size_analysis(df, timestamp):
    """Create bundle size and optimization analysis"""
    logger.info("Creating bundle size analysis...")
    
    results_folder = ensure_results_folder()
    
    # Measure actual bundle sizes from project directories
    bundle_data = measure_bundle_sizes()
    
    # Extract data from measurements
    frameworks = list(bundle_data.keys())
    bundle_sizes = [bundle_data[fw]['bundle_size'] for fw in frameworks]
    gzip_sizes = [bundle_data[fw]['gzip_size'] for fw in frameworks]
    compression_ratios = [bundle_data[fw]['compression_ratio'] for fw in frameworks]
    
    # 1. Bundle size comparison
    fig, ax = plt.subplots(figsize=(12, 8))
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
    bars = ax.bar(frameworks, bundle_sizes, color=colors[:len(frameworks)], 
                   alpha=0.8, edgecolor='black', linewidth=0.5)
    ax.set_title(translate_to_polish('Bundle Size Comparison'), fontweight='bold', fontsize=16)
    ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
    ax.set_ylabel(translate_to_polish('Bundle Size (KB)'), fontsize=14)
    ax.tick_params(axis='x', rotation=45, ha='right', labelsize=12)
    ax.grid(True, alpha=0.3, axis='y')
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                f'{height:.1f}KB', ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'bundle_size_comparison_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. Gzip compression efficiency
    fig, ax = plt.subplots(figsize=(12, 8))
    bars = ax.bar(frameworks, compression_ratios, color=colors[:len(frameworks)], 
                   alpha=0.8, edgecolor='black', linewidth=0.5)
    ax.set_title(translate_to_polish('Gzip Compression Efficiency'), fontweight='bold', fontsize=16)
    ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
    ax.set_ylabel(translate_to_polish('Compression Ratio (%)'), fontsize=14)
    ax.tick_params(axis='x', rotation=45, ha='right', labelsize=12)
    ax.grid(True, alpha=0.3, axis='y')
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'gzip_compression_efficiency_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 3. Performance vs Bundle Size correlation
    performance_data = df.groupby('application_name')['execution_time'].mean()
    
    # Match frameworks with bundle sizes
    performance_vs_bundle = []
    bundle_vs_performance = []
    
    for i, framework in enumerate(frameworks):
        if framework in performance_data.index:
            performance_vs_bundle.append(performance_data[framework])
            bundle_vs_performance.append(bundle_sizes[i])
    
    if performance_vs_bundle:
        fig, ax = plt.subplots(figsize=(12, 8))
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
        for i, (bundle_size, perf_time) in enumerate(zip(bundle_vs_performance, performance_vs_bundle)):
            ax.scatter(bundle_size, perf_time, s=150, alpha=0.8, 
                       color=colors[i % len(colors)], edgecolor='black', linewidth=1)
            ax.annotate(frameworks[i], (bundle_size, perf_time),
                        xytext=(5, 5), textcoords='offset points', fontsize=12, fontweight='bold')
        
        ax.set_xlabel(translate_to_polish('Bundle Size (KB)'), fontsize=14)
        ax.set_ylabel(translate_to_polish('Average Execution Time (seconds)'), fontsize=14)
        ax.set_title(translate_to_polish('Performance vs Bundle Size Correlation'), fontweight='bold', fontsize=16)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(results_folder, f'performance_vs_bundle_size_{timestamp}.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    # 4. Bundle size vs Gzip size comparison
    fig, ax = plt.subplots(figsize=(12, 8))
    x = np.arange(len(frameworks))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, bundle_sizes, width, 
                     label=translate_to_polish('Original Size'), 
                     color='#3498db', alpha=0.8, edgecolor='black', linewidth=0.5)
    bars2 = ax.bar(x + width/2, gzip_sizes, width, 
                     label=translate_to_polish('Gzipped Size'), 
                     color='#e74c3c', alpha=0.8, edgecolor='black', linewidth=0.5)
    
    ax.set_title(translate_to_polish('Bundle Size vs Gzip Size'), fontweight='bold', fontsize=16)
    ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
    ax.set_ylabel(translate_to_polish('Size (KB)'), fontsize=14)
    ax.set_xticks(x)
    ax.set_xticklabels(frameworks, rotation=45, ha='right', fontsize=12)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{height:.1f}KB', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'bundle_vs_gzip_size_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # Save bundle size data to JSON for later use
    bundle_data_file = os.path.join(results_folder, f'bundle_size_data_{timestamp}.json')
    with open(bundle_data_file, 'w') as f:
        json.dump(bundle_data, f, indent=2)
    logger.info(f"Bundle size data saved to {bundle_data_file}")

def create_comprehensive_summary(df, timestamp):
    """Create comprehensive summary dashboard"""
    logger.info("Creating comprehensive summary...")
    
    results_folder = ensure_results_folder()
    
    # 1. Overall performance summary
    summary_data = df.groupby('application_name').agg({
        'execution_time': ['mean', 'std'],
        'success': 'mean'
    }).round(3)
    
    summary_data.columns = ['Avg_Time', 'Std_Time', 'Success_Rate']
    summary_data = summary_data.sort_values('Avg_Time')
    
    fig, ax = plt.subplots(figsize=(12, 8))
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
    bars = ax.bar(range(len(summary_data)), summary_data['Avg_Time'], 
                   yerr=summary_data['Std_Time'], capsize=5, alpha=0.8, 
                   color=colors[:len(summary_data)], edgecolor='black', linewidth=0.5)
    ax.set_title(translate_to_polish('Overall Performance Summary'), fontweight='bold', fontsize=16)
    ax.set_xlabel(translate_to_polish('Framework Rank'), fontsize=14)
    ax.set_ylabel(translate_to_polish('Average Execution Time (seconds)'), fontsize=14)
    ax.set_xticks(range(len(summary_data)))
    ax.set_xticklabels([f'{i+1}st' if i == 0 else f'{i+1}nd' if i == 1 else f'{i+1}rd' if i == 2 else f'{i+1}th' 
                         for i in range(len(summary_data))], fontsize=12)
    ax.grid(True, alpha=0.3, axis='y')
    
    for i, bar in enumerate(bars):
        height = bar.get_height()
        success_rate = summary_data.iloc[i]['Success_Rate'] * 100
        ax.text(bar.get_x() + bar.get_width()/2., height + summary_data.iloc[i]['Std_Time'] + 0.01,
                f'{summary_data.index[i]}\n{height:.3f}s\n{success_rate:.1f}%', 
                ha='center', va='bottom', fontweight='bold', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'overall_performance_summary_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. Performance by rendering type
    csr_frameworks = ['React CSR', 'Angular CSR']
    ssr_frameworks = ['Next.js SSR', 'Angular SSR']
    
    csr_performance = df[df['application_name'].isin(csr_frameworks)]['execution_time'].mean()
    ssr_performance = df[df['application_name'].isin(ssr_frameworks)]['execution_time'].mean()
    
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = ['#3498db', '#e74c3c']
    bars = ax.bar(['CSR', 'SSR'], [csr_performance, ssr_performance], 
                   color=colors, alpha=0.8, edgecolor='black', linewidth=0.5)
    ax.set_title(translate_to_polish('Performance by Rendering Type'), fontweight='bold', fontsize=16)
    ax.set_ylabel(translate_to_polish('Average Execution Time (seconds)'), fontsize=14)
    ax.grid(True, alpha=0.3, axis='y')
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{height:.3f}s', ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_by_rendering_type_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 3. Test success rate comparison
    success_rates = df.groupby('application_name')['success'].mean() * 100
    success_rates = success_rates.sort_values(ascending=True)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    colors = ['#27ae60', '#e67e22', '#8e44ad', '#34495e']
    bars = ax.barh(success_rates.index, success_rates.values, 
                    color=colors[:len(success_rates)], alpha=0.8, edgecolor='black', linewidth=0.5)
    ax.set_title(translate_to_polish('Test Success Rate Comparison'), fontweight='bold', fontsize=16)
    ax.set_xlabel(translate_to_polish('Success Rate (%)'), fontsize=14)
    ax.set_xlim(0, 100)
    ax.grid(True, alpha=0.3, axis='x')
    
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 1, bar.get_y() + bar.get_height()/2, f'{width:.1f}%', 
                ha='left', va='center', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'success_rate_comparison_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 4. Performance consistency ranking
    consistency_data = df.groupby('application_name')['execution_time'].agg(['mean', 'std']).round(3)
    consistency_data['cv'] = (consistency_data['std'] / consistency_data['mean'] * 100).sort_values(ascending=True)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    colors = ['#e74c3c', '#f39c12', '#3498db', '#2ecc71']
    bars = ax.barh(consistency_data['cv'].index, consistency_data['cv'].values, 
                    color=colors[:len(consistency_data['cv'])], alpha=0.8, edgecolor='black', linewidth=0.5)
    ax.set_title(translate_to_polish('Performance Consistency Ranking'), fontweight='bold', fontsize=16)
    ax.set_xlabel(translate_to_polish('Coefficient of Variation (%) - Lower is Better'), fontsize=14)
    ax.grid(True, alpha=0.3, axis='x')
    
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.5, bar.get_y() + bar.get_height()/2, f'{width:.1f}%', 
                ha='left', va='center', fontweight='bold', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(results_folder, f'performance_consistency_ranking_{timestamp}.png'), dpi=300, bbox_inches='tight')
    plt.close()

def is_memory_test(test_name: str) -> bool:
    """Check if test is a memory-related test that might cause issues"""
    memory_tests = [
        'Memory Usage Check',
        'Object Creation', 
        'Memory Leak Test',
        'IndexedDB',
        'WebGL',
        'WebGL Operations',
        'WebSocket Operations',
        'Service Worker Operations',
        'Canvas Rendering',
        'Canvas Operations',
        'Image Processing',
        'Video Processing',
        'Audio Processing',
        'Data Processing',
        'Virtual Scrolling',
        'List Rendering',
        'check-memory',
        'create-objects',
        'simulate-memory-leak',
        'simulate-indexeddb',
        'simulate-webgl',
        'test-canvas-rendering',
        'test-canvas',
        'test-webgl',
        'process-image',
        'test-audio',
        'test-video',
        'process-large-dataset',
        'test-virtual-scrolling',
        'test-list-rendering'
    ]
    return any(memory_test in test_name for memory_test in memory_tests)

def reset_application_after_memory_test(driver, app_config: dict) -> bool:
    """Reset application after memory leak tests with enhanced memory management"""
    try:
        logger.info(f"🔄 Resetting {app_config['name']} after memory leak test...")
        
        # Check memory usage before reset
        memory_before = check_memory_usage(driver)
        
        # Clear browser cache and cookies to ensure clean state
        driver.delete_all_cookies()
        
        # Clear browser storage
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")
        
        # Force garbage collection
        driver.execute_script("if (window.gc) window.gc();")
        
        # Navigate to a blank page first to clear any state
        driver.get("about:blank")
        time.sleep(3)  # Increased wait time
        
        # Force garbage collection again
        driver.execute_script("if (window.gc) window.gc();")
        
        # Navigate to the application URL
        driver.get(app_config['url'])
        
        # Wait for page to load with timeout
        try:
            WebDriverWait(driver, 30).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
        except TimeoutException:
            logger.error(f"❌ Timeout waiting for {app_config['name']} to load after reset")
            return False
        
        # Additional wait for app to fully initialize
        time.sleep(5)
        
        # Check memory usage after reset
        memory_after = check_memory_usage(driver)
        
        # Wait for test buttons to be available again
        try:
            WebDriverWait(driver, 15).until(
                lambda d: len(d.find_elements(By.CSS_SELECTOR, "#add-simple-elements")) > 0
            )
            logger.info(f"✅ {app_config['name']} reset successfully")
            return True
        except TimeoutException:
            logger.warning(f"⚠️  {app_config['name']} reset but test buttons not found")
            return False
            
    except Exception as e:
        logger.error(f"❌ Failed to reset {app_config['name']}: {str(e)}")
        return False

def check_memory_usage(driver) -> dict:
    """Check current memory usage and force garbage collection"""
    try:
        memory_info = driver.execute_script("""
            if (window.performance && window.performance.memory) {
                return {
                    usedJSHeapSize: window.performance.memory.usedJSHeapSize,
                    totalJSHeapSize: window.performance.memory.totalJSHeapSize,
                    jsHeapSizeLimit: window.performance.memory.jsHeapSizeLimit
                };
            }
            return null;
        """)
        
        if memory_info:
            used_mb = memory_info['usedJSHeapSize'] / (1024 * 1024)
            total_mb = memory_info['totalJSHeapSize'] / (1024 * 1024)
            limit_mb = memory_info['jsHeapSizeLimit'] / (1024 * 1024)
            
            logger.info(f"Memory usage: {used_mb:.1f}MB / {total_mb:.1f}MB (limit: {limit_mb:.1f}MB)")
            
            # Force garbage collection if memory usage is high
            if used_mb > total_mb * 0.8:  # If using more than 80% of heap
                logger.warning(f"⚠️  High memory usage detected ({used_mb:.1f}MB), forcing garbage collection")
                driver.execute_script("if (window.gc) window.gc();")
                
            return {
                'used_mb': used_mb,
                'total_mb': total_mb,
                'limit_mb': limit_mb,
                'usage_percentage': (used_mb / total_mb) * 100 if total_mb > 0 else 0
            }
    except Exception as e:
        logger.warning(f"Could not check memory usage: {str(e)}")
    
    return {}

def prepare_for_memory_test(driver, test_config: dict) -> bool:
    """Prepare the browser for memory-intensive tests"""
    try:
        logger.info(f"🔧 Preparing browser for memory test: {test_config['name']}")
        
        # Check current memory usage
        memory_info = check_memory_usage(driver)
        
        # Force garbage collection
        driver.execute_script("if (window.gc) window.gc();")
        
        # Clear any existing memory-intensive operations
        driver.execute_script("""
            // Clear any existing WebGL contexts
            if (window.WebGLRenderingContext) {
                var canvas = document.createElement('canvas');
                var gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
                if (gl) {
                    gl.getExtension('WEBGL_lose_context').loseContext();
                }
            }
            
            // Clear any existing audio contexts
            if (window.AudioContext) {
                try {
                    var audioContext = new AudioContext();
                    audioContext.close();
                } catch(e) {}
            }
            
            // Clear any existing video elements
            var videos = document.querySelectorAll('video');
            videos.forEach(function(video) {
                video.pause();
                video.src = '';
                video.load();
            });
            
            // Force garbage collection
            if (window.gc) window.gc();
        """)
        
        # Wait a moment for cleanup
        time.sleep(1)
        
        # Check memory again after cleanup
        memory_after = check_memory_usage(driver)
        
        logger.info(f"✅ Browser prepared for memory test: {test_config['name']}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to prepare browser for memory test: {str(e)}")
        return False

def is_browser_responsive(driver) -> bool:
    """Check if the browser is still responsive"""
    try:
        # Try to execute a simple script
        driver.execute_script("return document.readyState;")
        return True
    except Exception as e:
        logger.warning(f"Browser not responsive: {str(e)}")
        return False

def handle_browser_crash(driver) -> bool:
    """Handle browser crash by restarting the WebDriver"""
    try:
        logger.warning("🔄 Browser appears to have crashed, restarting WebDriver...")
        driver.quit()
        time.sleep(3)  # Longer wait for crash recovery
        
        # Recreate driver
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        # Memory management options
        chrome_options.add_argument('--max_old_space_size=4096')
        chrome_options.add_argument('--disable-background-timer-throttling')
        chrome_options.add_argument('--disable-backgrounding-occluded-windows')
        chrome_options.add_argument('--disable-renderer-backgrounding')
        chrome_options.add_argument('--disable-features=TranslateUI')
        chrome_options.add_argument('--disable-ipc-flooding-protection')
        
        new_driver = webdriver.Chrome(options=chrome_options)
        
        # Force garbage collection on startup
        try:
            new_driver.execute_script("if (window.gc) window.gc();")
        except:
            pass
            
        return new_driver
    except Exception as e:
        logger.error(f"❌ Failed to restart WebDriver after crash: {str(e)}")
        return None

def check_port_availability(port):
    """Check if a port is available/occupied"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            result = s.connect_ex(('localhost', port))
            return result == 0  # True if port is in use
    except:
        return False

def detect_running_processes():
    """Detect running application processes and their ports"""
    logger.info("🔍 Detecting running application processes...")
    
    running_processes = {}
    
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            process_info = proc.info
            cmdline = process_info['cmdline']
            
            if not cmdline:
                continue
                
            cmd_str = ' '.join(cmdline).lower()
            
            # Detect React/Vite process
            if 'vite' in cmd_str or ('react' in cmd_str and 'dev' in cmd_str):
                port = extract_port_from_cmdline(cmdline)
                if port:
                    running_processes['react'] = {'port': port, 'pid': process_info['pid']}
                    logger.info(f"✅ Detected React/Vite process on port {port}")
            
            # Detect Next.js process
            elif 'next' in cmd_str and 'dev' in cmd_str:
                port = extract_port_from_cmdline(cmdline)
                if port:
                    running_processes['nextjs'] = {'port': port, 'pid': process_info['pid']}
                    logger.info(f"✅ Detected Next.js process on port {port}")
            
            # Detect Angular process
            elif 'ng' in cmd_str and 'serve' in cmd_str:
                port = extract_port_from_cmdline(cmdline)
                if port:
                    running_processes['angular'] = {'port': port, 'pid': process_info['pid']}
                    logger.info(f"✅ Detected Angular process on port {port}")
            
            # Detect Angular SSR process
            elif 'ng' in cmd_str and 'serve:ssr' in cmd_str:
                port = extract_port_from_cmdline(cmdline)
                if port:
                    running_processes['angular-ssr'] = {'port': port, 'pid': process_info['pid']}
                    logger.info(f"✅ Detected Angular SSR process on port {port}")
                    
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    return running_processes

def extract_port_from_cmdline(cmdline):
    """Extract port number from command line arguments"""
    for i, arg in enumerate(cmdline):
        if arg in ['--port', '-p', '--host'] and i + 1 < len(cmdline):
            try:
                return int(cmdline[i + 1])
            except ValueError:
                continue
        elif ':' in arg and arg.split(':')[-1].isdigit():
            try:
                return int(arg.split(':')[-1])
            except ValueError:
                continue
    return None

def detect_application_ports():
    """Dynamically detect which applications are running on which ports"""
    logger.info("🔍 Detecting application ports...")
    
    # First try to detect from running processes
    running_processes = detect_running_processes()
    
    detected_apps = {}
    
    # Add detected processes
    for app_name, process_info in running_processes.items():
        app_config = {
            'url': f'http://localhost:{process_info["port"]}',
            'name': get_app_display_name(app_name),
            'port': process_info['port']
        }
        detected_apps[app_name] = app_config
        logger.info(f"✅ Detected {app_config['name']} on port {process_info['port']} (from process)")
    
    # Fallback to port scanning for missing applications
    port_configs = {
        'react': [5173, 3000, 8080, 4173],  # Vite default + alternatives
        'nextjs': [3000, 3001, 8080, 4000],  # Next.js default + alternatives
        'angular': [4200, 4201, 8080, 4000],  # Angular default + alternatives
        'angular-ssr': [4000, 4200, 8080, 3000]  # Angular SSR default + alternatives
    }
    
    for app_name, possible_ports in port_configs.items():
        if app_name in detected_apps:
            continue  # Already detected from process
            
        for port in possible_ports:
            if check_port_availability(port):
                app_config = {
                    'url': f'http://localhost:{port}',
                    'name': get_app_display_name(app_name),
                    'port': port
                }
                detected_apps[app_name] = app_config
                logger.info(f"✅ Detected {app_config['name']} on port {port} (from port scan)")
                break
        else:
            logger.warning(f"⚠️  {get_app_display_name(app_name)} not detected on any expected port")
    
    return detected_apps

def get_app_display_name(app_key):
    """Get display name for application"""
    display_names = {
        'react': 'React CSR',
        'nextjs': 'Next.js SSR', 
        'angular': 'Angular CSR',
        'angular-ssr': 'Angular SSR'
    }
    return display_names.get(app_key, app_key)

def check_application_health(url, timeout=10):
    """Check if application is healthy and responding"""
    try:
        response = requests.get(url, timeout=timeout)
        return response.status_code == 200
    except:
        return False

def run_tests_with_memory_reset(runs_per_test: int = 5):
    """Run tests with automatic reset after memory tests and timeout handling"""
    logger.info("🧪 Running tests with memory leak protection and timeout handling...")
    
    # Dynamically detect running applications
    applications = detect_application_ports()
    
    if not applications:
        logger.error("❌ No applications detected. Please start at least one application.")
        logger.info("💡 Expected applications:")
        logger.info("   - React: npm run dev (port 5173)")
        logger.info("   - Next.js: npm run dev (port 3000)")
        logger.info("   - Angular: npm start (port 4200)")
        logger.info("   - Angular SSR: npm start (port 4000)")
        return
    
    logger.info(f"✅ Detected {len(applications)} running applications")
    
    # Get optimal Chrome configuration based on system resources
    chrome_config = get_optimal_chrome_config()
    timeouts = get_optimal_timeouts()
    
    logger.info(f"⚙️  Chrome config: {chrome_config['memory_limit_mb']}MB memory, {chrome_config['window_width']}x{chrome_config['window_height']} window")
    logger.info(f"⏱️  Timeouts: {timeouts['page_load']}s page load, {timeouts['memory_test']}s memory tests")
    
    # Setup Chrome driver with dynamic memory management
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument(f'--window-size={chrome_config["window_width"]},{chrome_config["window_height"]}')
    
    # Dynamic memory management options based on system resources
    chrome_options.add_argument(f'--max_old_space_size={chrome_config["memory_limit_mb"]}')
    chrome_options.add_argument('--disable-background-timer-throttling')
    chrome_options.add_argument('--disable-backgrounding-occluded-windows')
    chrome_options.add_argument('--disable-renderer-backgrounding')
    chrome_options.add_argument('--disable-features=TranslateUI')
    chrome_options.add_argument('--disable-ipc-flooding-protection')
    
    driver = webdriver.Chrome(options=chrome_options)
    
    # Force garbage collection on startup
    try:
        driver.execute_script("if (window.gc) window.gc();")
    except:
        pass
    
    try:
        for app_key, app_config in applications.items():
            logger.info(f"Testing application: {app_config['name']}")
            
            # Check application health before testing
            if not check_application_health(app_config['url']):
                logger.warning(f"⚠️  {app_config['name']} is not responding, skipping...")
                continue
            
            # Navigate to application
            driver.get(app_config['url'])
            
            # Wait for page to load with dynamic timeout
            try:
                WebDriverWait(driver, timeouts['page_load']).until(
                    lambda d: d.execute_script("return document.readyState") == "complete"
                )
                time.sleep(5)
            except TimeoutException:
                logger.error(f"❌ Timeout waiting for {app_config['name']} to load after {timeouts['page_load']}s")
                continue
            
            # Check if test buttons are available with dynamic timeout
            try:
                WebDriverWait(driver, timeouts['element_wait']).until(
                    lambda d: len(d.find_elements(By.CSS_SELECTOR, "#add-simple-elements")) > 0
                )
                logger.info(f"✅ {app_config['name']} is ready for testing")
            except TimeoutException:
                logger.warning(f"⚠️  {app_config['name']} test buttons not found after {timeouts['element_wait']}s, skipping...")
                continue
            
            # Run a few basic tests to verify functionality
            test_buttons = [
                {'name': 'Add Simple Elements', 'id': 'add-simple-elements'},
                {'name': 'Array Operations', 'id': 'test-array-operations'},
                {'name': 'Memory Usage Check', 'id': 'check-memory'},
                {'name': 'Memory Leak Test', 'id': 'simulate-memory-leak'}
            ]
            
            for test in test_buttons:
                try:
                    logger.info(f"  Testing: {test['name']}")
                    
                    # Check if browser is responsive
                    if not is_browser_responsive(driver):
                        logger.warning(f"    ⚠️  Browser not responsive, restarting...")
                        new_driver = handle_browser_crash(driver)
                        if new_driver:
                            driver = new_driver
                            logger.info("Browser restarted")
                    
                    # For memory tests, add dynamic timeout protection
                    if is_memory_test(test['name']):
                        timeout_seconds = timeouts['memory_test']
                        logger.info(f"    ⏱️  Memory test detected, setting {timeout_seconds}s timeout")
                    else:
                        timeout_seconds = timeouts['regular_test']
                        logger.info(f"    ⏱️  Regular test, setting {timeout_seconds}s timeout")
                    
                    # Find and click test button with dynamic timeout
                    button = WebDriverWait(driver, timeout_seconds).until(
                        EC.element_to_be_clickable((By.ID, test['id']))
                    )
                    
                    # Prepare for memory test if needed
                    if is_memory_test(test['name']):
                        if not prepare_for_memory_test(driver, test):
                            logger.warning(f"    ⚠️  Could not prepare for memory test, skipping...")
                            continue
                    
                    # Click button and wait for completion
                    button.click()
                    
                    # Wait for test completion with appropriate timeout
                    try:
                        WebDriverWait(driver, timeout_seconds).until(
                            lambda d: d.execute_script("return !document.querySelector('.loading')") or True
                        )
                        time.sleep(2)  # Additional wait for UI updates
                        
                        # Check memory usage after memory tests
                        if is_memory_test(test['name']):
                            memory_info = check_memory_usage(driver)
                            logger.info(f"    📊 Memory after {test['name']}: {memory_info}")
                        
                        # Collect real performance metrics for all tests
                        try:
                            real_metrics = collect_real_performance_metrics(driver, test['name'])
                            logger.info(f"    📊 Real metrics collected for {test['name']}")
                            # Store metrics for later use in results
                            if not hasattr(driver, 'collected_metrics'):
                                driver.collected_metrics = {}
                            driver.collected_metrics[test['name']] = real_metrics
                        except Exception as e:
                            logger.warning(f"    ⚠️  Could not collect real metrics for {test['name']}: {str(e)}")
                        
                        logger.info(f"    ✅ Test completed: {test['name']}")
                        
                    except TimeoutException:
                        logger.warning(f"    ⚠️  Test {test['name']} timed out after {timeout_seconds}s")
                        continue
                        
                except Exception as e:
                    logger.error(f"    ❌ Failed to click button {test['id']}: {str(e)}")
                    
                    # Check for frame detachment
                    if "target frame detached" in str(e).lower():
                        logger.error("    Target frame detached error detected")
                        new_driver = handle_browser_crash(driver)
                        if new_driver:
                            driver = new_driver
                            logger.info("Browser restarted after frame detachment")
                
                # Try to reset if it's a memory test
                if is_memory_test(test['name']):
                    logger.info(f"    🔄 Attempting to reset crashed {app_config['name']}...")
                    try:
                        reset_application_after_memory_test(driver, app_config)
                    except:
                        logger.error(f"    ❌ Failed to reset {app_config['name']} after crash")
            
            logger.info(f"✅ Completed testing {app_config['name']}")
            
    finally:
        driver.quit()
    
    logger.info("🎉 All tests completed with memory leak protection and timeout handling!")

def detect_system_resources():
    """Dynamically detect system resources for optimal configuration"""
    logger.info("🔍 Detecting system resources...")
    
    # Get available memory
    memory = psutil.virtual_memory()
    available_gb = memory.available / (1024**3)
    
    # Get CPU count
    cpu_count = psutil.cpu_count()
    
    # Get screen resolution (if possible)
    try:
        import tkinter as tk
        root = tk.Tk()
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        root.destroy()
    except:
        screen_width, screen_height = 1920, 1080  # fallback
    
    logger.info(f"💻 System resources: {available_gb:.1f}GB RAM, {cpu_count} CPUs, {screen_width}x{screen_height}")
    
    return {
        'available_memory_gb': available_gb,
        'cpu_count': cpu_count,
        'screen_width': screen_width,
        'screen_height': screen_height
    }

def get_optimal_chrome_config():
    """Get optimal Chrome configuration based on system resources"""
    resources = detect_system_resources()
    
    # Calculate optimal memory limit (use 25% of available memory, max 4GB)
    memory_limit = min(resources['available_memory_gb'] * 0.25, 4)
    memory_limit_mb = int(memory_limit * 1024)
    
    # Calculate optimal window size (use actual screen size or fallback)
    window_width = min(resources['screen_width'], 1920)
    window_height = min(resources['screen_height'], 1080)
    
    return {
        'memory_limit_mb': memory_limit_mb,
        'window_width': window_width,
        'window_height': window_height
    }

def get_optimal_timeouts():
    """Get optimal timeout values based on system performance"""
    resources = detect_system_resources()
    
    # Adjust timeouts based on system performance
    if resources['available_memory_gb'] < 4:
        # Low memory system - shorter timeouts
        return {
            'page_load': 30,
            'element_wait': 5,
            'memory_test': 120,  # 2 minutes
            'regular_test': 20
        }
    elif resources['available_memory_gb'] < 8:
        # Medium memory system
        return {
            'page_load': 45,
            'element_wait': 8,
            'memory_test': 180,  # 3 minutes
            'regular_test': 25
        }
    else:
        # High memory system - longer timeouts for thorough testing
        return {
            'page_load': 60,
            'element_wait': 10,
            'memory_test': 300,  # 5 minutes
            'regular_test': 30
        }

def get_adaptive_test_config():
    """Get adaptive test configuration based on system resources"""
    resources = detect_system_resources()
    
    # Adjust test parameters based on available memory
    if resources['available_memory_gb'] < 2:
        # Very low memory - minimal testing
        return {
            'runs_per_test': 2,
            'max_concurrent_tests': 1,
            'memory_test_duration': 60,
            'regular_test_duration': 15
        }
    elif resources['available_memory_gb'] < 4:
        # Low memory - reduced testing
        return {
            'runs_per_test': 3,
            'max_concurrent_tests': 1,
            'memory_test_duration': 120,
            'regular_test_duration': 20
        }
    elif resources['available_memory_gb'] < 8:
        # Medium memory - standard testing
        return {
            'runs_per_test': 5,
            'max_concurrent_tests': 2,
            'memory_test_duration': 180,
            'regular_test_duration': 30
        }
    else:
        # High memory - thorough testing
        return {
            'runs_per_test': 10,
            'max_concurrent_tests': 3,
            'memory_test_duration': 300,
            'regular_test_duration': 45
        }

def check_disk_space():
    """Check available disk space for test results"""
    try:
        disk_usage = psutil.disk_usage('.')
        available_gb = disk_usage.free / (1024**3)
        logger.info(f"💾 Available disk space: {available_gb:.1f}GB")
        
        if available_gb < 1:
            logger.warning("⚠️  Low disk space (< 1GB), test results may be limited")
            return False
        return True
    except:
        logger.warning("⚠️  Could not check disk space")
        return True  # Assume OK if we can't check

def check_network_connectivity():
    """Check network connectivity for external dependencies"""
    try:
        # Test connection to common development servers
        test_urls = [
            'http://localhost:3001',  # JSON Server
            'http://localhost:3000',  # Common dev server
            'http://localhost:4200'   # Angular dev server
        ]
        
        for url in test_urls:
            try:
                response = requests.get(url, timeout=2)
                if response.status_code == 200:
                    logger.info(f"✅ Network connectivity to {url} OK")
                    return True
            except:
                continue
        
        logger.warning("⚠️  No local development servers detected")
        return False
    except:
        logger.warning("⚠️  Could not check network connectivity")
        return True  # Assume OK if we can't check

def get_adaptive_chart_config(data_size=None):
    """Get adaptive chart configuration based on data size and system resources"""
    resources = detect_system_resources()
    
    # Base configuration
    config = {
        'dpi': 300,
        'bbox_inches': 'tight',
        'figsize_2x2': (16, 12),
        'figsize_3x3': (20, 16),
        'histogram_bins': 20,
        'alpha': 0.7
    }
    
    # Adjust based on available memory
    if resources['available_memory_gb'] < 4:
        # Low memory - smaller charts
        config.update({
            'dpi': 150,
            'figsize_2x2': (12, 9),
            'figsize_3x3': (16, 12),
            'histogram_bins': 15
        })
    elif resources['available_memory_gb'] > 16:
        # High memory - higher quality
        config.update({
            'dpi': 400,
            'figsize_2x2': (18, 14),
            'figsize_3x3': (24, 18),
            'histogram_bins': 30
        })
    
    # Adjust based on data size if provided
    if data_size:
        if data_size < 100:
            config['histogram_bins'] = min(10, data_size // 2)
        elif data_size > 1000:
            config['histogram_bins'] = min(50, data_size // 20)
    
    return config

def create_adaptive_figure(rows, cols, data_size=None):
    """Create figure with adaptive size based on system resources and data"""
    config = get_adaptive_chart_config(data_size)
    
    if rows == 2 and cols == 2:
        figsize = config['figsize_2x2']
    elif rows == 3 and cols == 3:
        figsize = config['figsize_3x3']
    else:
        # Calculate based on number of subplots
        figsize = (cols * 6, rows * 4)
    
    return plt.subplots(rows, cols, figsize=figsize)

def save_adaptive_figure(fig, filename, data_size=None):
    """Save figure with adaptive quality settings"""
    config = get_adaptive_chart_config(data_size)
    
    fig.savefig(
        filename, 
        dpi=config['dpi'], 
        bbox_inches=config['bbox_inches']
    )
    plt.close(fig)

def collect_real_performance_metrics(driver, test_name: str) -> dict:
    """Collect real performance metrics during test execution"""
    try:
        # Get browser performance metrics
        performance_metrics = driver.execute_script("""
            const performance = window.performance;
            const memory = performance.memory || {};
            const timing = performance.timing || {};
            const navigation = performance.navigation || {};
            
            return {
                // Memory metrics
                memory: {
                    usedJSHeapSize: memory.usedJSHeapSize || 0,
                    totalJSHeapSize: memory.totalJSHeapSize || 0,
                    jsHeapSizeLimit: memory.jsHeapSizeLimit || 0
                },
                
                // Navigation timing
                navigation: {
                    loadEventEnd: timing.loadEventEnd || 0,
                    domContentLoadedEventEnd: timing.domContentLoadedEventEnd || 0,
                    responseEnd: timing.responseEnd || 0,
                    requestStart: timing.requestStart || 0,
                    connectEnd: timing.connectEnd || 0,
                    connectStart: timing.connectStart || 0,
                    domainLookupEnd: timing.domainLookupEnd || 0,
                    domainLookupStart: timing.domainLookupStart || 0,
                    fetchStart: timing.fetchStart || 0,
                    redirectEnd: timing.redirectEnd || 0,
                    redirectStart: timing.redirectStart || 0,
                    responseStart: timing.responseStart || 0,
                    secureConnectionStart: timing.secureConnectionStart || 0,
                    unloadEventEnd: timing.unloadEventEnd || 0,
                    unloadEventStart: timing.unloadEventStart || 0
                },
                
                // Navigation info
                navigationInfo: {
                    type: navigation.type || 0,
                    redirectCount: navigation.redirectCount || 0
                },
                
                // Resource timing
                resources: performance.getEntriesByType('resource').map(resource => ({
                    name: resource.name,
                    entryType: resource.entryType,
                    startTime: resource.startTime,
                    duration: resource.duration,
                    initiatorType: resource.initiatorType,
                    transferSize: resource.transferSize || 0,
                    encodedBodySize: resource.encodedBodySize || 0,
                    decodedBodySize: resource.decodedBodySize || 0
                })),
                
                // Paint timing
                paint: performance.getEntriesByType('paint').map(paint => ({
                    name: paint.name,
                    startTime: paint.startTime,
                    duration: paint.duration
                })),
                
                // User timing marks
                marks: performance.getEntriesByType('mark').map(mark => ({
                    name: mark.name,
                    startTime: mark.startTime,
                    duration: mark.duration
                })),
                
                // User timing measures
                measures: performance.getEntriesByType('measure').map(measure => ({
                    name: measure.name,
                    startTime: measure.startTime,
                    duration: measure.duration
                }))
            };
        """)
        
        # Get system performance metrics
        system_metrics = {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage_percent': psutil.disk_usage('.').percent,
            'network_io': psutil.net_io_counters()._asdict() if hasattr(psutil, 'net_io_counters') else {}
        }
        
        # Get browser-specific metrics
        browser_metrics = driver.execute_script("""
            return {
                // DOM metrics
                dom: {
                    totalElements: document.getElementsByTagName('*').length,
                    bodyElements: document.body ? document.body.getElementsByTagName('*').length : 0,
                    headElements: document.head ? document.head.getElementsByTagName('*').length : 0
                },
                
                // JavaScript metrics
                javascript: {
                    eventListeners: document.querySelectorAll('*').length, // Approximate
                    scripts: document.getElementsByTagName('script').length,
                    stylesheets: document.getElementsByTagName('link').length
                },
                
                // Viewport metrics
                viewport: {
                    width: window.innerWidth,
                    height: window.innerHeight,
                    devicePixelRatio: window.devicePixelRatio || 1
                },
                
                // Performance marks for this test
                testMarks: performance.getEntriesByType('mark')
                    .filter(mark => mark.name.includes('test'))
                    .map(mark => ({
                        name: mark.name,
                        startTime: mark.startTime
                    }))
            };
        """)
        
        return {
            'test_name': test_name,
            'timestamp': datetime.now().isoformat(),
            'performance_metrics': performance_metrics,
            'system_metrics': system_metrics,
            'browser_metrics': browser_metrics
        }
        
    except Exception as e:
        logger.error(f"Error collecting performance metrics: {str(e)}")
        return {
            'test_name': test_name,
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }

def enhance_test_results_with_real_metrics(results_file: str) -> str:
    """Enhance existing test results with real performance metrics"""
    logger.info("🔍 Enhancing test results with real performance metrics...")
    
    try:
        results_folder = ensure_results_folder()
        
        # Load existing results
        with open(results_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        # Setup Chrome driver for collecting metrics
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        driver = webdriver.Chrome(options=chrome_options)
        
        enhanced_results = []
        
        for result in results:
            try:
                # Navigate to the application
                app_name = result['application_name']
                app_url = get_app_url_by_name(app_name)
                
                if not app_url:
                    logger.warning(f"Could not find URL for {app_name}, skipping enhancement")
                    enhanced_results.append(result)
                    continue
                
                driver.get(app_url)
                
                # Wait for page to load
                WebDriverWait(driver, 30).until(
                    lambda d: d.execute_script("return document.readyState") == "complete"
                )
                time.sleep(3)
                
                # Collect real metrics for this test
                real_metrics = collect_real_performance_metrics(driver, result['test_name'])
                
                # Enhance the result with real metrics
                enhanced_result = result.copy()
                enhanced_result['real_performance_metrics'] = real_metrics
                
                enhanced_results.append(enhanced_result)
                
                logger.info(f"✅ Enhanced {app_name} - {result['test_name']}")
                
            except Exception as e:
                logger.error(f"❌ Error enhancing {result['application_name']} - {result['test_name']}: {str(e)}")
                enhanced_results.append(result)
        
        driver.quit()
        
        # Save enhanced results to results folder
        enhanced_file = os.path.join(results_folder, results_file.replace('.json', '_enhanced.json').split('/')[-1])
        with open(enhanced_file, 'w', encoding='utf-8') as f:
            json.dump(enhanced_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ Enhanced results saved to {enhanced_file}")
        return enhanced_file
        
    except Exception as e:
        logger.error(f"❌ Error enhancing test results: {str(e)}")
        return results_file

def get_app_url_by_name(app_name: str) -> str:
    """Get application URL by name"""
    app_urls = {
        'React CSR': 'http://localhost:5173',
        'Next.js SSR': 'http://localhost:3000',
        'Angular CSR': 'http://localhost:4200',
        'Angular SSR': 'http://localhost:4000'
    }
    return app_urls.get(app_name)

def create_real_metrics_analysis(enhanced_results_file: str, timestamp: str):
    """Create analysis charts using real performance metrics"""
    logger.info("📊 Creating real metrics analysis charts...")
    
    try:
        results_folder = ensure_results_folder()
        
        # Load enhanced results
        with open(enhanced_results_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        # Filter results with real metrics
        results_with_metrics = [r for r in results if 'real_performance_metrics' in r]
        
        if not results_with_metrics:
            logger.warning("No enhanced results with real metrics found")
            return
        
        # 1. Memory usage comparison
        memory_data = []
        labels = []
        
        for result in results_with_metrics:
            metrics = result['real_performance_metrics']
            if 'performance_metrics' in metrics and 'memory' in metrics['performance_metrics']:
                memory = metrics['performance_metrics']['memory']
                used_mb = memory.get('usedJSHeapSize', 0) / (1024 * 1024)
                total_mb = memory.get('totalJSHeapSize', 0) / (1024 * 1024)
                
                memory_data.append(used_mb)
                labels.append(f"{result['application_name']}\n{result['test_name']}")
        
        if memory_data:
            fig, ax = plt.subplots(figsize=(14, 8))
            colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
            bars = ax.bar(range(len(memory_data)), memory_data, 
                          color=colors[:len(memory_data)], alpha=0.8, 
                          edgecolor='black', linewidth=0.5)
            ax.set_title(translate_to_polish('Memory Usage by Framework and Test'), fontweight='bold', fontsize=16)
            ax.set_xlabel(translate_to_polish('Framework - Test'), fontsize=14)
            ax.set_ylabel(translate_to_polish('Memory Usage (MB)'), fontsize=14)
            ax.set_xticks(range(len(labels)))
            ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=12)
            ax.grid(True, alpha=0.3, axis='y')
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{height:.1f}MB', ha='center', va='bottom', fontweight='bold', fontsize=12)
            
            plt.tight_layout()
            plt.savefig(os.path.join(results_folder, f'memory_usage_analysis_{timestamp}.png'), dpi=300, bbox_inches='tight')
            plt.close()
        
        # 2. System resource usage
        cpu_data = []
        memory_data = []
        framework_labels = []
        
        for result in results_with_metrics:
            metrics = result['real_performance_metrics']
            if 'system_metrics' in metrics:
                system = metrics['system_metrics']
                cpu_data.append(system.get('cpu_percent', 0))
                memory_data.append(system.get('memory_percent', 0))
                framework_labels.append(result['application_name'])
        
        if cpu_data:
            fig, ax = plt.subplots(figsize=(12, 8))
            x = range(len(framework_labels))
            width = 0.35
            
            colors = ['#e74c3c', '#27ae60']
            bars1 = ax.bar([i - width/2 for i in x], cpu_data, width, 
                           label=translate_to_polish('CPU %'), 
                           color=colors[0], alpha=0.8, edgecolor='black', linewidth=0.5)
            bars2 = ax.bar([i + width/2 for i in x], memory_data, width, 
                           label=translate_to_polish('Memory %'), 
                           color=colors[1], alpha=0.8, edgecolor='black', linewidth=0.5)
            
            ax.set_title(translate_to_polish('System Resource Usage'), fontweight='bold', fontsize=16)
            ax.set_xlabel(translate_to_polish('Framework'), fontsize=14)
            ax.set_ylabel(translate_to_polish('Usage Percentage'), fontsize=14)
            ax.set_xticks(x)
            ax.set_xticklabels(framework_labels, rotation=45, ha='right', fontsize=12)
            ax.legend(fontsize=12)
            ax.grid(True, alpha=0.3, axis='y')
            
            # Add value labels
            for bars in [bars1, bars2]:
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                            f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=12)
            
            plt.tight_layout()
            plt.savefig(os.path.join(results_folder, f'system_resource_usage_{timestamp}.png'), dpi=300, bbox_inches='tight')
            plt.close()
        
        # 3. DOM complexity analysis
        dom_elements = []
        dom_labels = []
        
        for result in results_with_metrics:
            metrics = result['real_performance_metrics']
            if 'browser_metrics' in metrics and 'dom' in metrics['browser_metrics']:
                dom = metrics['browser_metrics']['dom']
                total_elements = dom.get('totalElements', 0)
                dom_elements.append(total_elements)
                dom_labels.append(f"{result['application_name']}\n{result['test_name']}")
        
        if dom_elements:
            fig, ax = plt.subplots(figsize=(14, 8))
            colors = ['#f39c12', '#e67e22', '#d35400', '#e67e22']
            bars = ax.bar(range(len(dom_elements)), dom_elements, 
                          color=colors[:len(dom_elements)], alpha=0.8, 
                          edgecolor='black', linewidth=0.5)
            ax.set_title(translate_to_polish('DOM Complexity (Total Elements)'), fontweight='bold', fontsize=16)
            ax.set_xlabel(translate_to_polish('Framework - Test'), fontsize=14)
            ax.set_ylabel(translate_to_polish('Number of DOM Elements'), fontsize=14)
            ax.set_xticks(range(len(dom_labels)))
            ax.set_xticklabels(dom_labels, rotation=45, ha='right', fontsize=12)
            ax.grid(True, alpha=0.3, axis='y')
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                        f'{height}', ha='center', va='bottom', fontweight='bold', fontsize=12)
            
            plt.tight_layout()
            plt.savefig(os.path.join(results_folder, f'dom_complexity_analysis_{timestamp}.png'), dpi=300, bbox_inches='tight')
            plt.close()
        
        # 4. Performance timing analysis
        load_times = []
        timing_labels = []
        
        for result in results_with_metrics:
            metrics = result['real_performance_metrics']
            if 'performance_metrics' in metrics and 'navigation' in metrics['performance_metrics']:
                nav = metrics['performance_metrics']['navigation']
                load_time = nav.get('loadEventEnd', 0) - nav.get('fetchStart', 0)
                if load_time > 0:
                    load_times.append(load_time / 1000)  # Convert to seconds
                    timing_labels.append(f"{result['application_name']}\n{result['test_name']}")
        
        if load_times:
            fig, ax = plt.subplots(figsize=(14, 8))
            colors = ['#9b59b6', '#8e44ad', '#7d3c98', '#6c3483']
            bars = ax.bar(range(len(load_times)), load_times, 
                          color=colors[:len(load_times)], alpha=0.8, 
                          edgecolor='black', linewidth=0.5)
            ax.set_title(translate_to_polish('Page Load Performance'), fontweight='bold', fontsize=16)
            ax.set_xlabel(translate_to_polish('Framework - Test'), fontsize=14)
            ax.set_ylabel(translate_to_polish('Load Time (seconds)'), fontsize=14)
            ax.set_xticks(range(len(timing_labels)))
            ax.set_xticklabels(timing_labels, rotation=45, ha='right', fontsize=12)
            ax.grid(True, alpha=0.3, axis='y')
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{height:.3f}s', ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        plt.tight_layout()
        plt.savefig(os.path.join(results_folder, f'page_load_performance_{timestamp}.png'), dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info("✅ Real metrics analysis charts created successfully!")
        
    except Exception as e:
        logger.error(f"❌ Error creating real metrics analysis: {str(e)}")

def create_system_performance_dashboard(enhanced_results_file: str, timestamp: str):
    """Create comprehensive system performance dashboard"""
    logger.info("📊 Creating system performance dashboard...")
    
    try:
        # Load enhanced results
        with open(enhanced_results_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        # Filter results with real metrics
        results_with_metrics = [r for r in results if 'real_performance_metrics' in r]
        
        if not results_with_metrics:
            logger.warning("No enhanced results with real metrics found")
            return
        
        fig, axes = plt.subplots(3, 2, figsize=(18, 16))
        fig.suptitle('System Performance Dashboard - Real Metrics', fontsize=16, fontweight='bold')
        
        # Group by framework
        frameworks = {}
        for result in results_with_metrics:
            app_name = result['application_name']
            if app_name not in frameworks:
                frameworks[app_name] = []
            frameworks[app_name].append(result)
        
        # 1. Memory usage trends
        ax1 = axes[0, 0]
        for framework, framework_results in frameworks.items():
            memory_usage = []
            test_names = []
            
            for result in framework_results:
                metrics = result['real_performance_metrics']
                if 'performance_metrics' in metrics and 'memory' in metrics['performance_metrics']:
                    memory = metrics['performance_metrics']['memory']
                    used_mb = memory.get('usedJSHeapSize', 0) / (1024 * 1024)
                    memory_usage.append(used_mb)
                    test_names.append(result['test_name'])
            
            if memory_usage:
                ax1.plot(range(len(memory_usage)), memory_usage, marker='o', label=framework, linewidth=2)
        
        ax1.set_title('Memory Usage Trends by Framework')
        ax1.set_xlabel('Test Index')
        ax1.set_ylabel('Memory Usage (MB)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. CPU usage comparison
        ax2 = axes[0, 1]
        cpu_data = []
        labels = []
        
        for framework, framework_results in frameworks.items():
            cpu_values = []
            for result in framework_results:
                metrics = result['real_performance_metrics']
                if 'system_metrics' in metrics:
                    cpu_values.append(metrics['system_metrics'].get('cpu_percent', 0))
            
            if cpu_values:
                cpu_data.append(np.mean(cpu_values))
                labels.append(framework)
        
        if cpu_data:
            bars = ax2.bar(labels, cpu_data, color='lightcoral', alpha=0.8)
            ax2.set_title('Average CPU Usage by Framework')
            ax2.set_ylabel('CPU Usage (%)')
            ax2.tick_params(axis='x', rotation=45)
            
            for bar in bars:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                        f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # 3. DOM complexity comparison
        ax3 = axes[1, 0]
        dom_data = []
        dom_labels = []
        
        for framework, framework_results in frameworks.items():
            dom_elements = []
            for result in framework_results:
                metrics = result['real_performance_metrics']
                if 'browser_metrics' in metrics and 'dom' in metrics['browser_metrics']:
                    dom_elements.append(metrics['browser_metrics']['dom'].get('totalElements', 0))
            
            if dom_elements:
                dom_data.append(np.mean(dom_elements))
                dom_labels.append(framework)
        
        if dom_data:
            bars = ax3.bar(dom_labels, dom_data, color='orange', alpha=0.8)
            ax3.set_title('Average DOM Complexity by Framework')
            ax3.set_ylabel('Average DOM Elements')
            ax3.tick_params(axis='x', rotation=45)
            
            for bar in bars:
                height = bar.get_height()
                ax3.text(bar.get_x() + bar.get_width()/2., height + 1,
                        f'{height:.0f}', ha='center', va='bottom', fontweight='bold')
        
        # 4. Resource loading performance
        ax4 = axes[1, 1]
        resource_data = []
        resource_labels = []
        
        for framework, framework_results in frameworks.items():
            resource_times = []
            for result in framework_results:
                metrics = result['real_performance_metrics']
                if 'performance_metrics' in metrics and 'resources' in metrics['performance_metrics']:
                    resources = metrics['performance_metrics']['resources']
                    if resources:
                        avg_resource_time = np.mean([r.get('duration', 0) for r in resources])
                        resource_times.append(avg_resource_time)
            
            if resource_times:
                resource_data.append(np.mean(resource_times))
                resource_labels.append(framework)
        
        if resource_data:
            bars = ax4.bar(resource_labels, resource_data, color='lightgreen', alpha=0.8)
            ax4.set_title('Average Resource Loading Time by Framework')
            ax4.set_ylabel('Average Resource Load Time (ms)')
            ax4.tick_params(axis='x', rotation=45)
            
            for bar in bars:
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{height:.1f}ms', ha='center', va='bottom', fontweight='bold')
        
        # 5. System memory usage
        ax5 = axes[2, 0]
        sys_memory_data = []
        sys_memory_labels = []
        
        for framework, framework_results in frameworks.items():
            memory_values = []
            for result in framework_results:
                metrics = result['real_performance_metrics']
                if 'system_metrics' in metrics:
                    memory_values.append(metrics['system_metrics'].get('memory_percent', 0))
            
            if memory_values:
                sys_memory_data.append(np.mean(memory_values))
                sys_memory_labels.append(framework)
        
        if sys_memory_data:
            bars = ax5.bar(sys_memory_labels, sys_memory_data, color='purple', alpha=0.8)
            ax5.set_title('System Memory Usage by Framework')
            ax5.set_ylabel('Memory Usage (%)')
            ax5.tick_params(axis='x', rotation=45)
            
            for bar in bars:
                height = bar.get_height()
                ax5.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                        f'{height:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # 6. Performance correlation
        ax6 = axes[2, 1]
        execution_times = []
        memory_usage = []
        framework_names = []
        
        for framework, framework_results in frameworks.items():
            for result in framework_results:
                metrics = result['real_performance_metrics']
                if ('performance_metrics' in metrics and 'memory' in metrics['performance_metrics'] and
                    'execution_time' in result):
                    memory = metrics['performance_metrics']['memory']
                    used_mb = memory.get('usedJSHeapSize', 0) / (1024 * 1024)
                    execution_times.append(result['execution_time'])
                    memory_usage.append(used_mb)
                    framework_names.append(framework)
        
        if execution_times and memory_usage:
            # Create scatter plot with different colors for each framework
            colors = ['red', 'blue', 'green', 'orange']
            for i, framework in enumerate(set(framework_names)):
                framework_indices = [j for j, f in enumerate(framework_names) if f == framework]
                ax6.scatter([execution_times[j] for j in framework_indices], 
                           [memory_usage[j] for j in framework_indices], 
                           c=colors[i % len(colors)], label=framework, alpha=0.7, s=50)
            
            ax6.set_title('Execution Time vs Memory Usage')
            ax6.set_xlabel('Execution Time (seconds)')
            ax6.set_ylabel('Memory Usage (MB)')
            ax6.legend()
            ax6.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(results_folder, f'system_performance_dashboard_{timestamp}.png'), dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info("✅ System performance dashboard created successfully!")
        
    except Exception as e:
        logger.error(f"❌ Error creating system performance dashboard: {str(e)}")

def main():
    """Main function to run performance tests and generate academic charts"""
    parser = argparse.ArgumentParser(description='Run performance tests and generate academic charts for master\'s thesis')
    parser.add_argument('--runs', type=int, help='Number of runs per test for statistical reliability')
    parser.add_argument('--skip-tests', action='store_true', help='Skip running tests, use existing results')
    parser.add_argument('--skip-real-metrics', action='store_true', help='Skip real metrics collection')
    parser.add_argument('--force-config', action='store_true', help='Force configuration instead of adaptive')
    
    args = parser.parse_args()
    
    logger.info("🚀 Starting performance tests for master's thesis...")
    logger.info("📊 Real performance metrics collection is enabled by default")
    
    # Ensure results folder exists
    results_folder = ensure_results_folder()
    
    # Perform system checks
    logger.info("🔍 Performing system checks...")
    
    # Check disk space
    if not check_disk_space():
        logger.error("❌ Insufficient disk space for test results")
        return 1
    
    # Check network connectivity
    if not check_network_connectivity():
        logger.warning("⚠️  Network connectivity issues detected")
    
    # Get adaptive configuration
    if not args.force_config:
        adaptive_config = get_adaptive_test_config()
        if args.runs is None:
            args.runs = adaptive_config['runs_per_test']
        
        logger.info(f"⚙️  Adaptive configuration detected:")
        logger.info(f"   - Runs per test: {args.runs}")
        logger.info(f"   - Max concurrent tests: {adaptive_config['max_concurrent_tests']}")
        logger.info(f"   - Memory test duration: {adaptive_config['memory_test_duration']}s")
        logger.info(f"   - Regular test duration: {adaptive_config['regular_test_duration']}s")
    else:
        if args.runs is None:
            args.runs = 5  # Default fallback
        logger.info(f"⚙️  Using forced configuration: {args.runs} runs per test")
    
    try:
        if not args.skip_tests:
            # Run performance tests with adaptive configuration
            logger.info(f"🧪 Running tests with {args.runs} runs per test for statistical reliability")
            logger.info("🛡️  Memory leak protection is enabled by default")
            logger.info("⏱️  Dynamic timeout protection enabled based on system resources")
            
            # Run performance tests
            result = subprocess.run([
                sys.executable, 'performance_test_automation.py', 
                '--runs', str(args.runs)
            ])
            
            if result.returncode != 0:
                logger.error("❌ Performance tests failed")
                return result.returncode
                
            logger.info("✅ Performance tests completed successfully!")
                
        else:
            logger.info("⏭️  Skipping tests, using existing results...")
        
        # Find the most recent results file
        results_files = [f for f in os.listdir('.') if f.startswith('performance_test_results_') and f.endswith('.json')]
        if results_files:
            # Get the most recent file
            latest_results_file = max(results_files, key=os.path.getctime)
            logger.info(f"📄 Found results file: {latest_results_file}")
            
            # Move results file to results folder
            results_folder_path = os.path.join(results_folder, latest_results_file)
            shutil.move(latest_results_file, results_folder_path)
            latest_results_file = results_folder_path
            logger.info(f"📁 Moved results file to: {latest_results_file}")
            
            # Always enhance results with real metrics (unless explicitly skipped)
            if not args.skip_real_metrics:
                logger.info("🔍 Enhancing results with real performance metrics...")
                enhanced_file = enhance_test_results_with_real_metrics(latest_results_file)
                if enhanced_file != latest_results_file:
                    latest_results_file = enhanced_file
                    logger.info(f"📄 Using enhanced results file: {enhanced_file}")
            else:
                logger.info("⏭️  Skipping real metrics collection as requested")
            
            # Create comprehensive academic charts
            logger.info("📊 Generating comprehensive academic charts for master's thesis...")
            create_academic_charts(latest_results_file)
            
            # Always create additional real metrics charts if enhanced results are available
            if not args.skip_real_metrics and latest_results_file.endswith('_enhanced.json'):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                create_real_metrics_analysis(latest_results_file, timestamp)
                create_system_performance_dashboard(latest_results_file, timestamp)
                logger.info("📊 Additional real metrics charts created!")
            
            logger.info("✅ All academic charts generated successfully!")
            logger.info(f"📁 All files saved to: {results_folder}")
            logger.info("🎓 Charts are ready for your master's thesis!")
        else:
            logger.warning("⚠️  No results file found for chart generation")
            return 1
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("⏹️  Tests interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"❌ Error running tests: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 