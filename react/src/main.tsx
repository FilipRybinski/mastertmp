import { StrictMode, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import 'bootstrap/dist/css/bootstrap.min.css'
import './index.css'
const Products = lazy(() => import('./routes/Products.tsx'))
const ProductsTable = lazy(() => import('./routes/ProductsTable.tsx'))
const ProductDetail = lazy(() => import('./routes/ProductDetail.tsx'))
const Contact = lazy(() => import('./routes/Contact.tsx'))
const About = lazy(() => import('./routes/About.tsx'))
const Root = lazy(() => import('./routes/Root.tsx'))
const ProductsVirtualized = lazy(() => import('./routes/ProductsVirtualized.tsx'))

const router = createBrowserRouter([
  {
    path: '/',
    element: <Root />,
    children: [
      { index: true, element: <Products /> },
      { path: 'products', element: <Products /> },
      { path: 'products-virtualized', element: <ProductsVirtualized /> },
      { path: 'products/table', element: <ProductsTable /> },
      { path: 'product/:id', element: <ProductDetail /> },
      { path: 'contact', element: <Contact /> },
      { path: 'about', element: <About /> },
    ],
  },
])

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <Suspense fallback={<div className="container py-5 text-center">Loading...</div>}>
      <RouterProvider router={router} />
    </Suspense>
  </StrictMode>,
)
