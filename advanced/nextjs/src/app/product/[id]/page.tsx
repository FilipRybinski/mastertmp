import { notFound } from "next/navigation";

type Product = { id: number; name: string; categoryId: number; price: number; inStock: boolean; image?: string; description?: string };
type Review = { id: number; productId: number; rating: number; comment: string };

async function getProduct(id: string): Promise<Product | null> {
  try {
    const res = await fetch(`http://localhost:3001/products/${id}`, { 
      next: { revalidate: 10 },
      signal: AbortSignal.timeout(5000)
    });
    if (!res.ok) return null;
    return res.json();
  } catch (error) {
    return null;
  }
}

async function getReviews(id: string): Promise<Review[]> {
  try {
    const res = await fetch(`http://localhost:3001/reviews?productId=${id}`, { 
      next: { revalidate: 10 },
      signal: AbortSignal.timeout(5000)
    });
    if (!res.ok) return [];
    return res.json();
  } catch (error) {
    return [];
  }
}

export default async function ProductPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const p = await getProduct(id);
  if (!p) return notFound();
  const reviews = await getReviews(id);
  return (
    <div className="container py-4">
      <div className="row g-4">
        <div className="col-md-5">
          <img className="img-fluid rounded" src={p.image || 'https://via.placeholder.com/600x400'} alt={p.name} />
        </div>
        <div className="col-md-7">
          <h2>{p.name}</h2>
          <p className="lead">{p.description}</p>
          <p className="h4">${p.price.toFixed(2)}</p>
          <span className={`badge ${p.inStock ? 'bg-success' : 'bg-secondary'}`}>{p.inStock ? 'In stock' : 'Out of stock'}</span>
        </div>
      </div>

      <div className="mt-4">
        <h4>Reviews</h4>
        <ul className="list-group">
          {reviews.map(r => <li key={r.id} className="list-group-item">⭐ {r.rating} — {r.comment}</li>)}
        </ul>
      </div>
    </div>
  );
}


