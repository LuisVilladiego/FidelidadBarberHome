import { useState, useEffect, useCallback } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import apiService, { User, AuthTokens, LoginCredentials, RegisterData, OTPRequest, OTPVerify } from './api'

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
}

export const useAuth = () => {
  const [authState, setAuthState] = useState<AuthState>({
    user: null,
    isAuthenticated: false,
    isLoading: true
  })

  const navigate = useNavigate()
  const queryClient = useQueryClient()

  // Verificar autenticación al cargar
  useEffect(() => {
    const checkAuth = async () => {
      try {
        if (apiService.isAuthenticated()) {
          const user = apiService.getStoredUser()
          if (user) {
            setAuthState({
              user,
              isAuthenticated: true,
              isLoading: false
            })
          } else {
            // Token existe pero no hay usuario, obtener datos actualizados
            const currentUser = await apiService.getCurrentUser()
            setAuthState({
              user: currentUser,
              isAuthenticated: true,
              isLoading: false
            })
            localStorage.setItem('user', JSON.stringify(currentUser))
          }
        } else {
          setAuthState({
            user: null,
            isAuthenticated: false,
            isLoading: false
          })
        }
      } catch (error) {
        console.error('Error verificando autenticación:', error)
        setAuthState({
          user: null,
          isAuthenticated: false,
          isLoading: false
        })
        apiService.logout()
      }
    }

    checkAuth()
  }, [])

  const login = useMutation({
    mutationFn: async (credentials: LoginCredentials) => {
      const tokens = await apiService.login(credentials)
      const user = await apiService.getCurrentUser()
      
      localStorage.setItem('access_token', tokens.access_token)
      localStorage.setItem('refresh_token', tokens.refresh_token)
      localStorage.setItem('user', JSON.stringify(user))
      
      return { tokens, user }
    },
    onSuccess: (data) => {
      setAuthState({
        user: data.user,
        isAuthenticated: true,
        isLoading: false
      })
      toast.success('¡Bienvenido a BarberHome!')
      navigate('/dashboard')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Error al iniciar sesión')
    }
  })

  const register = useMutation({
    mutationFn: async (userData: RegisterData) => {
      const user = await apiService.register(userData)
      return user
    },
    onSuccess: () => {
      toast.success('¡Registro exitoso! Verifica tu teléfono con el código SMS')
      navigate('/login')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Error al registrarse')
    }
  })

  const requestOTP = useMutation({
    mutationFn: async (otpRequest: OTPRequest) => {
      return await apiService.requestOTP(otpRequest)
    },
    onSuccess: () => {
      toast.success('Código OTP enviado a tu teléfono')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Error enviando código OTP')
    }
  })

  const verifyOTP = useMutation({
    mutationFn: async (otpVerify: OTPVerify) => {
      return await apiService.verifyOTP(otpVerify)
    },
    onSuccess: () => {
      toast.success('Código OTP verificado correctamente')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Código OTP inválido')
    }
  })

  const logout = useCallback(() => {
    apiService.logout()
    setAuthState({
      user: null,
      isAuthenticated: false,
      isLoading: false
    })
    queryClient.clear()
    toast.success('Sesión cerrada correctamente')
    navigate('/login')
  }, [navigate, queryClient])

  const updateProfile = useMutation({
    mutationFn: async (userData: Partial<User>) => {
      return await apiService.updateProfile(userData)
    },
    onSuccess: (updatedUser) => {
      setAuthState(prev => ({
        ...prev,
        user: updatedUser
      }))
      localStorage.setItem('user', JSON.stringify(updatedUser))
      toast.success('Perfil actualizado correctamente')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Error actualizando perfil')
    }
  })

  return {
    ...authState,
    login: login.mutate,
    register: register.mutate,
    requestOTP: requestOTP.mutate,
    verifyOTP: verifyOTP.mutate,
    logout,
    updateProfile: updateProfile.mutate,
    isLoggingIn: login.isPending,
    isRegistering: register.isPending,
    isRequestingOTP: requestOTP.isPending,
    isVerifyingOTP: verifyOTP.isPending,
    isUpdatingProfile: updateProfile.isPending
  }
}

// Hook para obtener datos del usuario actual
export const useCurrentUser = () => {
  return useQuery({
    queryKey: ['currentUser'],
    queryFn: apiService.getCurrentUser,
    enabled: apiService.isAuthenticated(),
    staleTime: 5 * 60 * 1000, // 5 minutos
  })
}

// Hook para obtener billetera
export const useWallet = () => {
  return useQuery({
    queryKey: ['wallet'],
    queryFn: apiService.getWallet,
    enabled: apiService.isAuthenticated(),
    staleTime: 2 * 60 * 1000, // 2 minutos
    refetchInterval: 5 * 60 * 1000, // Refetch cada 5 minutos
  })
}

// Hook para obtener transacciones
export const useTransactions = (skip = 0, limit = 100) => {
  return useQuery({
    queryKey: ['transactions', skip, limit],
    queryFn: () => apiService.getTransactions(skip, limit),
    enabled: apiService.isAuthenticated(),
    staleTime: 2 * 60 * 1000, // 2 minutos
  })
}

// Hook para obtener estadísticas de transacciones
export const useTransactionStats = () => {
  return useQuery({
    queryKey: ['transactionStats'],
    queryFn: apiService.getTransactionStats,
    enabled: apiService.isAuthenticated(),
    staleTime: 5 * 60 * 1000, // 5 minutos
  })
}

// Hook para escanear QR
export const useQRScanner = () => {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: apiService.scanQRCode,
    onSuccess: (transaction) => {
      toast.success(`¡${transaction.amount} puntos acreditados!`)
      // Invalidar queries relacionadas
      queryClient.invalidateQueries({ queryKey: ['wallet'] })
      queryClient.invalidateQueries({ queryKey: ['transactions'] })
      queryClient.invalidateQueries({ queryKey: ['transactionStats'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Error escaneando código QR')
    }
  })
}

// Hook para redimir puntos
export const useRedeemPoints = () => {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: ({ amount, description, metadata }: { amount: number; description: string; metadata?: any }) =>
      apiService.redeemPoints(amount, description, metadata),
    onSuccess: (transaction) => {
      toast.success(`¡${Math.abs(transaction.amount)} puntos redimidos!`)
      // Invalidar queries relacionadas
      queryClient.invalidateQueries({ queryKey: ['wallet'] })
      queryClient.invalidateQueries({ queryKey: ['transactions'] })
      queryClient.invalidateQueries({ queryKey: ['transactionStats'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Error redimiendo puntos')
    }
  })
}

// Hook para obtener productos
export const useProducts = (skip = 0, limit = 100, category?: string) => {
  return useQuery({
    queryKey: ['products', skip, limit, category],
    queryFn: () => apiService.getProducts(skip, limit, category),
    staleTime: 5 * 60 * 1000, // 5 minutos
  })
}

// Hook para obtener un producto específico
export const useProduct = (id: string) => {
  return useQuery({
    queryKey: ['product', id],
    queryFn: () => apiService.getProduct(id),
    enabled: !!id,
    staleTime: 10 * 60 * 1000, // 10 minutos
  })
}

// Hook para obtener pedidos
export const useOrders = (skip = 0, limit = 100) => {
  return useQuery({
    queryKey: ['orders', skip, limit],
    queryFn: () => apiService.getOrders(skip, limit),
    enabled: apiService.isAuthenticated(),
    staleTime: 2 * 60 * 1000, // 2 minutos
  })
}

// Hook para crear pedido
export const useCreateOrder = () => {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: apiService.createOrder,
    onSuccess: (order) => {
      toast.success(`Pedido #${order.id} creado correctamente`)
      // Invalidar queries relacionadas
      queryClient.invalidateQueries({ queryKey: ['orders'] })
      queryClient.invalidateQueries({ queryKey: ['wallet'] })
      queryClient.invalidateQueries({ queryKey: ['transactions'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Error creando pedido')
    }
  })
}

// Hook para obtener PQRS
export const usePQRS = (skip = 0, limit = 100) => {
  return useQuery({
    queryKey: ['pqrs', skip, limit],
    queryFn: () => apiService.getPQRS(skip, limit),
    enabled: apiService.isAuthenticated(),
    staleTime: 2 * 60 * 1000, // 2 minutos
  })
}

// Hook para crear PQRS
export const useCreatePQR = () => {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: apiService.createPQR,
    onSuccess: (pqr) => {
      toast.success(`PQRS #${pqr.id} creada correctamente`)
      queryClient.invalidateQueries({ queryKey: ['pqrs'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Error creando PQRS')
    }
  })
}

// Hook para administradores - estadísticas
export const useAdminStats = () => {
  return useQuery({
    queryKey: ['adminStats'],
    queryFn: apiService.getStats,
    enabled: apiService.isAuthenticated(),
    staleTime: 5 * 60 * 1000, // 5 minutos
  })
}

// Hook para administradores - códigos QR
export const useAdminQRCodes = (skip = 0, limit = 100) => {
  return useQuery({
    queryKey: ['adminQRCodes', skip, limit],
    queryFn: () => apiService.getQRCodes(skip, limit),
    enabled: apiService.isAuthenticated(),
    staleTime: 2 * 60 * 1000, // 2 minutos
  })
}

// Hook para crear código QR (admin)
export const useCreateQRCode = () => {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: apiService.createQRCode,
    onSuccess: (qrCode) => {
      toast.success(`Código QR ${qrCode.code} creado correctamente`)
      queryClient.invalidateQueries({ queryKey: ['adminQRCodes'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Error creando código QR')
    }
  })
}


