import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'

type Product = { id: number; name: string; categoryId: number; price: number; inStock: boolean; image?: string; description?: string }
type Review = { id: number; productId: number; rating: number; comment: string }

export default function ProductDetail() {
  const { id } = useParams()
  const [product, setProduct] = useState<Product | null>(null)
  const [reviews, setReviews] = useState<Review[]>([])
  const [showModal, setShowModal] = useState(false)

  useEffect(() => {
    if (!id) return
    fetch(`http://localhost:3001/products/${id}`).then(r => r.json()).then(setProduct)
    fetch(`http://localhost:3001/reviews?productId=${id}`).then(r => r.json()).then(setReviews)
  }, [id])

  if (!product) return <div className="container py-5 text-center">Loading...</div>

  return (
    <div className="container py-4">
      <div className="row g-4">
        <div className="col-md-5">
          <img className="img-fluid rounded" src={product.image || 'https://via.placeholder.com/600x400'} alt={product.name} />
        </div>
        <div className="col-md-7">
          <h2>{product.name}</h2>
          <p className="lead">{product.description}</p>
          <p className="h4">${'{'}product.price.toFixed(2){'}'}</p>
          <span className={`badge ${'{'}product.inStock ? 'bg-success' : 'bg-secondary'{'}'}`}>{'{'}product.inStock ? 'In stock' : 'Out of stock'{'}'}</span>
          <button className="btn btn-outline-secondary ms-2" onClick={() => setShowModal(true)}>Shipping details</button>
        </div>
      </div>

      <div className="mt-4">
        <h4>Reviews</h4>
        <ul className="list-group">
          {reviews.map(r => <li key={r.id} className="list-group-item">⭐ { '{'}r.rating{'}' } — { '{'}r.comment{'}' }</li>)}
        </ul>
      </div>

      {showModal && (
        <>
          <div className="modal fade show d-block" tabIndex={-1} role="dialog">
            <div className="modal-dialog" role="document">
              <div className="modal-content">
                <div className="modal-header">
                  <h5 className="modal-title">Shipping details</h5>
                  <button type="button" className="btn-close" onClick={() => setShowModal(false)}></button>
                </div>
                <div className="modal-body">
                  <p>Orders are processed within 24h. Delivery 2-5 business days.</p>
                  <p><span className="badge bg-info" title="Costs vary by region">i</span> Free shipping over $100.</p>
                </div>
                <div className="modal-footer">
                  <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>Close</button>
                </div>
              </div>
            </div>
          </div>
          <div className="modal-backdrop fade show"></div>
        </>
      )}
    </div>
  )
}


