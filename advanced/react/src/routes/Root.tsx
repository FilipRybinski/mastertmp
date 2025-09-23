import { Outlet, Link } from 'react-router-dom'

export default function Root() {
  return (
    <>
      <nav className="navbar navbar-expand-lg navbar-dark bg-dark">
        <div className="container">
          <Link className="navbar-brand" to="/">Shop</Link>
          <div className="navbar-nav">
            <Link className="nav-link" to="/products">Products</Link>
            <Link className="nav-link" to="/products/table">Table</Link>
            <Link className="nav-link" to="/contact">Contact</Link>
            <Link className="nav-link" to="/about">About</Link>
          </div>
        </div>
      </nav>
      <Outlet />
    </>
  )
}


