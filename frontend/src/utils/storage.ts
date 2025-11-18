/**
 * Utilidades para almacenamiento seguro de tokens
 * Usa sessionStorage en lugar de localStorage para mayor seguridad
 * Los tokens se eliminan automáticamente al cerrar la pestaña
 */

const TOKEN_KEYS = {
  ACCESS_TOKEN: 'access_token',
  REFRESH_TOKEN: 'refresh_token',
  USER: 'user'
} as const

/**
 * Almacenar token de acceso de forma segura
 */
export const setAccessToken = (token: string): void => {
  try {
    sessionStorage.setItem(TOKEN_KEYS.ACCESS_TOKEN, token)
  } catch (error) {
    console.error('Error guardando access token:', error)
  }
}

/**
 * Obtener token de acceso
 */
export const getAccessToken = (): string | null => {
  try {
    return sessionStorage.getItem(TOKEN_KEYS.ACCESS_TOKEN)
  } catch (error) {
    console.error('Error obteniendo access token:', error)
    return null
  }
}

/**
 * Almacenar token de refresh de forma segura
 */
export const setRefreshToken = (token: string): void => {
  try {
    sessionStorage.setItem(TOKEN_KEYS.REFRESH_TOKEN, token)
  } catch (error) {
    console.error('Error guardando refresh token:', error)
  }
}

/**
 * Obtener token de refresh
 */
export const getRefreshToken = (): string | null => {
  try {
    return sessionStorage.getItem(TOKEN_KEYS.REFRESH_TOKEN)
  } catch (error) {
    console.error('Error obteniendo refresh token:', error)
    return null
  }
}

/**
 * Almacenar información del usuario
 */
export const setUser = (user: any): void => {
  try {
    sessionStorage.setItem(TOKEN_KEYS.USER, JSON.stringify(user))
  } catch (error) {
    console.error('Error guardando usuario:', error)
  }
}

/**
 * Obtener información del usuario
 */
export const getUser = (): any | null => {
  try {
    const userStr = sessionStorage.getItem(TOKEN_KEYS.USER)
    return userStr ? JSON.parse(userStr) : null
  } catch (error) {
    console.error('Error obteniendo usuario:', error)
    return null
  }
}

/**
 * Limpiar todos los tokens y datos de usuario
 */
export const clearAuthData = (): void => {
  try {
    sessionStorage.removeItem(TOKEN_KEYS.ACCESS_TOKEN)
    sessionStorage.removeItem(TOKEN_KEYS.REFRESH_TOKEN)
    sessionStorage.removeItem(TOKEN_KEYS.USER)
  } catch (error) {
    console.error('Error limpiando datos de autenticación:', error)
  }
}

/**
 * Verificar si hay tokens almacenados
 */
export const hasAuthTokens = (): boolean => {
  return !!(getAccessToken() || getRefreshToken())
}

