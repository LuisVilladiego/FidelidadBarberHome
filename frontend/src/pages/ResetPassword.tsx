import React, { useState } from 'react'
import {
  IonContent, IonHeader, IonPage, IonTitle, IonToolbar,
  IonCard, IonCardContent, IonCardHeader, IonCardTitle,
  IonButton, IonInput, IonItem, IonLabel, IonSpinner,
  IonBackButton, IonButtons
} from '@ionic/react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import apiService from '../services/api'
import { useAuth } from '../hooks/useAuth'

const ResetPassword: React.FC = () => {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const initialEmail = searchParams.get('email') || ''
  
  const [step, setStep] = useState<'request' | 'verify' | 'reset'>(
    initialEmail ? 'verify' : 'request'
  )
  const [email, setEmail] = useState(initialEmail)
  const [code, setCode] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const handleRequestReset = async () => {
    if (!email || !email.includes('@')) {
      toast.error('Por favor ingresa un email válido')
      return
    }

    setIsLoading(true)
    try {
      const response = await apiService.requestPasswordReset(email)
      // El mensaje del backend indica si se envió por email o se mostró en terminal
      toast.success(response.message || 'Código de recuperación enviado. Revisa tu correo electrónico.')
      setStep('verify')
    } catch (error: any) {
      // Mostrar el mensaje de error específico del servidor
      const errorMessage = error.response?.data?.detail || 'Error solicitando recuperación de contraseña'
      toast.error(errorMessage)
      
      // Si el email no existe, no avanzar al siguiente paso
      if (error.response?.status === 404) {
        setStep('request')
      }
    } finally {
      setIsLoading(false)
    }
  }

  const handleVerifyCode = async () => {
    if (!code || code.length !== 6) {
      toast.error('Por favor ingresa el código de 6 dígitos')
      return
    }

    setIsLoading(true)
    try {
      await apiService.verifyResetCode(email, code)
      toast.success('Código verificado correctamente')
      setStep('reset')
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Código inválido o expirado')
    } finally {
      setIsLoading(false)
    }
  }

  const handleResetPassword = async () => {
    if (!newPassword || !confirmPassword) {
      toast.error('Por favor completa todos los campos')
      return
    }

    if (newPassword !== confirmPassword) {
      toast.error('Las contraseñas no coinciden')
      return
    }

    if (newPassword.length < 8) {
      toast.error('La contraseña debe tener al menos 8 caracteres')
      return
    }

    setIsLoading(true)
    try {
      await apiService.resetPassword(email, code, newPassword)
      toast.success('Contraseña restablecida correctamente. Redirigiendo al login...')
      setTimeout(() => {
        navigate('/login')
      }, 2000)
    } catch (error: any) {
      const errorDetail = error.response?.data?.detail || 'Error restableciendo contraseña'
      toast.error(errorDetail)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonButtons slot="start">
            <IonBackButton defaultHref="/login" />
          </IonButtons>
          <IonTitle>Recuperar Contraseña</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>
              {step === 'request' && 'Solicitar Recuperación'}
              {step === 'verify' && 'Verificar Código'}
              {step === 'reset' && 'Nueva Contraseña'}
            </IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            {step === 'request' && (
              <>
                <p className="text-sm text-gray-600 mb-4">
                  Ingresa tu correo electrónico y te enviaremos un código de verificación para restablecer tu contraseña.
                </p>
                <IonItem>
                  <IonLabel position="stacked">Email</IonLabel>
                  <IonInput
                    type="email"
                    value={email}
                    onIonInput={(e) => setEmail(e.detail.value!)}
                    placeholder="tu@email.com"
                    disabled={isLoading}
                  />
                </IonItem>
                <IonButton
                  expand="block"
                  className="ion-margin-top"
                  onClick={handleRequestReset}
                  disabled={isLoading || !email}
                >
                  {isLoading ? 'Enviando...' : 'Enviar Código'}
                </IonButton>
                <IonButton
                  expand="block"
                  fill="clear"
                  className="ion-margin-top"
                  onClick={() => navigate('/login')}
                  disabled={isLoading}
                >
                  Volver al Login
                </IonButton>
              </>
            )}

            {step === 'verify' && (
              <>
                <p className="text-sm text-gray-600 mb-4">
                  Ingresa el código de verificación enviado a <strong>{email}</strong>
                  <br />
                  <strong>En desarrollo:</strong> Revisa la terminal del backend para ver el código.
                </p>
                <IonItem>
                  <IonLabel position="stacked">Código de Verificación (6 dígitos)</IonLabel>
                  <IonInput
                    type="text"
                    value={code}
                    onIonInput={(e) => setCode(e.detail.value!.replace(/\D/g, '').slice(0, 6))}
                    placeholder="000000"
                    maxlength={6}
                    disabled={isLoading}
                  />
                </IonItem>
                <IonButton
                  expand="block"
                  className="ion-margin-top"
                  onClick={handleVerifyCode}
                  disabled={isLoading || code.length !== 6}
                >
                  {isLoading ? 'Verificando...' : 'Verificar Código'}
                </IonButton>
                <IonButton
                  expand="block"
                  fill="outline"
                  className="ion-margin-top"
                  onClick={() => setStep('request')}
                  disabled={isLoading}
                >
                  Cambiar Email
                </IonButton>
              </>
            )}

            {step === 'reset' && (
              <>
                <p className="text-sm text-gray-600 mb-4">
                  Ingresa tu nueva contraseña. Asegúrate de que cumpla con los criterios de seguridad.
                </p>
                <IonItem>
                  <IonLabel position="stacked">Nueva Contraseña</IonLabel>
                  <IonInput
                    type="password"
                    value={newPassword}
                    onIonInput={(e) => setNewPassword(e.detail.value!)}
                    placeholder="Mínimo 8 caracteres"
                    disabled={isLoading}
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Confirmar Contraseña</IonLabel>
                  <IonInput
                    type="password"
                    value={confirmPassword}
                    onIonInput={(e) => setConfirmPassword(e.detail.value!)}
                    placeholder="Confirma tu contraseña"
                    disabled={isLoading}
                  />
                </IonItem>
                <IonButton
                  expand="block"
                  className="ion-margin-top"
                  onClick={handleResetPassword}
                  disabled={isLoading || !newPassword || !confirmPassword}
                >
                  {isLoading ? 'Restableciendo...' : 'Restablecer Contraseña'}
                </IonButton>
                <IonButton
                  expand="block"
                  fill="outline"
                  className="ion-margin-top"
                  onClick={() => setStep('verify')}
                  disabled={isLoading}
                >
                  Volver
                </IonButton>
              </>
            )}
          </IonCardContent>
        </IonCard>
      </IonContent>
    </IonPage>
  )
}

export default ResetPassword

