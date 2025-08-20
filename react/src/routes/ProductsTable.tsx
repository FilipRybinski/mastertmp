import { useEffect, useMemo, useState } from 'react'

type Product = { id: number; name: string; categoryId: number; price: number; inStock: boolean }

export default function ProductsTable() {
  const [rows, setRows] = useState<Product[]>([])
  const [page, setPage] = useState(1)
  const pageSize = 10
  const [sort, setSort] = useState<{ field?: 'name' | 'price'; order: 'asc' | 'desc' }>({ order: 'asc' })

  useEffect(() => { fetch('http://localhost:3001/products').then(r => r.json()).then(setRows) }, [])

  const sorted = useMemo(() => {
    if (!sort.field) return rows
    const dir = sort.order === 'desc' ? -1 : 1
    return [...rows].sort((a: any, b: any) => a[sort.field!] > b[sort.field!] ? dir : -dir)
  }, [rows, sort])

  const paged = useMemo(() => {
    const start = (page - 1) * pageSize
    return sorted.slice(start, start + pageSize)
  }, [sorted, page])

  const totalPages = Math.ceil(rows.length / pageSize) || 1

  const sortBy = (field: 'name' | 'price') => setSort(s => s.field === field ? { field, order: s.order === 'asc' ? 'desc' : 'asc' } : { field, order: 'asc' })

  return (
    <div className="container py-4">
      <h2 className="mb-3">Products Table</h2>
      <div className="table-responsive">
        <table className="table table-striped table-hover">
          <thead>
            <tr>
              <th role="button" onClick={() => sortBy('name')}>Name</th>
              <th>Category</th>
              <th role="button" onClick={() => sortBy('price')}>Price</th>
              <th>Stock</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {paged.map(p => (
              <tr key={p.id}>
                <td>{p.name}</td>
                <td>{p.categoryId}</td>
                <td>${'{'}p.price.toFixed(2){'}'}</td>
                <td><span className={`badge ${'{'}p.inStock ? 'bg-success' : 'bg-secondary'{'}'}`}>{'{' }p.inStock ? 'Yes' : 'No' {'}'}</span></td>
                <td><a className="btn btn-sm btn-outline-primary" href={`/product/${'{'}p.id{'}'}`}>Open</a></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <nav>
        <ul className="pagination">
          <li className={`page-item ${'{'}page === 1 ? 'disabled' : ''{'}'}`}>
            <button className="page-link" onClick={() => setPage(p => Math.max(1, p - 1))}>Previous</button>
          </li>
          <li className="page-item disabled"><span className="page-link">Page { '{'}page{'}' } / { '{'}totalPages{'}' }</span></li>
          <li className={`page-item ${'{'}page >= totalPages ? 'disabled' : ''{'}'}`}>
            <button className="page-link" onClick={() => setPage(p => Math.min(totalPages, p + 1))}>Next</button>
          </li>
        </ul>
      </nav>
    </div>
  )
}


