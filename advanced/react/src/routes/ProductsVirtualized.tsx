import { useEffect, useState } from 'react'
import { FixedSizeList as List } from 'react-window'
import type { ListChildComponentProps } from 'react-window'

type Product = { id: number; name: string; categoryId: number; price: number; inStock: boolean; image?: string; description?: string }

export default function ProductsVirtualized() {
  const [rows, setRows] = useState<Product[]>([])
  useEffect(() => { fetch('http://localhost:3001/products').then(r => r.json()).then(setRows) }, [])

  const Row = ({ index, style }: ListChildComponentProps) => {
    const p = rows[index]
    if (!p) return null
    return (
      <div style={style} className="px-2">
        <div className="card">
          <div className="card-body d-flex justify-content-between align-items-center">
            <div>
              <div className="fw-bold">{p.name}</div>
              <div className="text-muted">{p.description}</div>
            </div>
            <div className="fw-bold">${p.price.toFixed(2)}</div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="container py-4">
      <h2 className="mb-3">Products (Virtualized list)</h2>
      <p className="text-muted">React-window rendering large lists (e.g. 1000 items).</p>
      <List height={600} itemCount={rows.length} itemSize={92} width={'100%'}>
        {Row}
      </List>
    </div>
  )
}


