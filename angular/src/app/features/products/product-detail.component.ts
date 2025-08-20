import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute } from '@angular/router';
import { ApiService } from '../../services/api.service';
import { Product, Review } from '../../models';

@Component({
  standalone: true,
  selector: 'app-product-detail',
  imports: [CommonModule],
  template: `
  <div class="container py-4" *ngIf="product() as p; else loading">
    <div class="row g-4">
      <div class="col-md-5">
        <img class="img-fluid rounded" [src]="p.image || 'https://via.placeholder.com/600x400'" [alt]="p.name" />
      </div>
      <div class="col-md-7">
        <h2>{{ p.name }}</h2>
        <p class="lead">{{ p.description }}</p>
        <p class="h4">{{ p.price | currency }}</p>
        <span class="badge" [ngClass]="p.inStock ? 'bg-success' : 'bg-secondary'">{{ p.inStock ? 'In stock' : 'Out of stock' }}</span>

        <button class="btn btn-outline-secondary ms-2" (click)="openShipping()">Shipping details</button>
      </div>
    </div>

    <div class="mt-4">
      <h4>Reviews</h4>
      <ul class="list-group">
        <li class="list-group-item" *ngFor="let r of reviews()">⭐ {{ r.rating }} — {{ r.comment }}</li>
      </ul>
    </div>

    <ng-template [ngIf]="showModal()">
      <div class="modal fade show d-block" tabindex="-1" role="dialog">
        <div class="modal-dialog" role="document">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Shipping details</h5>
              <button type="button" class="btn-close" (click)="closeModal()"></button>
            </div>
            <div class="modal-body">
              <p>Orders are processed within 24h. Delivery 2-5 business days.</p>
              <p><span class="badge bg-info" title="Costs vary by region">i</span> Free shipping over $100.</p>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" (click)="closeModal()">Close</button>
            </div>
          </div>
        </div>
      </div>
      <div class="modal-backdrop fade show"></div>
    </ng-template>
  </div>

  <ng-template #loading>
    <div class="container py-5 text-center">Loading...</div>
  </ng-template>
  `,
})
export class ProductDetailComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly api = inject(ApiService);

  product = signal<Product | null>(null);
  reviews = signal<Review[]>([]);
  showModal = signal<boolean>(false);

  constructor() {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    this.api.getProductById(id).subscribe((p) => this.product.set(p));
    this.api.getReviewsByProduct(id).subscribe((rows) => this.reviews.set(rows));
  }

  openShipping() { this.showModal.set(true); }
  closeModal() { this.showModal.set(false); }
}


