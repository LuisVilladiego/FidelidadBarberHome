import React, { useState, useEffect, useCallback } from 'react'
import { 
  IonContent, IonHeader, IonPage, IonTitle, IonToolbar, 
  IonCard, IonCardContent, IonCardHeader, IonCardTitle, 
  IonButton, IonInput, IonItem, IonLabel, IonText, 
  IonIcon, IonAlert, IonModal, IonCheckbox
} from '@ionic/react'
import { checkmarkCircle, closeCircle, warning } from 'ionicons/icons'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { apiService } from '../services/api'
import toast from 'react-hot-toast'
import './Register.css'

interface PasswordStrength {
  is_valid: boolean
  strength: string
  score: number
  max_score: number
  errors: string[]
  requirements: {
    length: string
    has_uppercase: boolean
    has_lowercase: boolean
    has_digit: boolean
    has_special: boolean
  }
}

const Register: React.FC = () => {
  const navigate = useNavigate()
  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')
  const [email, setEmail] = useState('')
  const [phone, setPhone] = useState('')
  const [password, setPassword] = useState('')
  const [passwordStrength, setPasswordStrength] = useState<PasswordStrength | null>(null)
  const [showPassword, setShowPassword] = useState(false)
  const [isCheckingStrength, setIsCheckingStrength] = useState(false)
  const [showConfirmModal, setShowConfirmModal] = useState(false)
  const [acceptedTerms, setAcceptedTerms] = useState(false)
  const { register, isRegistering } = useAuth()

  // Debounce para verificar fortaleza de contraseña
  useEffect(() => {
    if (!password) {
      setPasswordStrength(null)
      return
    }

    const timer = setTimeout(async () => {
      setIsCheckingStrength(true)
      try {
        const strength = await apiService.checkPasswordStrength(password)
        setPasswordStrength(strength)
      } catch (error) {
        console.error('Error checking password strength:', error)
      } finally {
        setIsCheckingStrength(false)
      }
    }, 500)

    return () => clearTimeout(timer)
  }, [password, firstName, lastName, email, phone])

  const handleRegisterClick = () => {
    if (!firstName || !lastName || !email || !phone || !password) {
      toast.error('Por favor completa todos los campos')
      return
    }

    if (passwordStrength && !passwordStrength.is_valid) {
      toast.error('La contraseña no cumple con los criterios de seguridad')
      return
    }

    if (!acceptedTerms) {
      toast.error('Debes aceptar los términos y condiciones para continuar')
      return
    }

    // Mostrar modal de confirmación
    setShowConfirmModal(true)
  }

  const handleRegister = async () => {
    setShowConfirmModal(false)
    
    try {
      await register({
        first_name: firstName,
        last_name: lastName,
        email,
        phone,
        password
      })
      toast.success('¡Registro exitoso! Se ha enviado un SMS de bienvenida a tu teléfono y un código de verificación a tu correo electrónico.')
      navigate('/login')
    } catch (error: any) {
      console.error('Error en registro:', error)
      // El backend devuelve el error en 'detail' para errores de validación
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          'Error al registrar usuario'
      toast.error(errorMessage)
    }
  }

  const getStrengthColor = () => {
    if (!passwordStrength) return 'medium'
    const strength = passwordStrength.strength
    if (strength === 'muy fuerte') return 'success'
    if (strength === 'fuerte') return 'success'
    if (strength === 'media') return 'warning'
    return 'danger'
  }

  const getStrengthText = () => {
    if (!passwordStrength) return ''
    const strength = passwordStrength.strength
    const strengthMap: { [key: string]: string } = {
      'muy fuerte': 'Muy Fuerte',
      'fuerte': 'Fuerte',
      'media': 'Media',
      'débil': 'Débil'
    }
    return strengthMap[strength] || strength
  }

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Registro</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Crear Cuenta</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <p>Regístrate para comenzar a ganar puntos</p>
            
            <IonItem>
              <IonLabel position="stacked">Nombre *</IonLabel>
              <IonInput 
                type="text" 
                value={firstName}
                onIonInput={(e) => setFirstName(e.detail.value!)}
                placeholder="Tu nombre" 
                required
              />
            </IonItem>

            <IonItem>
              <IonLabel position="stacked">Apellido *</IonLabel>
              <IonInput 
                type="text" 
                value={lastName}
                onIonInput={(e) => setLastName(e.detail.value!)}
                placeholder="Tu apellido" 
                required
              />
            </IonItem>

            <IonItem>
              <IonLabel position="stacked">Email *</IonLabel>
              <IonInput 
                type="email" 
                value={email}
                onIonInput={(e) => setEmail(e.detail.value!)}
                placeholder="tu@email.com" 
                required
              />
            </IonItem>

            <IonItem>
              <IonLabel position="stacked">Teléfono *</IonLabel>
              <IonInput 
                type="tel" 
                value={phone}
                onIonInput={(e) => setPhone(e.detail.value!)}
                placeholder="+573001234567 o 3001234567" 
                required
              />
            </IonItem>
            <IonText color="medium" className="ion-margin-start">
              <small>
                Formato: +57 seguido de 10 dígitos (ej: +573001234567) o 10 dígitos (ej: 3001234567).
                <br />
                Este número será usado para recuperar tu contraseña y recibir notificaciones.
              </small>
            </IonText>

            <IonItem>
              <IonLabel position="stacked">Contraseña *</IonLabel>
              <IonInput 
                type={showPassword ? 'text' : 'password'}
                value={password}
                onIonInput={(e) => setPassword(e.detail.value!)}
                placeholder="Tu contraseña segura" 
                required
              />
              <IonButton 
                fill="clear" 
                slot="end"
                onClick={() => setShowPassword(!showPassword)}
              >
                {showPassword ? 'Ocultar' : 'Mostrar'}
              </IonButton>
            </IonItem>

            {/* Indicador de fortaleza de contraseña */}
            {password && (
              <div className="password-strength-indicator">
                {isCheckingStrength ? (
                  <IonText color="medium">
                    <small>Verificando...</small>
                  </IonText>
                ) : passwordStrength ? (
                  <>
                    <div className="strength-bar-container">
                      <div 
                        className={`strength-bar ${getStrengthColor()}`}
                        style={{ 
                          width: `${(passwordStrength.score / passwordStrength.max_score) * 100}%` 
                        } as React.CSSProperties}
                      />
                    </div>
                    <IonText color={getStrengthColor()}>
                      <strong>Fortaleza: {getStrengthText()}</strong>
                      {passwordStrength.is_valid && (
                        <IonIcon icon={checkmarkCircle} className="valid-icon" />
                      )}
                    </IonText>
                  </>
                ) : null}
              </div>
            )}

            {/* Requisitos de contraseña */}
            {password && passwordStrength && (
              <div className="password-requirements">
                <IonText color="medium">
                  <small><strong>Requisitos:</strong></small>
                </IonText>
                <div className="requirement-item">
                  <IonIcon 
                    icon={passwordStrength.requirements.length.includes('/') && 
                      parseInt(passwordStrength.requirements.length.split('/')[0]) >= 8 
                      ? checkmarkCircle : closeCircle} 
                    color={passwordStrength.requirements.length.includes('/') && 
                      parseInt(passwordStrength.requirements.length.split('/')[0]) >= 8 
                      ? 'success' : 'danger'} 
                  />
                  <small>Entre 8 y 100 caracteres</small>
                </div>
                <div className="requirement-item">
                  <IonIcon 
                    icon={passwordStrength.requirements.has_uppercase ? checkmarkCircle : closeCircle} 
                    color={passwordStrength.requirements.has_uppercase ? 'success' : 'danger'} 
                  />
                  <small>Al menos una mayúscula</small>
                </div>
                <div className="requirement-item">
                  <IonIcon 
                    icon={passwordStrength.requirements.has_lowercase ? checkmarkCircle : closeCircle} 
                    color={passwordStrength.requirements.has_lowercase ? 'success' : 'danger'} 
                  />
                  <small>Al menos una minúscula</small>
                </div>
                <div className="requirement-item">
                  <IonIcon 
                    icon={passwordStrength.requirements.has_digit ? checkmarkCircle : closeCircle} 
                    color={passwordStrength.requirements.has_digit ? 'success' : 'danger'} 
                  />
                  <small>Al menos un número</small>
                </div>
                <div className="requirement-item">
                  <IonIcon 
                    icon={passwordStrength.requirements.has_special ? checkmarkCircle : closeCircle} 
                    color={passwordStrength.requirements.has_special ? 'success' : 'danger'} 
                  />
                  <small>Al menos un símbolo especial</small>
                </div>
                
                {/* Mostrar errores específicos */}
                {passwordStrength.errors && passwordStrength.errors.length > 0 && (
                  <div className="password-errors">
                    {passwordStrength.errors.map((error, index) => (
                      <div key={index} className="error-item">
                        <IonIcon icon={warning} color="danger" />
                        <small>{error}</small>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* Checkbox de aceptación de términos y condiciones */}
            <IonItem className="ion-margin-top">
              <IonCheckbox 
                slot="start" 
                checked={acceptedTerms}
                onIonChange={(e) => setAcceptedTerms(e.detail.checked)}
              />
              <IonLabel>
                <p>
                  Acepto los{' '}
                  <Link 
                    to="/terms-and-conditions" 
                    style={{ color: 'var(--ion-color-primary)', textDecoration: 'underline' }}
                    onClick={(e) => {
                      e.stopPropagation()
                    }}
                  >
                    términos y condiciones
                  </Link>
                  {' '}de uso de la plataforma
                </p>
              </IonLabel>
            </IonItem>

            <IonButton 
              expand="block" 
              className="ion-margin-top" 
              onClick={handleRegisterClick} 
              disabled={isRegistering || (passwordStrength && !passwordStrength.is_valid) || !acceptedTerms}
            >
              {isRegistering ? 'Registrando...' : 'Registrarse'}
            </IonButton>

            <Link to="/login">
              <IonButton expand="block" fill="clear">
                ¿Ya tienes cuenta? Inicia sesión
              </IonButton>
            </Link>
          </IonCardContent>
        </IonCard>

        {/* Modal de confirmación de datos */}
        <IonModal isOpen={showConfirmModal} onDidDismiss={() => setShowConfirmModal(false)}>
          <IonHeader>
            <IonToolbar>
              <IonTitle>Confirmar Datos de Registro</IonTitle>
            </IonToolbar>
          </IonHeader>
          <IonContent className="ion-padding">
            <IonCard>
              <IonCardHeader>
                <IonCardTitle>Verifica tus datos</IonCardTitle>
              </IonCardHeader>
              <IonCardContent>
                <p className="ion-margin-bottom">
                  Por favor, verifica que la siguiente información sea correcta antes de continuar:
                </p>
                
                <div className="ion-margin-bottom">
                  <IonItem>
                    <IonLabel>
                      <h3>Nombre</h3>
                      <p>{firstName}</p>
                    </IonLabel>
                  </IonItem>
                  
                  <IonItem>
                    <IonLabel>
                      <h3>Apellido</h3>
                      <p>{lastName}</p>
                    </IonLabel>
                  </IonItem>
                  
                  <IonItem>
                    <IonLabel>
                      <h3>Email</h3>
                      <p>{email}</p>
                    </IonLabel>
                  </IonItem>
                  
                  <IonItem>
                    <IonLabel>
                      <h3>Teléfono</h3>
                      <p>{phone}</p>
                    </IonLabel>
                  </IonItem>
                </div>

                <IonText color="medium">
                  <small>
                    <strong>Nota:</strong> Una vez confirmado, se enviará un código de verificación a tu correo electrónico y un SMS de bienvenida a tu teléfono.
                  </small>
                </IonText>

                <div className="ion-margin-top">
                  <IonButton 
                    expand="block" 
                    color="success"
                    onClick={handleRegister}
                    disabled={isRegistering}
                  >
                    {isRegistering ? 'Registrando...' : 'Confirmar y Registrar'}
                  </IonButton>
                  
                  <IonButton 
                    expand="block" 
                    fill="clear"
                    onClick={() => setShowConfirmModal(false)}
                    disabled={isRegistering}
                  >
                    Volver para Editar
                  </IonButton>
                </div>
              </IonCardContent>
            </IonCard>
          </IonContent>
        </IonModal>
      </IonContent>
    </IonPage>
  )
}

export default Register
