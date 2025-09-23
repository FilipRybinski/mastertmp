type Product = { id: number; name: string; categoryId: number; price: number; inStock: boolean; image?: string; description?: string };

export const dynamic = 'force-static';

async function getProducts(): Promise<Product[]> {
  try {
    const res = await fetch('http://localhost:3001/products', { 
      next: { revalidate: 10 },
      signal: AbortSignal.timeout(5000)
    });
    if (!res.ok) return [];
    return res.json();
  } catch (error) {
    return [];
  }
}

export default async function ProductsSSRPage() {
  const rows = await getProducts();
  return (
    <div className="container py-4">
      <h2 className="mb-3">Products (SSR)</h2>
      <p className="text-muted">Server-rendered list of all products for SSR vs CSR comparison.</p>
      <div className="row g-3">
        {rows.map((p) => (
          <div className="col-md-4" key={p.id}>
            <div className="card h-100">
              <img className="card-img-top" src={p.image || 'https://via.placeholder.com/300x200'} alt={p.name} />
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


