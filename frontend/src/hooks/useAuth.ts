import { useState, useEffect, useCallback } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import apiService, { User, AuthTokens, LoginCredentials, RegisterData, OTPRequest, OTPVerify, EmailOTPRequest, EmailOTPVerify } from '../services/api'
import * as storage from '../utils/storage'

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
      // Timeout de seguridad para evitar carga infinita
      const timeoutId = setTimeout(() => {
        console.warn('Timeout en verificación de autenticación, marcando como no autenticado')
        setAuthState({
          user: null,
          isAuthenticated: false,
          isLoading: false
        })
      }, 10000) // 10 segundos máximo

      try {
        const token = storage.getAccessToken()
        const refreshToken = storage.getRefreshToken()
        
        // Si no hay tokens, marcar como no autenticado inmediatamente
        if (!token && !refreshToken) {
          clearTimeout(timeoutId)
          setAuthState({
            user: null,
            isAuthenticated: false,
            isLoading: false
          })
          return
        }
        
        if (apiService.isAuthenticated()) {
          const user = apiService.getStoredUser()
          if (user) {
            clearTimeout(timeoutId)
            setAuthState({
              user,
              isAuthenticated: true,
              isLoading: false
            })
            // Intentar actualizar el usuario en segundo plano (sin bloquear)
            apiService.getCurrentUser().then(currentUser => {
              setAuthState(prev => ({
                ...prev,
                user: currentUser
              }))
              storage.setUser(currentUser)
            }).catch(() => {
              // Si falla, mantener el usuario almacenado
            })
          } else {
            // Token existe pero no hay usuario, obtener datos actualizados
            try {
              // Agregar timeout a la petición
              const currentUser = await Promise.race([
                apiService.getCurrentUser(),
                new Promise((_, reject) => 
                  setTimeout(() => reject(new Error('Timeout')), 5000)
                )
              ]) as any
              
              clearTimeout(timeoutId)
              setAuthState({
                user: currentUser,
                isAuthenticated: true,
                isLoading: false
              })
              storage.setUser(currentUser)
            } catch (error: any) {
              clearTimeout(timeoutId)
              // Si falla obtener el usuario, limpiar tokens y marcar como no autenticado
              console.warn('No se pudo obtener usuario actual, limpiando sesión:', error)
              apiService.logout()
              setAuthState({
                user: null,
                isAuthenticated: false,
                isLoading: false
              })
            }
          }
        } else {
          clearTimeout(timeoutId)
          setAuthState({
            user: null,
            isAuthenticated: false,
            isLoading: false
          })
        }
      } catch (error) {
        clearTimeout(timeoutId)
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
      
      // Guardar tokens PRIMERO antes de hacer otras llamadas
      storage.setAccessToken(tokens.access_token)
      storage.setRefreshToken(tokens.refresh_token)
      
      // Ahora obtener el usuario con el token guardado
      const user = await apiService.getCurrentUser()
      storage.setUser(user)
      
      return { tokens, user }
    },
    onSuccess: (data) => {
      setAuthState({
        user: data.user,
        isAuthenticated: true,
        isLoading: false
      })
      toast.success('¡Bienvenido a BarberHome!')
      // Redirigir según el rol del usuario
      const redirectPath = data.user?.role === 'admin' ? '/admin' : '/dashboard'
      navigate(redirectPath)
    },
    onError: (error: any) => {
      console.error('Error en login:', error)
      
      // Mensajes de error más específicos y amigables
      if (!error.response) {
        // Servicio no está disponible
        toast.error(
          'No se pudo conectar con el servicio. Por favor verifica tu conexión e intenta nuevamente.',
          { duration: 5000 }
        )
      } else if (error.response.status === 401) {
        toast.error('Email o contraseña incorrectos. Por favor verifica tus credenciales.')
      } else if (error.response.status === 503 || error.response.status === 500) {
        toast.error('El servicio no está disponible en este momento. Por favor intenta más tarde.')
      } else {
        const errorMessage = error.response?.data?.detail || 
                           error.response?.data?.message || 
                           'Error al iniciar sesión. Por favor intenta nuevamente.'
        toast.error(errorMessage)
      }
    }
  })

  const register = useMutation({
    mutationFn: async (userData: RegisterData) => {
      const user = await apiService.register(userData)
      return user
    },
    onSuccess: () => {
      toast.success('¡Registro exitoso! Se ha enviado un SMS de bienvenida a tu teléfono y un código de verificación a tu correo electrónico.')
      navigate('/login')
    },
    onError: (error: any) => {
      console.error('Error en registro:', error)
      
      // El backend devuelve el error en 'detail' para errores de validación
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          'Error al registrarse. Por favor verifica los datos e intenta nuevamente.'
      toast.error(errorMessage)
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
    onSuccess: async () => {
      toast.success('¡Código OTP verificado correctamente! Tu cuenta ha sido verificada.')
      // Actualizar información del usuario después de verificación
      try {
        const updatedUser = await apiService.getCurrentUser()
        setAuthState(prev => ({
          ...prev,
          user: updatedUser
        }))
        localStorage.setItem('user', JSON.stringify(updatedUser))
      } catch (error) {
        console.error('Error actualizando usuario después de verificación:', error)
      }
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || error.response?.data?.message || 'Código OTP inválido')
    }
  })

  const requestEmailOTP = useMutation({
    mutationFn: async (emailOTPRequest: EmailOTPRequest) => {
      return await apiService.requestEmailOTP(emailOTPRequest)
    },
    onSuccess: () => {
      toast.success('Código de verificación enviado a tu correo electrónico. Revisa la terminal del backend (en desarrollo).')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || error.response?.data?.message || 'Error enviando código de verificación')
    }
  })

  const verifyEmailOTP = useMutation({
    mutationFn: async (emailOTPVerify: EmailOTPVerify) => {
      return await apiService.verifyEmailOTP(emailOTPVerify)
    },
    onSuccess: async () => {
      toast.success('¡Correo electrónico verificado exitosamente!')
      // Actualizar información del usuario después de verificación
      try {
        const updatedUser = await apiService.getCurrentUser()
        setAuthState(prev => ({
          ...prev,
          user: updatedUser
        }))
        localStorage.setItem('user', JSON.stringify(updatedUser))
      } catch (error) {
        console.error('Error actualizando usuario después de verificación de email:', error)
      }
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || error.response?.data?.message || 'Código OTP inválido')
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
    onSuccess: async () => {
      // Refrescar información del usuario
      const updatedUser = await apiService.getCurrentUser()
      setAuthState(prev => ({
        ...prev,
        user: updatedUser
      }))
      localStorage.setItem('user', JSON.stringify(updatedUser))
      toast.success('Perfil actualizado correctamente')
    },
    onError: (error: any) => {
      const errorMessage = error.response?.data?.detail || 'Error al actualizar el perfil'
      toast.error(errorMessage)
    }
  })

  const changePassword = useMutation({
    mutationFn: async ({ currentPassword, newPassword }: { currentPassword: string, newPassword: string }) => {
      return await apiService.changePassword(currentPassword, newPassword)
    },
    onSuccess: () => {
      toast.success('Contraseña actualizada correctamente. Serás redirigido al login para iniciar sesión con tu nueva contraseña.')
      // Cerrar sesión automáticamente después de 2 segundos
      setTimeout(() => {
        logout()
        navigate('/login')
      }, 2500)
    },
    onError: (error: any) => {
      const errorMessage = error.response?.data?.detail || error.response?.data?.message || 'Error al cambiar la contraseña'
      toast.error(errorMessage)
    }
  })

  return {
    ...authState,
    login: login.mutate,
    register: register.mutate,
    requestOTP: requestOTP.mutate,
    verifyOTP: verifyOTP.mutate,
    requestEmailOTP: requestEmailOTP.mutate,
    verifyEmailOTP: verifyEmailOTP.mutate,
    logout,
    updateProfile: updateProfile.mutate,
    changePassword: changePassword.mutate,
    isLoggingIn: login.isPending,
    isRegistering: register.isPending,
    isRequestingOTP: requestOTP.isPending,
    isVerifyingOTP: verifyOTP.isPending,
    isRequestingEmailOTP: requestEmailOTP.isPending,
    isVerifyingEmailOTP: verifyEmailOTP.isPending,
    isUpdatingProfile: updateProfile.isPending,
    isChangingPassword: changePassword.isPending
  }
}

// Hook para obtener datos del usuario actual
export const useCurrentUser = () => {
  return useQuery({
    queryKey: ['currentUser'],
    queryFn: () => apiService.getCurrentUser(),
    enabled: apiService.isAuthenticated(),
    staleTime: 5 * 60 * 1000, // 5 minutos
  })
}

// Hook para obtener billetera
export const useWallet = () => {
  return useQuery({
    queryKey: ['wallet'],
    queryFn: () => apiService.getWallet(),
    enabled: apiService.isAuthenticated(),
    staleTime: 0, // Siempre considerar datos obsoletos para refetch inmediato
    refetchOnWindowFocus: true,
    refetchOnMount: true,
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
    queryFn: () => apiService.getTransactionStats(),
    enabled: apiService.isAuthenticated(),
    staleTime: 0, // Siempre considerar datos obsoletos para refetch inmediato
    refetchOnWindowFocus: true,
    refetchOnMount: true,
  })
}

// Hook para escanear QR
export const useQRScanner = () => {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: (code: string) => apiService.scanQRCode(code),
    onSuccess: async (transaction) => {
      console.log('QR escaneado exitosamente - Respuesta completa:', transaction)
      console.log('Cantidad de puntos:', transaction.amount)
      
      const amount = typeof transaction.amount === 'number' ? transaction.amount : parseFloat(transaction.amount)
      
      if (amount && amount > 0) {
        toast.success(`¡${amount} puntos acreditados exitosamente!`)
      } else {
        toast.success('¡Puntos acreditados exitosamente!')
      }
      
      // Invalidar y refetch queries relacionadas inmediatamente
      try {
        await Promise.all([
          queryClient.invalidateQueries({ queryKey: ['wallet'], refetchType: 'active' }),
          queryClient.invalidateQueries({ queryKey: ['transactions'], refetchType: 'active' }),
          queryClient.invalidateQueries({ queryKey: ['transactionStats'], refetchType: 'active' })
        ])
        
        // Forzar refetch inmediato de la billetera
        await queryClient.refetchQueries({ queryKey: ['wallet'] })
        await queryClient.refetchQueries({ queryKey: ['transactions'] })
        
        console.log('Queries invalidadas y refrescadas correctamente')
      } catch (error) {
        console.error('Error invalidando queries:', error)
      }
    },
    onError: (error: any) => {
      console.error('Error escaneando QR:', error)
      console.error('Detalles del error:', {
        response: error.response?.data,
        status: error.response?.status,
        message: error.message
      })
      
      // Mensajes de error más amigables según el tipo de error
      let errorMessage = 'No se pudo escanear el código QR'
      
      if (!error.response) {
        // Error de red o servicio no disponible
        errorMessage = 'No se pudo conectar con el servicio. Por favor verifica tu conexión a internet e intenta nuevamente.'
      } else {
        const status = error.response?.status
        const detail = error.response?.data?.detail || ''
        const message = error.response?.data?.message || ''
        
        // Mensajes específicos según el código de estado HTTP
        if (status === 404) {
          errorMessage = 'El código QR no fue encontrado. Por favor verifica que el código sea válido y esté activo.'
        } else if (status === 400) {
          if (detail.includes('ya fue usado') || detail.includes('already used')) {
            errorMessage = 'Este código QR ya fue utilizado. Cada código solo puede ser escaneado una vez.'
          } else if (detail.includes('expirado') || detail.includes('expired')) {
            errorMessage = 'Este código QR ha expirado. Por favor solicita un nuevo código.'
          } else if (detail.includes('límite') || detail.includes('limit')) {
            errorMessage = 'Este código QR ha alcanzado su límite de usos. Ya no puede ser escaneado.'
          } else {
            errorMessage = detail || message || 'El código QR no es válido. Por favor verifica que sea un código de BarberHome.'
          }
        } else if (status === 401 || (status === 403 && (detail === 'Not authenticated' || detail.includes('Not authenticated')))) {
          // Si es un error de autenticación (401 o 403 con "Not authenticated")
          errorMessage = 'Tu sesión ha expirado o no estás autenticado. Por favor inicia sesión nuevamente.'
          
          // Redirigir al login después de mostrar el error
          setTimeout(() => {
            window.location.href = '/login'
          }, 2000)
        } else if (status === 403) {
          errorMessage = 'No tienes permiso para escanear este código QR.'
        } else if (status === 409) {
          errorMessage = 'Este código QR ya fue escaneado anteriormente. Cada código solo puede ser usado una vez.'
        } else if (status >= 500) {
          errorMessage = 'Ocurrió un error en el servicio. Por favor intenta nuevamente en unos momentos.'
        } else {
          // Usar el mensaje del backend si está disponible, o un mensaje genérico
          errorMessage = detail || message || 'No se pudo procesar el código QR. Por favor intenta nuevamente.'
        }
      }
      
      toast.error(errorMessage)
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
    mutationFn: (orderData: any) => apiService.createOrder(orderData),
    onSuccess: async (order) => {
      // Invalidar queries relacionadas inmediatamente
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['orders'] }),
        queryClient.invalidateQueries({ queryKey: ['wallet'] }),
        queryClient.invalidateQueries({ queryKey: ['transactions'] })
      ])
      
      // Obtener el nuevo saldo actualizado
      const updatedWallet = await apiService.getWallet()
      const pointsRedeemed = order.total_points || 0
      const newBalance = updatedWallet.balance || 0
      
      // Mensaje de éxito detallado
      const orderIdShort = order.id ? order.id.slice(0, 8).toUpperCase() : 'N/A'
      toast.success(
        `¡Pedido #${orderIdShort} creado exitosamente!\n` +
        `Se redimieron ${pointsRedeemed} puntos.\n` +
        `Tu nuevo saldo es: ${newBalance} puntos.\n` +
        `Recibirás un SMS de confirmación.`,
        { duration: 5000 }
      )
      
      // Disparar evento para mostrar modal de confirmación
      console.log('Disparando evento order-created con detalles:', { order, pointsRedeemed, newBalance })
      window.dispatchEvent(new CustomEvent('order-created', { 
        detail: { 
          order, 
          pointsRedeemed, 
          newBalance 
        } 
      }))
    },
    onError: (error: any) => {
      console.error('Error creando pedido:', error)
      console.error('Error completo:', {
        message: error.message,
        response: error.response?.data,
        status: error.response?.status,
        statusText: error.response?.statusText
      })
      
      let errorMessage = 'No se pudo crear el pedido. Por favor verifica los datos e intenta nuevamente.'
      
      if (error.response?.data) {
        // Priorizar detail sobre message
        errorMessage = error.response.data.detail || error.response.data.message || errorMessage
      } else if (error.message) {
        errorMessage = error.message
      }
      
      toast.error(errorMessage)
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
    queryFn: async () => {
      try {
        const data = await apiService.getStats()
        console.log('Admin stats loaded:', data)
        return data
      } catch (error: any) {
        console.error('Error loading admin stats:', error)
        toast.error(error.response?.data?.message || 'Error cargando estadísticas')
        throw error
      }
    },
    enabled: apiService.isAuthenticated(),
    staleTime: 5 * 60 * 1000, // 5 minutos
    retry: 2,
    refetchOnWindowFocus: true,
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


