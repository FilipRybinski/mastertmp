import type { User } from '../types/User';

const API_URL = 'https://jsonplaceholder.typicode.com/users';

// React-style state management with hooks pattern
let users: User[] = [];
let loading = false;
let error: string | null = null;
let selectedUser: User | null = null;

const listeners: (() => void)[] = [];

const notifyListeners = () => {
  listeners.forEach(listener => listener());
};

export const userService = {
  // React-style state getters (like useState)
  getCurrentUsers: () => users,
  getLoading: () => loading,
  getError: () => error,
  getSelectedUser: () => selectedUser,
  getUserCount: () => users.length,

  // React-style subscription (like useEffect)
  subscribe: (listener: () => void) => {
    listeners.push(listener);
    return () => {
      const index = listeners.indexOf(listener);
      if (index > -1) {
        listeners.splice(index, 1);
      }
    };
  },

  async getUsers(): Promise<User[]> {
    loading = true;
    error = null;
    notifyListeners();
    
    try {
      const response = await fetch(API_URL);
      if (!response.ok) {
        throw new Error('Failed to fetch users');
      }
      users = await response.json();
      return users;
    } catch (err) {
      error = err instanceof Error ? err.message : 'Unknown error';
      throw err;
    } finally {
      loading = false;
      notifyListeners();
    }
  },

  async getUserById(id: number): Promise<User> {
    loading = true;
    error = null;
    notifyListeners();
    
    try {
      const response = await fetch(`${API_URL}/${id}`);
      if (!response.ok) {
        throw new Error('Failed to fetch user');
      }
      const userData = await response.json();
      selectedUser = userData;
      return userData;
    } catch (err) {
      error = err instanceof Error ? err.message : 'Unknown error';
      throw err;
    } finally {
      loading = false;
      notifyListeners();
    }
  },

  async addUser(user: Omit<User, 'id'>): Promise<User> {
    loading = true;
    error = null;
    notifyListeners();
    
    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(user),
      });
      if (!response.ok) {
        throw new Error('Failed to create user');
      }
      const newUser = await response.json();
      users = [...users, newUser];
      return newUser;
    } catch (err) {
      error = err instanceof Error ? err.message : 'Unknown error';
      throw err;
    } finally {
      loading = false;
      notifyListeners();
    }
  },

  async updateUser(user: User): Promise<User> {
    loading = true;
    error = null;
    notifyListeners();
    
    try {
      const response = await fetch(`${API_URL}/${user.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(user),
      });
      if (!response.ok) {
        throw new Error('Failed to update user');
      }
      const updatedUser = await response.json();
      users = users.map(u => u.id === user.id ? updatedUser : u);
      return updatedUser;
    } catch (err) {
      error = err instanceof Error ? err.message : 'Unknown error';
      throw err;
    } finally {
      loading = false;
      notifyListeners();
    }
  },

  async deleteUser(id: number): Promise<void> {
    loading = true;
    error = null;
    notifyListeners();
    
    try {
      const response = await fetch(`${API_URL}/${id}`, {
        method: 'DELETE',
      });
      if (!response.ok) {
        throw new Error('Failed to delete user');
      }
      users = users.filter(u => u.id !== id);
    } catch (err) {
      error = err instanceof Error ? err.message : 'Unknown error';
      throw err;
    } finally {
      loading = false;
      notifyListeners();
    }
  },

  async loadUsersForTesting(): Promise<User[]> {
    return this.getUsers();
  },

  clearError(): void {
    error = null;
    notifyListeners();
  },

  setSelectedUser(user: User | null): void {
    selectedUser = user;
    notifyListeners();
  }
}; 