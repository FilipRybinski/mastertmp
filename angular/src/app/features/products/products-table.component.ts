import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ApiService, ProductQuery } from '../../services/api.service';
import { Product } from '../../models';

@Component({
  standalone: true,
  selector: 'app-products-table',
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
  <div class="container py-4">
    <h2 class="mb-3">Products Table</h2>

    <div class="d-flex justify-content-end mb-2">
      <label class="me-2">Page size</label>
      <select class="form-select w-auto" [(ngModel)]="pageSize">
        <option [ngValue]="10">10</option>
        <option [ngValue]="25">25</option>
        <option [ngValue]="50">50</option>
        <option [ngValue]="100">100</option>
      </select>
    </div>

    <div class="table-responsive">
      <table class="table table-striped table-hover">
        <thead>
          <tr>
            <th (click)="sortBy('name')" role="button">Name</th>
            <th>Category</th>
            <th (click)="sortBy('price')" role="button">Price</th>
            <th>Stock</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr *ngFor="let p of paged()">
            <td>{{ p.name }}</td>
            <td>{{ p.categoryId }}</td>
            <td>{{ p.price | currency }}</td>
            <td>
              <span class="badge" [ngClass]="p.inStock ? 'bg-success' : 'bg-secondary'">{{ p.inStock ? 'Yes' : 'No' }}</span>
            </td>
            <td><a class="btn btn-sm btn-outline-primary" [routerLink]="['/product', p.id]">Open</a></td>
          </tr>
        </tbody>
      </table>
    </div>

    <nav>
      <ul class="pagination">
        <li class="page-item" [class.disabled]="page() === 1">
          <button class="page-link" (click)="prev()">Previous</button>
        </li>
        <li class="page-item disabled"><span class="page-link">Page {{ page() }}</span></li>
        <li class="page-item" [class.disabled]="page() >= totalPages()">
          <button class="page-link" (click)="next()">Next</button>
        </li>
      </ul>
    </nav>
  </div>
  `,
})
export class ProductsTableComponent {
  private readonly api = inject(ApiService);

  rows = signal<Product[]>([]);
  page = signal<number>(1);
  pageSize = signal<number>(10);
  sort: { field?: 'name' | 'price'; order: 'asc' | 'desc' } = { order: 'asc' };

  constructor() {
    this.reload();
  }

  reload() {
    const q: ProductQuery = {};
    this.api.getProducts(q).subscribe((data) => {
      this.rows.set(data);
    });
  }

  paged() {
    const start = (this.page() - 1) * this.pageSize();
    let data = this.rows();
    if (this.sort.field) {
      const dir = this.sort.order === 'desc' ? -1 : 1;
      data = [...data].sort((a: any, b: any) => a[this.sort.field!] > b[this.sort.field!] ? dir : -dir);
    }
    return data.slice(start, start + this.pageSize());
  }

  totalPages() {
    return Math.ceil(this.rows().length / this.pageSize());
  }

  next() {
    if (this.page() < this.totalPages()) this.page.set(this.page() + 1);
  }

  prev() {
    if (this.page() > 1) this.page.set(this.page() - 1);
  }

  sortBy(field: 'name' | 'price') {
    if (this.sort.field === field) {
      this.sort.order = this.sort.order === 'asc' ? 'desc' : 'asc';
    } else {
      this.sort.field = field;
      this.sort.order = 'asc';
    }
  }
}


