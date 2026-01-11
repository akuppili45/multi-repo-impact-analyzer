/**
 * User Profile Component
 * 
 * Displays user information from backend-api
 * 
 * DEPENDENCY: GET /users/:id
 */

import React, { useEffect, useState } from 'react';
import { userApi } from '../services/api';
import type { User } from '../types/api';

interface UserProfileProps {
  userId: number;
}

export const UserProfile: React.FC<UserProfileProps> = ({ userId }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const userData = await userApi.getUser(userId);
        setUser(userData);

        // NON-BREAKING CHANGE SCENARIO:
        // If backend adds optional 'last_login_at' field:
        // 
        // if (userData.last_login_at) {
        //   console.log('Last login:', userData.last_login_at);
        // }
        //
        // This works fine - optional fields don't break existing code!

      } catch (err: any) {
        if (err.response?.status === 404) {
          setError('User not found');
        } else {
          setError('Failed to load user data');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchUser();
  }, [userId]);

  if (loading) {
    return <div>Loading user profile...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  if (!user) {
    return null;
  }

  return (
    <div className="user-profile">
      <h2>User Profile</h2>
      
      <div className="profile-info">
        <div className="profile-field">
          <label>ID:</label>
          <span>{user.id}</span>
        </div>

        <div className="profile-field">
          <label>Email:</label>
          <span>{user.email}</span>
        </div>

        <div className="profile-field">
          <label>Member Since:</label>
          <span>{new Date(user.created_at).toLocaleDateString()}</span>
        </div>

        {/* Future non-breaking field example:
        {user.last_login_at && (
          <div className="profile-field">
            <label>Last Login:</label>
            <span>{new Date(user.last_login_at).toLocaleDateString()}</span>
          </div>
        )}
        */}
      </div>
    </div>
  );
};

