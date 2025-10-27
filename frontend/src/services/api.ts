import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios'
import toast from 'react-hot-toast'

// Tipos
export interface User {
  id: string
  email: string
  phone: string
  first_name: string
  last_name: string
  role: 'client' | 'admin' | 'barber'
  is_active: boolean
  is_verified: boolean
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

// Configuración de Axios
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

class ApiService {
  private api: AxiosInstance

  constructor() {
    this.api = axios.create({
      baseURL: `${API_BASE_URL}/api/v1`,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    this.setupInterceptors()
  }

  private setupInterceptors() {
    // Request interceptor para añadir token
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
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

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true

          try {
            const refreshToken = localStorage.getItem('refresh_token')
            if (refreshToken) {
              const response = await this.refreshToken(refreshToken)
              const { access_token } = response.data
              
              localStorage.setItem('access_token', access_token)
              originalRequest.headers.Authorization = `Bearer ${access_token}`
              
              return this.api(originalRequest)
            }
          } catch (refreshError) {
            // Refresh token inválido, redirigir al login
            this.logout()
            window.location.href = '/login'
          }
        }

        // Mostrar error al usuario
        const message = error.response?.data?.message || error.message || 'Error desconocido'
        toast.error(message)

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

  async refreshToken(refreshToken: string): Promise<AuthTokens> {
    const response = await this.api.post('/auth/refresh', refreshToken)
    return response.data
  }

  async getCurrentUser(): Promise<User> {
    const response = await this.api.get('/auth/me')
    return response.data
  }

  async updateProfile(userData: Partial<User>): Promise<User> {
    const response = await this.api.put('/users/me', userData)
    return response.data
  }

  // Métodos de billetera y puntos
  async getWallet(): Promise<Wallet> {
    const response = await this.api.get('/points/wallet')
    return response.data
  }

  async getTransactions(skip = 0, limit = 100): Promise<Transaction[]> {
    const response = await this.api.get(`/points/transactions?skip=${skip}&limit=${limit}`)
    return response.data
  }

  async getTransactionStats(): Promise<any> {
    const response = await this.api.get('/points/stats')
    return response.data
  }

  async scanQRCode(code: string): Promise<Transaction> {
    const response = await this.api.post('/points/scan-qr', { code })
    return response.data
  }

  async redeemPoints(amount: number, description: string, metadata?: any): Promise<Transaction> {
    const response = await this.api.post('/points/redeem', {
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
    const response = await this.api.post('/orders', orderData)
    return response.data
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
    const response = await this.api.post('/points/qr-codes', qrData)
    return response.data
  }

  async getQRCodes(skip = 0, limit = 100): Promise<QRCode[]> {
    const response = await this.api.get(`/points/qr-codes?skip=${skip}&limit=${limit}`)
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
    const response = await this.api.put(`/orders/${id}/status`, { new_status: status })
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

  // Utilidades
  logout() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
  }

  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token')
  }

  getStoredUser(): User | null {
    const userStr = localStorage.getItem('user')
    return userStr ? JSON.parse(userStr) : null
  }
}

// Instancia singleton
export const apiService = new ApiService()
export default apiService


