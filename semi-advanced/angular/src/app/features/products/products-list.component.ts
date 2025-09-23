import { Component, inject, signal, computed, effect } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ApiService, ProductQuery } from '../../services/api.service';
import { Category, Product } from '../../models';

@Component({
  standalone: true,
  selector: 'app-products-list',
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <div class="container py-4">
      <h2 class="mb-3">Products</h2>
      <div class="row g-3 mb-3">
        <div class="col-md-3">
          <label class="form-label">Category</label>
          <select
            class="form-select"
            [(ngModel)]="selectedCategoryId"
            (ngModelChange)="reload()"
          >
            <option [ngValue]="undefined">All</option>
            <option *ngFor="let c of categories()" [ngValue]="c.id">
              {{ c.name }}
            </option>
          </select>
        </div>
        <div class="col-md-3">
          <label class="form-label">Price min</label>
          <input
            class="form-control"
            type="number"
            [(ngModel)]="minPrice"
            (ngModelChange)="reload()"
          />
        </div>
        <div class="col-md-3">
          <label class="form-label">Price max</label>
          <input
            class="form-control"
            type="number"
            [(ngModel)]="maxPrice"
            (ngModelChange)="reload()"
          />
        </div>
        <div class="col-md-3 d-flex align-items-end gap-2">
          <div class="form-check">
            <input
              class="form-check-input"
              type="checkbox"
              [(ngModel)]="inStock"
              (ngModelChange)="reload()"
              id="instock"
            />
            <label class="form-check-label" for="instock">In stock</label>
          </div>
        </div>
      </div>

      <div class="d-flex justify-content-between align-items-center mb-2">
        <div>
          <button
            class="btn btn-outline-secondary btn-sm me-2"
            (click)="setSort('name')"
          >
            Sort by name
          </button>
          <button
            class="btn btn-outline-secondary btn-sm"
            (click)="setSort('price')"
          >
            Sort by price
          </button>
        </div>
        <a class="btn btn-link" routerLink="/products/table"
          >Go to table view</a
        >
      </div>

      <div class="row g-3">
        <div class="col-md-4" *ngFor="let p of products()">
          <div class="card h-100">
            <img
              class="card-img-top"
              [src]="p.image || 'https://via.placeholder.com/300x200'"
              [alt]="p.name"
            />
            <div class="card-body">
              <h5 class="card-title">{{ p.name }}</h5>
              <p class="card-text">{{ p.description }}</p>
            </div>
            <div
              class="card-footer d-flex justify-content-between align-items-center"
            >
              <span class="fw-bold">{{ p.price | currency }}</span>
              <a
                class="btn btn-primary btn-sm"
                [routerLink]="['/product', p.id]"
                >Details</a
              >
            </div>
          </div>
        </div>
      </div>

      <div class="text-center my-3" *ngIf="isLoading()">Loading...</div>
      <div class="alert alert-danger" *ngIf="errorMessage()">
        {{ errorMessage() }}
      </div>
    </div>
  `,
})
export class ProductsListComponent {
  private readonly api = inject(ApiService);

  categories = signal<Category[]>([]);
  products = signal<Product[]>([]);
  isLoading = signal<boolean>(false);
  errorMessage = signal<string>('');

  selectedCategoryId?: number;
  minPrice?: number;
  maxPrice?: number;
  inStock?: boolean;
  sort: { field?: 'name' | 'price'; order: 'asc' | 'desc' } = { order: 'asc' };

  constructor() {
    this.loadFilters();
    this.reload();
    this.api.getCategories().subscribe((c) => this.categories.set(c));
  }

  private loadFilters() {}

  setSort(field: 'name' | 'price') {
    if (this.sort.field === field) {
      this.sort.order = this.sort.order === 'asc' ? 'desc' : 'asc';
    } else {
      this.sort.field = field;
      this.sort.order = 'asc';
    }
    this.reload();
  }

  reload() {
    const q: ProductQuery = {
      categoryId: this.selectedCategoryId,
      minPrice: this.minPrice,
      maxPrice: this.maxPrice,
      inStock: this.inStock,
      _sort: this.sort.field,
      _order: this.sort.order,
    };

    this.isLoading.set(true);
    this.errorMessage.set('');
    this.api.getProducts(q).subscribe({
      next: (rows) => {
        let filtered = rows;
        if (q.minPrice != null)
          filtered = filtered.filter((p) => p.price >= (q.minPrice as number));
        if (q.maxPrice != null)
          filtered = filtered.filter((p) => p.price <= (q.maxPrice as number));
        if (q.categoryId != null)
          filtered = filtered.filter((p) => p.categoryId === q.categoryId);
        if (q.inStock != null)
          filtered = filtered.filter((p) => p.inStock === q.inStock);
        if (q._sort) {
          const dir = q._order === 'desc' ? -1 : 1;
          filtered = [...filtered].sort((a: any, b: any) =>
            a[q._sort!] > b[q._sort!] ? dir : -dir
          );
        }
        this.products.set(filtered);
        this.isLoading.set(false);
      },
      error: () => {
        this.errorMessage.set('Failed to load products');
        this.isLoading.set(false);
      },
    });
  }
}
