import { Link, useLocation } from 'react-router-dom';
import { useState } from 'react';
import './Navigation.css';

const Navigation = () => {
  const location = useLocation();
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const toggleMenu = () => {
    setIsMenuOpen(!isMenuOpen);
  };

  const closeMenu = () => {
    setIsMenuOpen(false);
  };

  return (
    <nav className="navbar">
      <div className="nav-container">
        <div className="nav-brand">
          <Link to="/" className="brand-link">
            <span className="brand-icon">⚛️</span>
            <span className="brand-text">React Performance Test</span>
          </Link>
        </div>
        
        <div className="nav-menu">
          <Link 
            to="/" 
            className={location.pathname === '/' ? 'nav-link active' : 'nav-link'}
          >
            Home
          </Link>
          <Link 
            to="/users" 
            className={location.pathname === '/users' ? 'nav-link active' : 'nav-link'}
          >
            Users
          </Link>
          <Link 
            to="/add-user" 
            className={location.pathname === '/add-user' ? 'nav-link active' : 'nav-link'}
          >
            Add User
          </Link>
        </div>
        
        <div className="nav-toggle" onClick={toggleMenu}>
          <span className="hamburger"></span>
        </div>
      </div>
      
      {isMenuOpen && (
        <div className="mobile-menu">
          <Link 
            to="/" 
            className={location.pathname === '/' ? 'mobile-link active' : 'mobile-link'}
            onClick={closeMenu}
          >
            Home
          </Link>
          <Link 
            to="/users" 
            className={location.pathname === '/users' ? 'mobile-link active' : 'mobile-link'}
            onClick={closeMenu}
          >
            Users
          </Link>
          <Link 
            to="/add-user" 
            className={location.pathname === '/add-user' ? 'mobile-link active' : 'mobile-link'}
            onClick={closeMenu}
          >
            Add User
          </Link>
        </div>
      )}
    </nav>
  );
};

export default Navigation;
