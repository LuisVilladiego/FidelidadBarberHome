import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios'
import toast from 'react-hot-toast'
import * as storage from '../utils/storage'

// Tipos
export interface User {
  id: string
  email: string
  phone: string
  first_name: string
  last_name: string
  role: 'client' | 'admin' | 'barber'
  is_active: boolean
  is_verified: boolean  // Verificación por teléfono
  email_verified: boolean  // Verificación por email
  profile_picture?: string | null
  created_at: string
  last_login?: string
}

export interface Wallet {
  id: string
  user_id: string
  balance: number
  total_earned: number
  total_redeemed: number
  created_at: string
}

export interface Transaction {
  id: string
  wallet_id: string
  user_id: string
  type: 'qr_scan' | 'redemption' | 'purchase' | 'refund' | 'bonus'
  amount: number
  description?: string
  metadata?: string
  created_at: string
}

export interface QRCode {
  id: string
  code: string
  value: number
  description?: string
  status: 'active' | 'used' | 'expired'
  issued_by: string
  used_by_user?: string
  used_at?: string
  expires_at?: string
  max_uses?: number | null
  use_count: number
  created_at: string
}

export interface Product {
  id: string
  title: string
  description?: string
  price: number
  price_points: number
  stock: number
  images?: string[]
  category?: string
  is_active: boolean
  created_at: string
  updated_at?: string
}

export interface Order {
  id: string
  user_id: string
  total_price: number
  total_points: number
  status: 'pending' | 'confirmed' | 'processing' | 'shipped' | 'delivered' | 'cancelled'
  shipping_address?: string
  notes?: string
  created_at: string
  updated_at?: string
  items: OrderItem[]
}

export interface OrderItem {
  id: string
  product_id: string
  quantity: number
  unit_price: number
  unit_points: number
  total_price: number
  total_points: number
  product: Product
}

export interface PQR {
  id: string
  user_id: string
  type: 'petition' | 'complaint' | 'claim' | 'suggestion'
  title: string
  message: string
  status: 'open' | 'in_progress' | 'resolved' | 'closed'
  response?: string
  responded_by?: string
  responded_at?: string
  created_at: string
  updated_at?: string
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterData {
  email: string
  phone: string
  first_name: string
  last_name: string
  password: string
}

export interface OTPRequest {
  phone: string
}

export interface OTPVerify {
  phone: string
  code: string
}

export interface EmailOTPRequest {
  email: string
}

export interface EmailOTPVerify {
  email: string
  code: string
}

// Configuración de Axios
// En desarrollo, usar el proxy de Vite (ruta relativa)
// En producción, usar la URL completa del backend
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

class ApiService {
  private api: AxiosInstance

  constructor() {
    this.api = axios.create({
      baseURL: `${API_BASE_URL}/api/v1`,
      timeout: 10000, // Reducir timeout a 10 segundos para evitar esperas largas
      headers: {
        'Content-Type': 'application/json',
      },
    })

    this.setupInterceptors()
  }

  private setupInterceptors() {
    // Request interceptor para añadir token
    this.api.interceptors.request.use(
      (config: any) => {
        // Si la petición tiene skipAuthRefresh, no añadir token
        if (config.skipAuthRefresh) {
          delete config.skipAuthRefresh
          return config
        }
        
        const token = storage.getAccessToken()
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
          console.log('Token añadido a la petición:', config.url)
        } else {
          console.warn('No hay token disponible para la petición:', config.url)
        }
        return config
      },
      (error) => {
        return Promise.reject(error)
      }
    )

    // Response interceptor para manejar errores
    this.api.interceptors.response.use(
      (response: AxiosResponse) => {
        return response
      },
      async (error) => {
        const originalRequest = error.config

        // No intentar refrescar token si:
        // 1. Ya se intentó refrescar esta petición
        // 2. Es la petición de refresh misma
        // 3. Es la petición de login o registro
        // 4. La petición tiene skipAuthRefresh
        const isRefreshRequest = originalRequest.url?.includes('/auth/refresh')
        const isAuthRequest = originalRequest.url?.includes('/auth/login') || 
                             originalRequest.url?.includes('/auth/register')
        const skipRefresh = (originalRequest as any).skipAuthRefresh
        
        // Verificar si es un error de autenticación (401 o 403 con "Not authenticated")
        const isAuthError = error.response?.status === 401 || 
                           (error.response?.status === 403 && 
                            (error.response?.data?.detail === 'Not authenticated' || 
                             error.response?.data?.detail?.includes('Not authenticated')))
        
        if (isAuthError && 
            !originalRequest._retry && 
            !isRefreshRequest && 
            !isAuthRequest &&
            !skipRefresh) {
          originalRequest._retry = true

          try {
            const refreshToken = storage.getRefreshToken()
            if (refreshToken) {
              // Intentar refrescar el token directamente usando axios sin interceptor
              // para evitar bucles infinitos - crear una instancia nueva sin interceptores
              const refreshResponse = await axios.create({
                baseURL: API_BASE_URL,
                timeout: 10000
              }).post('/api/v1/auth/refresh', { refresh_token: refreshToken })
              
              const { access_token } = refreshResponse.data
              
              storage.setAccessToken(access_token)
              originalRequest.headers.Authorization = `Bearer ${access_token}`
              
              return this.api(originalRequest)
            } else {
              // No hay refresh token, limpiar y rechazar
              this.logout()
              return Promise.reject(error)
            }
          } catch (refreshError: any) {
            // Refresh token inválido, limpiar y rechazar sin reintentar
            console.warn('Refresh token inválido, limpiando sesión')
            this.logout()
            return Promise.reject(refreshError)
          }
        }
        
        // Si es un 401 o 403 de autenticación en la petición de refresh, limpiar tokens
        if ((error.response?.status === 401 || 
             (error.response?.status === 403 && 
              (error.response?.data?.detail === 'Not authenticated' || 
               error.response?.data?.detail?.includes('Not authenticated')))) && 
            isRefreshRequest) {
          this.logout()
          return Promise.reject(error)
        }

        // Manejar errores de conexión de forma más clara (solo para errores no relacionados con autenticación)
        // No mostrar toasts para peticiones de autenticación o refresh
        const isAuthRelated = originalRequest.url?.includes('/auth/') || 
                             originalRequest.url?.includes('/refresh')
        
        if (!error.response && !isAuthRelated) {
          // Error de red - servidor no está disponible
          if (error.code === 'ECONNREFUSED' || 
              error.message.includes('Network Error') ||
              error.message.includes('ERR_NETWORK') ||
              error.code === 'ERR_NETWORK') {
            console.error('Error de conexión:', {
              url: originalRequest.url,
              baseURL: originalRequest.baseURL,
              code: error.code,
              message: error.message
            })
            toast.error('No se pudo conectar con el servicio. Por favor, intenta nuevamente en unos momentos.', {
              duration: 5000
            })
          } else if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
            toast.error('La solicitud está tardando demasiado. Por favor, intenta nuevamente.', {
              duration: 5000
            })
          } else {
            toast.error('Error de conexión. Por favor, verifica tu conexión a internet e intenta nuevamente.', {
              duration: 5000
            })
          }
        } else if (error.response?.status >= 500 && !isAuthRelated) {
          // Error del servidor (solo mostrar si no es auth)
          toast.error('Ocurrió un error en el servicio. Por favor, intenta más tarde.')
        }

        return Promise.reject(error)
      }
    )
  }

  // Métodos de autenticación
  async login(credentials: LoginCredentials): Promise<AuthTokens> {
    const response = await this.api.post('/auth/login', credentials)
    return response.data
  }

  async register(userData: RegisterData): Promise<User> {
    const response = await this.api.post('/auth/register', userData)
    return response.data
  }

  async requestOTP(otpRequest: OTPRequest): Promise<{ message: string; phone: string }> {
    const response = await this.api.post('/auth/request-otp', otpRequest)
    return response.data
  }

  async verifyOTP(otpVerify: OTPVerify): Promise<{ message: string }> {
    const response = await this.api.post('/auth/verify-otp', otpVerify)
    return response.data
  }

  async requestEmailOTP(emailOTPRequest: EmailOTPRequest): Promise<{ message: string; email: string }> {
    const response = await this.api.post('/auth/request-email-otp', emailOTPRequest)
    return response.data
  }

  async verifyEmailOTP(emailOTPVerify: EmailOTPVerify): Promise<{ message: string }> {
    const response = await this.api.post('/auth/verify-email-otp', emailOTPVerify)
    return response.data
  }

  async requestPasswordReset(email?: string, phone?: string): Promise<{ message: string }> {
    const payload = email ? { email } : { phone }
    const response = await this.api.post('/auth/request-password-reset', payload)
    return response.data
  }

  async verifyResetCode(email: string | undefined, code: string, phone?: string): Promise<{ message: string; verified: boolean }> {
    const payload = email ? { email, code } : { phone, code }
    const response = await this.api.post('/auth/verify-reset-code', payload)
    return response.data
  }

  async resetPassword(email: string | undefined, code: string, newPassword: string, phone?: string): Promise<{ message: string }> {
    const payload = email 
      ? { email, code, new_password: newPassword }
      : { phone, code, new_password: newPassword }
    const response = await this.api.post('/auth/reset-password', payload)
    return response.data
  }

  async refreshToken(refreshToken: string): Promise<AuthTokens> {
    try {
      const response = await this.api.post('/auth/refresh', { refresh_token: refreshToken })
      return response.data
    } catch (error: any) {
      // Si el refresh falla, limpiar tokens
      this.logout()
      throw error
    }
  }

  async getCurrentUser(): Promise<User> {
    const response = await this.api.get('/auth/me')
    return response.data
  }

  async updateProfile(userData: Partial<User>): Promise<User> {
    const response = await this.api.put('/auth/me', userData)
    return response.data
  }

  async uploadProfilePicture(file: File): Promise<User> {
    const formData = new FormData()
    formData.append('file', file)
    const response = await this.api.post('/users/me/profile-picture', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  }

  async deleteProfilePicture(): Promise<User> {
    const response = await this.api.delete('/users/me/profile-picture')
    return response.data
  }

  async changePassword(currentPassword: string, newPassword: string): Promise<void> {
    const response = await this.api.post('/auth/change-password', {
      current_password: currentPassword,
      new_password: newPassword
    })
    return response.data
  }

  async checkPasswordStrength(password: string): Promise<any> {
    const response = await this.api.post('/auth/check-password-strength', {
      password
    })
    return response.data
  }

  // Métodos de billetera y puntos
  async getWallet(): Promise<Wallet> {
    const response = await this.api.get('/qr/wallet')
    return response.data
  }

  async getTransactions(skip = 0, limit = 100): Promise<Transaction[]> {
    const response = await this.api.get(`/qr/transactions?skip=${skip}&limit=${limit}`)
    return response.data
  }

  async getTransactionStats(): Promise<any> {
    const response = await this.api.get('/qr/stats')
    return response.data
  }

  async scanQRCode(code: string): Promise<Transaction> {
    console.log('Enviando código QR al backend:', code)
    
    // Verificar que el token esté disponible antes de hacer la petición
    const token = storage.getAccessToken()
    if (!token) {
      console.error('No hay token de acceso disponible')
      const error: any = new Error('No estás autenticado. Por favor inicia sesión.')
      error.response = { status: 403, data: { detail: 'Not authenticated' } }
      throw error
    }
    
    console.log('Token disponible, enviando petición con autenticación')
    
    try {
      const response = await this.api.post('/qr/scan-qr', { code })
      console.log('Respuesta del backend recibida:', response.data)
      console.log('Status de la respuesta:', response.status)
      return response.data
    } catch (error: any) {
      console.error('Error en scanQRCode:', error)
      console.error('Error response:', error.response?.data)
      console.error('Error status:', error.response?.status)
      
      // El interceptor manejará el refresh del token si es necesario
      throw error
    }
  }

  async redeemPoints(amount: number, description: string, metadata?: any): Promise<Transaction> {
    const response = await this.api.post('/qr/redeem', {
      type: 'redemption',
      amount,
      description,
      metadata
    })
    return response.data
  }

  // Métodos de productos
  async getProducts(skip = 0, limit = 100, category?: string): Promise<Product[]> {
    const params = new URLSearchParams({ skip: skip.toString(), limit: limit.toString() })
    if (category) params.append('category', category)
    
    const response = await this.api.get(`/products?${params}`)
    return response.data
  }

  async getProduct(id: string): Promise<Product> {
    const response = await this.api.get(`/products/${id}`)
    return response.data
  }

  // Métodos de pedidos
  async createOrder(orderData: any): Promise<Order> {
    console.log('Enviando pedido al backend:', orderData)
    try {
      const response = await this.api.post('/orders', orderData)
      console.log('Respuesta del backend recibida:', response.data)
      return response.data
    } catch (error: any) {
      console.error('Error en createOrder:', error)
      console.error('Error response:', error.response?.data)
      throw error
    }
  }

  async getOrders(skip = 0, limit = 100): Promise<Order[]> {
    const response = await this.api.get(`/orders?skip=${skip}&limit=${limit}`)
    return response.data
  }

  async getOrder(id: string): Promise<Order> {
    const response = await this.api.get(`/orders/${id}`)
    return response.data
  }

  async cancelOrder(id: string): Promise<{ message: string }> {
    const response = await this.api.put(`/orders/${id}/cancel`)
    return response.data
  }

  // Métodos de PQRS
  async createPQR(pqrData: any): Promise<PQR> {
    const response = await this.api.post('/pqrs', pqrData)
    return response.data
  }

  async getPQRS(skip = 0, limit = 100): Promise<PQR[]> {
    const response = await this.api.get(`/pqrs?skip=${skip}&limit=${limit}`)
    return response.data
  }

  async getPQR(id: string): Promise<PQR> {
    const response = await this.api.get(`/pqrs/${id}`)
    return response.data
  }

  // Métodos de administrador
  async getStats(): Promise<any> {
    const response = await this.api.get('/admin/stats')
    return response.data
  }

  async createQRCode(qrData: any): Promise<QRCode> {
    const response = await this.api.post('/qr/qr-codes', qrData)
    return response.data
  }

  async getQRCodes(skip = 0, limit = 100): Promise<QRCode[]> {
    const response = await this.api.get(`/qr/qr-codes?skip=${skip}&limit=${limit}`)
    return response.data
  }

  async getQRCodeStats(qrId: string): Promise<any> {
    const response = await this.api.get(`/qr/qr-codes/${qrId}/stats`)
    return response.data
  }

  async getQRCodeImage(qrId: string): Promise<{ code: string; image: string; value: number; status: string }> {
    const response = await this.api.get(`/qr/qr-codes/${qrId}/image`)
    return response.data
  }

  async deleteQRCode(qrId: string): Promise<{ message: string }> {
    const response = await this.api.delete(`/qr/qr-codes/${qrId}`)
    return response.data
  }

  async createProduct(productData: any): Promise<Product> {
    const response = await this.api.post('/products', productData)
    return response.data
  }

  async updateProduct(id: string, productData: any): Promise<Product> {
    const response = await this.api.put(`/products/${id}`, productData)
    return response.data
  }

  async deleteProduct(id: string): Promise<{ message: string }> {
    const response = await this.api.delete(`/products/${id}`)
    return response.data
  }

  async getAllOrders(skip = 0, limit = 100, status?: string): Promise<Order[]> {
    const params = new URLSearchParams({ skip: skip.toString(), limit: limit.toString() })
    if (status) params.append('status', status)
    
    const response = await this.api.get(`/orders/admin/all?${params}`)
    return response.data
  }

  async updateOrderStatus(id: string, status: string): Promise<{ message: string }> {
    const response = await this.api.put(`/orders/${id}/status?new_status=${status}`)
    return response.data
  }

  async getAllPQRS(skip = 0, limit = 100, status?: string): Promise<PQR[]> {
    const params = new URLSearchParams({ skip: skip.toString(), limit: limit.toString() })
    if (status) params.append('status', status)
    
    const response = await this.api.get(`/pqrs/admin/all?${params}`)
    return response.data
  }

  async updatePQR(id: string, pqrData: any): Promise<PQR> {
    const response = await this.api.put(`/pqrs/${id}`, pqrData)
    return response.data
  }

  async getPQRStats(): Promise<any> {
    const response = await this.api.get('/pqrs/admin/stats')
    return response.data
  }

  // Métodos de administrador - usuarios
  async getAllUsers(skip = 0, limit = 100): Promise<User[]> {
    const response = await this.api.get(`/users?skip=${skip}&limit=${limit}`)
    return response.data
  }

  async getUser(id: string): Promise<User> {
    const response = await this.api.get(`/users/${id}`)
    return response.data
  }

  async activateUser(id: string): Promise<{ message: string }> {
    const response = await this.api.put(`/users/${id}/activate`)
    return response.data
  }

  async deactivateUser(id: string): Promise<{ message: string }> {
    const response = await this.api.put(`/users/${id}/deactivate`)
    return response.data
  }

  async deleteUser(id: string): Promise<{ message: string }> {
    const response = await this.api.delete(`/users/${id}`)
    return response.data
  }

  // Utilidades
  logout() {
    storage.clearAuthData()
    // Limpiar cualquier flag de retry para evitar bucles
    if (this.api.defaults) {
      this.api.defaults.headers.common['Authorization'] = ''
    }
  }

  isAuthenticated(): boolean {
    return storage.hasAuthTokens()
  }

  getStoredUser(): User | null {
    return storage.getUser()
  }
}

// Instancia singleton
export const apiService = new ApiService()
export default apiService


