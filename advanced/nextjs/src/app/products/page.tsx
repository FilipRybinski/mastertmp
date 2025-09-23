"use client";
import { useEffect, useMemo, useState } from "react";

type Category = { id: number; name: string };
type Product = { id: number; name: string; categoryId: number; price: number; inStock: boolean; image?: string; description?: string };

export default function ProductsPage() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [rows, setRows] = useState<Product[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [categoryId, setCategoryId] = useState<number | undefined>();
  const [minPrice, setMinPrice] = useState<number | undefined>();
  const [maxPrice, setMaxPrice] = useState<number | undefined>();
  const [inStock, setInStock] = useState<boolean | undefined>();
  const [sort, setSort] = useState<{ field?: "name" | "price"; order: "asc" | "desc" }>({ order: "asc" });

  useEffect(() => {
    fetch("http://localhost:3001/categories").then(r => r.json()).then(setCategories);
  }, []);

  useEffect(() => {
    setLoading(true);
    setError("");
    fetch("http://localhost:3001/products")
      .then(r => r.json())
      .then((data: Product[]) => {
        let filtered = data;
        if (minPrice != null) filtered = filtered.filter(p => p.price >= minPrice);
        if (maxPrice != null) filtered = filtered.filter(p => p.price <= maxPrice);
        if (categoryId != null) filtered = filtered.filter(p => p.categoryId === categoryId);
        if (inStock != null) filtered = filtered.filter(p => p.inStock === inStock);
        if (sort.field) {
          const dir = sort.order === "desc" ? -1 : 1;
          filtered = [...filtered].sort((a: any, b: any) => a[sort.field!] > b[sort.field!] ? dir : -dir);
        }
        setRows(filtered);
        setLoading(false);
      })
      .catch(() => { setError("Failed to load products"); setLoading(false); });
  }, [categoryId, minPrice, maxPrice, inStock, sort.field, sort.order]);

  const toggleSort = (field: "name" | "price") => {
    setSort(s => s.field === field ? { field, order: s.order === "asc" ? "desc" : "asc" } : { field, order: "asc"});
  };

  return (
    <div className="container py-4">
      <h2 className="mb-3">Products</h2>
      <div className="row g-3 mb-3">
        <div className="col-md-3">
          <label className="form-label">Category</label>
          <select className="form-select" value={categoryId ?? ""} onChange={e => setCategoryId(e.target.value ? Number(e.target.value) : undefined)}>
            <option value="">All</option>
            {categories.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>
        <div className="col-md-3">
          <label className="form-label">Price min</label>
          <input className="form-control" type="number" value={minPrice ?? ""} onChange={e => setMinPrice(e.target.value ? Number(e.target.value) : undefined)} />
        </div>
        <div className="col-md-3">
          <label className="form-label">Price max</label>
          <input className="form-control" type="number" value={maxPrice ?? ""} onChange={e => setMaxPrice(e.target.value ? Number(e.target.value) : undefined)} />
        </div>
        <div className="col-md-3 d-flex align-items-end gap-2">
          <div className="form-check">
            <input className="form-check-input" id="instock" type="checkbox" checked={!!inStock} onChange={e => setInStock(e.target.checked ? true : undefined)} />
            <label className="form-check-label" htmlFor="instock">In stock</label>
          </div>
        </div>
      </div>

      <div className="d-flex justify-content-between align-items-center mb-2">
        <div>
          <button className="btn btn-outline-secondary btn-sm me-2" onClick={() => toggleSort("name")}>Sort by name</button>
          <button className="btn btn-outline-secondary btn-sm" onClick={() => toggleSort("price")}>Sort by price</button>
        </div>
        <a className="btn btn-link" href="/products/table">Go to table view</a>
      </div>

      {loading && <div className="text-center my-3">Loading...</div>}
      {error && <div className="alert alert-danger">{error}</div>}

      <div className="row g-3">
        {rows.map(p => (
          <div className="col-md-4" key={p.id}>
            <div className="card h-100">
              <img className="card-img-top" src={p.image || "https://via.placeholder.com/300x200"} alt={p.name} />
              <div className="card-body">
                <h5 className="card-title">{p.name}</h5>
                <p className="card-text">{p.description}</p>
              </div>
              <div className="card-footer d-flex justify-content-between align-items-center">
                <span className="fw-bold">${p.price.toFixed(2)}</span>
                <a className="btn btn-primary btn-sm" href={`/product/${p.id}`}>Details</a>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}


