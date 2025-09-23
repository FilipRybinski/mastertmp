export interface Category {
  id: number;
  name: string;
}

export interface Product {
  id: number;
  name: string;
  categoryId: number;
  price: number;
  inStock: boolean;
  image?: string;
  description?: string;
}

export interface Review {
  id: number;
  productId: number;
  rating: number;
  comment: string;
}

