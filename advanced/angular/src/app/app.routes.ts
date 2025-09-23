import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', redirectTo: 'products', pathMatch: 'full' },
  {
    path: 'products',
    loadComponent: () => import('./features/products/products-list.component').then(m => m.ProductsListComponent),
  },
  {
    path: 'products/table',
    loadComponent: () => import('./features/products/products-table.component').then(m => m.ProductsTableComponent),
  },
  {
    path: 'product/:id',
    loadComponent: () => import('./features/products/product-detail.component').then(m => m.ProductDetailComponent),
  },
  {
    path: 'contact',
    loadComponent: () => import('./features/contact/contact.component').then(m => m.ContactComponent),
  },
  {
    path: 'about',
    loadComponent: () => import('./features/about/about.component').then(m => m.AboutComponent),
  },
  { path: '**', redirectTo: 'products' },
];
