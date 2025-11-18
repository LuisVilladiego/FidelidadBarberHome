import React, { useState, useEffect } from 'react'
import { IonContent, IonHeader, IonPage, IonTitle, IonToolbar, IonCard, IonCardContent, IonCardHeader, IonCardTitle, IonButton, IonInput, IonItem, IonLabel, IonSpinner, IonIcon } from '@ionic/react'
import { eyeOutline, eyeOffOutline } from 'ionicons/icons'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { useAuth } from '../hooks/useAuth'
import * as storage from '../utils/storage'

const Login: React.FC = () => {
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const { login, isLoggingIn, isAuthenticated, isLoading } = useAuth()

  // Redirigir si ya está autenticado
  useEffect(() => {
    if (!isLoading && isAuthenticated) {
      // Ya está logueado, redirigir según su rol
      const user = storage.getUser()
      if (user?.role === 'admin') {
        navigate('/admin')
      } else {
        navigate('/dashboard')
      }
    }
  }, [isAuthenticated, isLoading, navigate])

  const handleLogin = async () => {
    if (!email || !password) {
      toast.error('Por favor completa todos los campos')
      return
    }
    
    // Validación de email
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(email)) {
      toast.error('Por favor ingresa un email válido')
      return
    }

    if (password.length < 6) {
      toast.error('La contraseña debe tener al menos 6 caracteres')
      return
    }

    login({ email, password })
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleLogin()
    }
  }

  if (isLoading) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonTitle>Iniciar Sesión</IonTitle>
          </IonToolbar>
        </IonHeader>
        <IonContent className="ion-padding">
          <div className="flex justify-center items-center h-full">
            <IonSpinner />
          </div>
        </IonContent>
      </IonPage>
    )
  }

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Iniciar Sesión</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Bienvenido a BarberHome</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <p>Inicia sesión para continuar</p>
            <IonItem>
              <IonLabel position="stacked">Email</IonLabel>
              <IonInput 
                type="email" 
                value={email}
                onIonInput={(e) => setEmail(e.detail.value!)}
                onKeyPress={handleKeyPress}
                placeholder="tu@email.com" 
                required
                autocomplete="email"
              />
            </IonItem>
            <IonItem>
              <IonLabel position="stacked">Contraseña</IonLabel>
              <IonInput 
                type={showPassword ? 'text' : 'password'} 
                value={password}
                onIonInput={(e) => setPassword(e.detail.value!)}
                onKeyPress={handleKeyPress}
                placeholder="Tu contraseña" 
                required
                autocomplete="current-password"
              />
              <IonButton
                fill="clear"
                slot="end"
                onClick={() => setShowPassword(!showPassword)}
              >
                <IonIcon icon={showPassword ? eyeOffOutline : eyeOutline} slot="icon-only" />
              </IonButton>
            </IonItem>
            <IonButton expand="block" className="ion-margin-top" onClick={handleLogin} disabled={isLoggingIn || !email || !password}>
              {isLoggingIn ? 'Iniciando sesión...' : 'Iniciar Sesión'}
            </IonButton>
            <Link to="/register">
              <IonButton expand="block" fill="clear">
                ¿No tienes cuenta? Regístrate
              </IonButton>
            </Link>
            <Link to="/reset-password">
              <IonButton expand="block" fill="clear" color="medium">
                ¿Olvidaste tu contraseña?
              </IonButton>
            </Link>
          </IonCardContent>
        </IonCard>
      </IonContent>
    </IonPage>
  )
}

export default Login

