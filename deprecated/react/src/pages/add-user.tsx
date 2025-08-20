import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { userService } from '../services/userService';
import './AddUser.css';

interface UserForm {
  name: string;
  email: string;
  phone: string;
  website: string;
  address: {
    street: string;
    suite: string;
    city: string;
    zipcode: string;
    geo: {
      lat: string;
      lng: string;
    };
  };
  company: {
    name: string;
    catchPhrase: string;
    bs: string;
  };
}

interface FormErrors {
  name?: string;
  email?: string;
  phone?: string;
  website?: string;
}

const AddUser = () => {
  const navigate = useNavigate();
  const [user, setUser] = useState<UserForm>({
    name: '',
    email: '',
    phone: '',
    website: '',
    address: {
      street: '',
      suite: '',
      city: '',
      zipcode: '',
      geo: {
        lat: '',
        lng: ''
      }
    },
    company: {
      name: '',
      catchPhrase: '',
      bs: ''
    }
  });

  const [errors, setErrors] = useState<FormErrors>({});
  const [touched, setTouched] = useState<Record<string, boolean>>({});
  const [loading, setLoading] = useState(false);

  const validateField = (name: string, value: string): string | undefined => {
    switch (name) {
      case 'name':
        if (!value.trim()) return 'Name is required';
        if (value.trim().length < 2) return 'Name must be at least 2 characters';
        return undefined;
      case 'email':
        if (!value.trim()) return 'Email is required';
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(value)) return 'Please enter a valid email';
        return undefined;
      case 'phone':
        if (value && !/^[\+]?[1-9][\d]{0,15}$/.test(value.replace(/\s/g, ''))) {
          return 'Please enter a valid phone number';
        }
        return undefined;
      case 'website':
        if (value && !/^https?:\/\/.+/.test(value)) {
          return 'Please enter a valid URL (include http:// or https://)';
        }
        return undefined;
      default:
        return undefined;
    }
  };

  const handleInputChange = (field: string, value: string) => {
    setUser(prev => ({
      ...prev,
      [field]: value
    }));

    setTouched(prev => ({ ...prev, [field]: true }));

    const fieldError = validateField(field, value);
    setErrors(prev => ({
      ...prev,
      [field]: fieldError
    }));
  };

  const handleBlur = (field: string) => {
    setTouched(prev => ({ ...prev, [field]: true }));
    const value = field.includes('.') 
      ? field.split('.').reduce((obj, key) => obj?.[key], user as any)
      : user[field as keyof UserForm];
    
    const fieldError = validateField(field, value);
    setErrors(prev => ({
      ...prev,
      [field]: fieldError
    }));
  };

  const validateForm = (): boolean => {
    const newErrors: FormErrors = {};
    
    newErrors.name = validateField('name', user.name);
    newErrors.email = validateField('email', user.email);
    newErrors.phone = validateField('phone', user.phone);
    newErrors.website = validateField('website', user.website);

    setErrors(newErrors);
    setTouched({
      name: true,
      email: true,
      phone: true,
      website: true
    });

    return !Object.values(newErrors).some(error => error);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setLoading(true);

    try {
      await userService.addUser(user);
      navigate('/users');
    } catch (error) {
      console.error('Error creating user:', error);
      alert('Error creating user. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setUser({
      name: '',
      email: '',
      phone: '',
      website: '',
      address: {
        street: '',
        suite: '',
        city: '',
        zipcode: '',
        geo: {
          lat: '',
          lng: ''
        }
      },
      company: {
        name: '',
        catchPhrase: '',
        bs: ''
      }
    });
    setErrors({});
    setTouched({});
  };

  return (
    <div className="add-user-container">
      <div className="header">
        <h1>Add New User</h1>
        <button className="btn btn-secondary" onClick={() => navigate('/users')}>
          Back to Users
        </button>
      </div>

      <form onSubmit={handleSubmit} className="user-form">
        <div className="form-section">
          <h2>Personal Information</h2>
          
          <div className="form-group">
            <label htmlFor="name">Name *</label>
            <input
              type="text"
              id="name"
              value={user.name}
              onChange={(e) => handleInputChange('name', e.target.value)}
              onBlur={() => handleBlur('name')}
              className={`form-control ${touched.name && errors.name ? 'error' : ''}`}
              placeholder="Enter full name"
            />
            {touched.name && errors.name && (
              <div className="error-message">{errors.name}</div>
            )}
          </div>

          <div className="form-group">
            <label htmlFor="email">Email *</label>
            <input
              type="email"
              id="email"
              value={user.email}
              onChange={(e) => handleInputChange('email', e.target.value)}
              onBlur={() => handleBlur('email')}
              className={`form-control ${touched.email && errors.email ? 'error' : ''}`}
              placeholder="Enter email address"
            />
            {touched.email && errors.email && (
              <div className="error-message">{errors.email}</div>
            )}
          </div>

          <div className="form-group">
            <label htmlFor="phone">Phone</label>
            <input
              type="tel"
              id="phone"
              value={user.phone}
              onChange={(e) => handleInputChange('phone', e.target.value)}
              onBlur={() => handleBlur('phone')}
              className={`form-control ${touched.phone && errors.phone ? 'error' : ''}`}
              placeholder="Enter phone number"
            />
            {touched.phone && errors.phone && (
              <div className="error-message">{errors.phone}</div>
            )}
          </div>

          <div className="form-group">
            <label htmlFor="website">Website</label>
            <input
              type="url"
              id="website"
              value={user.website}
              onChange={(e) => handleInputChange('website', e.target.value)}
              onBlur={() => handleBlur('website')}
              className={`form-control ${touched.website && errors.website ? 'error' : ''}`}
              placeholder="Enter website URL"
            />
            {touched.website && errors.website && (
              <div className="error-message">{errors.website}</div>
            )}
          </div>
        </div>

        <div className="form-section">
          <h2>Company Information</h2>
          
          <div className="form-group">
            <label htmlFor="company.name">Company Name</label>
            <input
              type="text"
              id="company.name"
              value={user.company.name}
              onChange={(e) => handleInputChange('company.name', e.target.value)}
              className="form-control"
              placeholder="Enter company name"
            />
          </div>

          <div className="form-group">
            <label htmlFor="company.catchPhrase">Catch Phrase</label>
            <input
              type="text"
              id="company.catchPhrase"
              value={user.company.catchPhrase}
              onChange={(e) => handleInputChange('company.catchPhrase', e.target.value)}
              className="form-control"
              placeholder="Enter company catch phrase"
            />
          </div>

          <div className="form-group">
            <label htmlFor="company.bs">Business</label>
            <input
              type="text"
              id="company.bs"
              value={user.company.bs}
              onChange={(e) => handleInputChange('company.bs', e.target.value)}
              className="form-control"
              placeholder="Enter business description"
            />
          </div>
        </div>

        <div className="form-section">
          <h2>Address Information</h2>
          
          <div className="form-group">
            <label htmlFor="address.street">Street</label>
            <input
              type="text"
              id="address.street"
              value={user.address.street}
              onChange={(e) => handleInputChange('address.street', e.target.value)}
              className="form-control"
              placeholder="Enter street address"
            />
          </div>

          <div className="form-group">
            <label htmlFor="address.suite">Suite</label>
            <input
              type="text"
              id="address.suite"
              value={user.address.suite}
              onChange={(e) => handleInputChange('address.suite', e.target.value)}
              className="form-control"
              placeholder="Enter suite number"
            />
          </div>

          <div className="form-group">
            <label htmlFor="address.city">City</label>
            <input
              type="text"
              id="address.city"
              value={user.address.city}
              onChange={(e) => handleInputChange('address.city', e.target.value)}
              className="form-control"
              placeholder="Enter city"
            />
          </div>

          <div className="form-group">
            <label htmlFor="address.zipcode">Zipcode</label>
            <input
              type="text"
              id="address.zipcode"
              value={user.address.zipcode}
              onChange={(e) => handleInputChange('address.zipcode', e.target.value)}
              className="form-control"
              placeholder="Enter zipcode"
            />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="address.geo.lat">Latitude</label>
              <input
                type="text"
                id="address.geo.lat"
                value={user.address.geo.lat}
                onChange={(e) => handleInputChange('address.geo.lat', e.target.value)}
                className="form-control"
                placeholder="Enter latitude"
              />
            </div>

            <div className="form-group">
              <label htmlFor="address.geo.lng">Longitude</label>
              <input
                type="text"
                id="address.geo.lng"
                value={user.address.geo.lng}
                onChange={(e) => handleInputChange('address.geo.lng', e.target.value)}
                className="form-control"
                placeholder="Enter longitude"
              />
            </div>
          </div>
        </div>

        <div className="form-actions">
          <button type="button" onClick={resetForm} className="btn btn-secondary">
            Reset Form
          </button>
          <button 
            type="submit" 
            disabled={loading || Object.keys(errors).some(key => errors[key as keyof FormErrors])}
            className="btn btn-primary"
          >
            {loading ? 'Adding User...' : 'Add User'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default AddUser;
