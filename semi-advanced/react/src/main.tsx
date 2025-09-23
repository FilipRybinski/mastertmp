import { StrictMode, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import 'bootstrap/dist/css/bootstrap.min.css'
import './index.css'
const Products = lazy(() => import('./routes/Products.tsx'))
const Contact = lazy(() => import('./routes/Contact.tsx'))
const Root = lazy(() => import('./routes/Root.tsx'))

const router = createBrowserRouter([
  {
    path: '/',
    element: <Root />,
    children: [
      { index: true, element: <Products /> },
      { path: 'products', element: <Products /> },
      { path: 'contact', element: <Contact /> },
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
