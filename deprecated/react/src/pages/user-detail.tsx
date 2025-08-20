import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { userService } from '../services/userService';
import type { User } from '../types/User';
import './UserDetail.css';

const UserDetail = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [user, setUser] = useState<User | null>(null);
  const [editedUser, setEditedUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [isEditing, setIsEditing] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (id) {
      loadUser(parseInt(id));
    }
  }, [id]);

  const loadUser = async (userId: number) => {
    try {
      setLoading(true);
      const userData = await userService.getUserById(userId);
      setUser(userData);
      setEditedUser(userData);
    } catch (error) {
      console.error('Error loading user:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (field: string, value: string) => {
    if (field.includes('.')) {
      const [section, subField] = field.split('.');
      setEditedUser(prev => ({
        ...prev!,
        [section]: {
          ...(prev![section as keyof User] as any),
          [subField]: value
        }
      }));
    } else if (field.includes('geo.')) {
      const geoField = field.split('.')[1];
      setEditedUser(prev => ({
        ...prev!,
        address: {
          ...prev!.address,
          geo: {
            ...prev!.address.geo,
            [geoField]: value
          }
        }
      }));
    } else {
      setEditedUser(prev => ({
        ...prev!,
        [field]: value
      }));
    }
  };

  const toggleEdit = () => {
    if (isEditing) {
      cancelEdit();
    } else {
      setIsEditing(true);
      setEditedUser({ ...user! });
    }
  };

  const cancelEdit = () => {
    setIsEditing(false);
    setEditedUser({ ...user! });
  };

  const saveChanges = async () => {
    if (!editedUser) return;

    try {
      setSaving(true);
      const updatedUser = await userService.updateUser(editedUser);
      setUser(updatedUser);
      setIsEditing(false);
    } catch (error) {
      console.error('Error updating user:', error);
      alert('Error updating user. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  const goBack = () => {
    navigate('/users');
  };

  if (loading) {
    return (
      <div className="user-detail-container">
        <div className="loading">
          <p>Loading user details...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="user-detail-container">
        <div className="error">
          <p>User not found</p>
          <button className="btn btn-primary" onClick={goBack}>
            Back to Users
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="user-detail-container">
      <div className="header">
        <h1>User Details</h1>
        <div className="header-actions">
          <button className="btn btn-secondary" onClick={goBack}>
            Back to Users
          </button>
          <button className="btn btn-primary" onClick={toggleEdit}>
            {isEditing ? 'Cancel Edit' : 'Edit User'}
          </button>
        </div>
      </div>

      <div className="user-content">
        <div className="user-card">
          <div className="user-header">
            <div className="user-avatar">
              <span>{user.name.charAt(0)}</span>
            </div>
            <div className="user-info">
              <h2>{user.name}</h2>
              <p className="user-email">{user.email}</p>
              <p className="user-company">{user.company.name}</p>
            </div>
          </div>

          <div className="user-sections">
            {/* Personal Information */}
            <div className="section">
              <h3>Personal Information</h3>
              <div className="info-grid">
                <div className="info-item">
                  <label>Name:</label>
                  {!isEditing ? (
                    <span>{user.name}</span>
                  ) : (
                    <input
                      value={editedUser?.name || ''}
                      onChange={(e) => handleInputChange('name', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item">
                  <label>Email:</label>
                  {!isEditing ? (
                    <span>{user.email}</span>
                  ) : (
                    <input
                      value={editedUser?.email || ''}
                      onChange={(e) => handleInputChange('email', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item">
                  <label>Phone:</label>
                  {!isEditing ? (
                    <span>{user.phone}</span>
                  ) : (
                    <input
                      value={editedUser?.phone || ''}
                      onChange={(e) => handleInputChange('phone', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item">
                  <label>Website:</label>
                  {!isEditing ? (
                    <span>{user.website}</span>
                  ) : (
                    <input
                      value={editedUser?.website || ''}
                      onChange={(e) => handleInputChange('website', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
              </div>
            </div>

            {/* Address Information */}
            <div className="section">
              <h3>Address Information</h3>
              <div className="info-grid">
                <div className="info-item">
                  <label>Street:</label>
                  {!isEditing ? (
                    <span>{user.address.street}</span>
                  ) : (
                    <input
                      value={editedUser?.address.street || ''}
                      onChange={(e) => handleInputChange('address.street', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item">
                  <label>Suite:</label>
                  {!isEditing ? (
                    <span>{user.address.suite}</span>
                  ) : (
                    <input
                      value={editedUser?.address.suite || ''}
                      onChange={(e) => handleInputChange('address.suite', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item">
                  <label>City:</label>
                  {!isEditing ? (
                    <span>{user.address.city}</span>
                  ) : (
                    <input
                      value={editedUser?.address.city || ''}
                      onChange={(e) => handleInputChange('address.city', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item">
                  <label>Zip Code:</label>
                  {!isEditing ? (
                    <span>{user.address.zipcode}</span>
                  ) : (
                    <input
                      value={editedUser?.address.zipcode || ''}
                      onChange={(e) => handleInputChange('address.zipcode', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item">
                  <label>Latitude:</label>
                  {!isEditing ? (
                    <span>{user.address.geo.lat}</span>
                  ) : (
                    <input
                      value={editedUser?.address.geo.lat || ''}
                      onChange={(e) => handleInputChange('geo.lat', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item">
                  <label>Longitude:</label>
                  {!isEditing ? (
                    <span>{user.address.geo.lng}</span>
                  ) : (
                    <input
                      value={editedUser?.address.geo.lng || ''}
                      onChange={(e) => handleInputChange('geo.lng', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
              </div>
            </div>

            {/* Company Information */}
            <div className="section">
              <h3>Company Information</h3>
              <div className="info-grid">
                <div className="info-item">
                  <label>Company Name:</label>
                  {!isEditing ? (
                    <span>{user.company.name}</span>
                  ) : (
                    <input
                      value={editedUser?.company.name || ''}
                      onChange={(e) => handleInputChange('company.name', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item">
                  <label>Catch Phrase:</label>
                  {!isEditing ? (
                    <span>{user.company.catchPhrase}</span>
                  ) : (
                    <input
                      value={editedUser?.company.catchPhrase || ''}
                      onChange={(e) => handleInputChange('company.catchPhrase', e.target.value)}
                      className="edit-input"
                    />
                  )}
                </div>
                <div className="info-item full-width">
                  <label>Business Strategy:</label>
                  {!isEditing ? (
                    <span>{user.company.bs}</span>
                  ) : (
                    <textarea
                      value={editedUser?.company.bs || ''}
                      onChange={(e) => handleInputChange('company.bs', e.target.value)}
                      className="edit-textarea"
                    />
                  )}
                </div>
              </div>
            </div>
          </div>

          {isEditing && (
            <div className="edit-actions">
              <button className="btn btn-secondary" onClick={cancelEdit}>
                Cancel
              </button>
              <button className="btn btn-primary" onClick={saveChanges} disabled={saving}>
                {saving ? 'Saving...' : 'Save Changes'}
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default UserDetail; 