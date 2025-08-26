import { LoginRequest, LoginVerifyRequest, OTPResponse, LoginResponse } from '@/types/auth';

const API_BASE = window.location.origin;

export class AuthAPI {
  static async requestOTP(data: LoginRequest): Promise<OTPResponse> {
    try {
      const formData = new FormData();
      formData.append('identifier', data.identifier);
      
      const response = await fetch(`${API_BASE}/admin/request-otp`, {
        method: 'POST',
        body: formData,
      });
      
      const result = await response.json();
      return result;
    } catch (error) {
      console.error('Failed to request OTP:', error);
      return { success: false, message: 'Network error' };
    }
  }

  static async verifyOTP(data: LoginVerifyRequest): Promise<LoginResponse> {
    try {
      console.log('🔍 API_DEBUG: Sending OTP verification request...');
      const formData = new FormData();
      formData.append('identifier', data.identifier);
      formData.append('otp', data.code);
      
      const response = await fetch(`${API_BASE}/admin/login`, {
        method: 'POST',
        body: formData,
        credentials: 'include', // Include cookies
        headers: {
          'Accept': 'application/json', // Request JSON response
          'X-Requested-With': 'XMLHttpRequest' // Mark as API request
        }
      });
      
      console.log('🔍 API_DEBUG: Response received:', {
        status: response.status,
        statusText: response.statusText,
        redirected: response.redirected,
        url: response.url,
        headers: Object.fromEntries(response.headers.entries())
      });
      
      if (response.status === 200) {
        // Try to parse as JSON first (new behavior)
        const contentType = response.headers.get('content-type');
        console.log('🔍 API_DEBUG: Content-Type:', contentType);
        
        if (contentType && contentType.includes('application/json')) {
          console.log('🔍 API_DEBUG: Got JSON response, parsing...');
          const jsonResult = await response.json();
          console.log('🔍 API_DEBUG: JSON result:', jsonResult);
          return jsonResult;
        } else {
          console.log('🔍 API_DEBUG: Got non-JSON response (likely HTML redirect)');
          // Fallback: try to get user info if session was created
          const userInfo = await this.getCurrentUser();
          console.log('🔍 API_DEBUG: Fallback user info:', { hasUser: !!userInfo, userInfo });
          
          if (userInfo && userInfo.is_admin) {
            console.log('🔍 API_DEBUG: Session was created successfully');
            return { 
              success: true, 
              user: userInfo,
              message: 'Login successful' 
            };
          }
        }
      }
      
      console.log('🔍 API_DEBUG: Login failed - returning false');
      return { success: false, message: 'Invalid OTP or insufficient permissions' };
    } catch (error) {
      console.error('🔍 API_DEBUG: Exception during OTP verification:', error);
      return { success: false, message: 'Network error' };
    }
  }

  static async getCurrentUser() {
    try {
      const response = await fetch(`${API_BASE}/admin/me`, {
        credentials: 'include',
      });
      
      if (response.ok) {
        const user = await response.json();
        return user;
      }
      
      return null;
    } catch (error) {
      console.error('Failed to get current user:', error);
      return null;
    }
  }

  static async logout(): Promise<void> {
    try {
      await fetch(`${API_BASE}/admin/logout`, {
        method: 'GET',
        credentials: 'include',
      });
    } catch (error) {
      console.error('Failed to logout:', error);
    }
  }
}