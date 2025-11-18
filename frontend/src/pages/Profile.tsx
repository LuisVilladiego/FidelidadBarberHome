import React, { useState, useEffect, useRef } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonIcon, IonSpinner, IonItem, IonLabel, IonInput,
  IonBackButton, IonButtons
} from '@ionic/react'
import { personOutline, logOutOutline, lockClosedOutline, eyeOutline, eyeOffOutline, checkmarkCircleOutline, phonePortraitOutline, cameraOutline, trashOutline } from 'ionicons/icons'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { apiService } from '../services/api'
import toast from 'react-hot-toast'

const Profile: React.FC = () => {
  const navigate = useNavigate()
  const { user, logout, updateProfile, changePassword, isUpdatingProfile, isChangingPassword, requestOTP, verifyOTP, isRequestingOTP, isVerifyingOTP, requestEmailOTP, verifyEmailOTP, isRequestingEmailOTP, isVerifyingEmailOTP } = useAuth()
  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')
  const [email, setEmail] = useState('')
  const [phone, setPhone] = useState('')
  
  // Estados para cambio de contraseña
  const [showPasswordSection, setShowPasswordSection] = useState(false)
  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showCurrentPassword, setShowCurrentPassword] = useState(false)
  const [showNewPassword, setShowNewPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  
  // Estados para verificación OTP (teléfono)
  const [showVerificationSection, setShowVerificationSection] = useState(false)
  const [otpCode, setOtpCode] = useState('')
  const [otpSent, setOtpSent] = useState(false)
  
  // Estados para verificación de email
  const [showEmailVerificationSection, setShowEmailVerificationSection] = useState(false)
  const [emailOtpCode, setEmailOtpCode] = useState('')
  const [emailOtpSent, setEmailOtpSent] = useState(false)
  
  // Estados para foto de perfil
  const [isUploadingPicture, setIsUploadingPicture] = useState(false)
  const fileInputRef = React.useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (user) {
      setFirstName(user.first_name || '')
      setLastName(user.last_name || '')
      setEmail(user.email || '')
      setPhone(user.phone || '')
    }
  }, [user])

  // Limpiar campos de contraseña cuando se cierra la sección
  useEffect(() => {
    if (!showPasswordSection) {
      setCurrentPassword('')
      setNewPassword('')
      setConfirmPassword('')
    }
  }, [showPasswordSection])

  const handleUpdateProfile = async () => {
    if (!firstName || !lastName) {
      toast.error('Por favor completa todos los campos requeridos')
      return
    }

    // Validar teléfono si se proporciona
    if (phone && phone.trim() !== '') {
      const phoneRegex = /^[0-9]{10,15}$/
      if (!phoneRegex.test(phone.replace(/\s/g, ''))) {
        toast.error('El teléfono debe tener entre 10 y 15 dígitos')
        return
      }
    }

    updateProfile({
      first_name: firstName,
      last_name: lastName,
      phone: phone.trim() || undefined
    })
  }

  const handleProfilePictureChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    // Validar tipo de archivo
    if (!file.type.startsWith('image/')) {
      toast.error('Por favor selecciona una imagen válida')
      return
    }

    // Validar tamaño (5MB)
    if (file.size > 5 * 1024 * 1024) {
      toast.error('La imagen es demasiado grande. El tamaño máximo es 5MB')
      return
    }

    setIsUploadingPicture(true)
    try {
      const updatedUser = await apiService.uploadProfilePicture(file)
      // Actualizar el usuario en el estado
      if (updateProfile) {
        // Invalidar la query del usuario para refrescar los datos
        window.location.reload() // Recargar para actualizar la foto
      }
      toast.success('Foto de perfil actualizada correctamente')
    } catch (error: any) {
      console.error('Error subiendo foto:', error)
      toast.error(error.response?.data?.detail || 'Error al subir la foto de perfil')
    } finally {
      setIsUploadingPicture(false)
      // Limpiar el input
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    }
  }

  const handleDeleteProfilePicture = async () => {
    if (!confirm('¿Estás seguro de que deseas eliminar tu foto de perfil?')) {
      return
    }

    setIsUploadingPicture(true)
    try {
      await apiService.deleteProfilePicture()
      toast.success('Foto de perfil eliminada correctamente')
      window.location.reload() // Recargar para actualizar la foto
    } catch (error: any) {
      console.error('Error eliminando foto:', error)
      toast.error(error.response?.data?.detail || 'Error al eliminar la foto de perfil')
    } finally {
      setIsUploadingPicture(false)
    }
  }

  const handleChangePassword = async () => {
    // Validaciones
    if (!currentPassword || !newPassword || !confirmPassword) {
      toast.error('Por favor completa todos los campos')
      return
    }

    if (newPassword.length < 8) {
      toast.error('La nueva contraseña debe tener al menos 8 caracteres')
      return
    }

    if (newPassword !== confirmPassword) {
      toast.error('Las contraseñas no coinciden')
      return
    }

    if (currentPassword === newPassword) {
      toast.error('La nueva contraseña debe ser diferente a la contraseña actual')
      return
    }

    changePassword({
      currentPassword,
      newPassword
    })
  }

  const handleRequestOTP = async () => {
    if (!phone || phone.trim() === '') {
      toast.error('Por favor primero guarda tu número de teléfono')
      return
    }

    requestOTP({ phone: phone.trim() }, {
      onSuccess: () => {
        setOtpSent(true)
        toast.success('Código OTP enviado. Revisa la terminal del backend para ver el código (en desarrollo)')
      }
    })
  }

  const handleVerifyOTP = async () => {
    if (!otpCode || otpCode.length !== 6) {
      toast.error('Por favor ingresa el código OTP de 6 dígitos')
      return
    }

    if (!phone || phone.trim() === '') {
      toast.error('Número de teléfono no encontrado')
      return
    }

    verifyOTP({ 
      phone: phone.trim(), 
      code: otpCode 
    }, {
      onSuccess: () => {
        setShowVerificationSection(false)
        setOtpCode('')
        setOtpSent(false)
        // El hook useAuth ya actualiza el estado del usuario automáticamente
      }
    })
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  if (!user) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonTitle>Mi Perfil</IonTitle>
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
          <IonButtons slot="start">
            <IonBackButton defaultHref="/dashboard" />
          </IonButtons>
          <IonTitle>Mi Perfil</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>
              <IonIcon icon={personOutline} className="mr-2" />
              Información Personal
            </IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            {/* Foto de perfil */}
            <div className="flex flex-col items-center mb-6">
              <div className="relative">
                <div 
                  className="w-32 h-32 rounded-full overflow-hidden bg-gray-200 flex items-center justify-center border-4 border-blue-500"
                  style={{
                    backgroundImage: user?.profile_picture ? `url(${user.profile_picture})` : 'none',
                    backgroundSize: 'cover',
                    backgroundPosition: 'center'
                  }}
                >
                  {!user?.profile_picture && (
                    <IonIcon icon={personOutline} style={{ fontSize: '64px', color: '#9ca3af' }} />
                  )}
                </div>
                <IonButton
                  fill="clear"
                  className="absolute bottom-0 right-0"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={isUploadingPicture}
                >
                  <IonIcon icon={cameraOutline} slot="icon-only" />
                </IonButton>
                {user?.profile_picture && (
                  <IonButton
                    fill="clear"
                    color="danger"
                    className="absolute top-0 right-0"
                    onClick={handleDeleteProfilePicture}
                    disabled={isUploadingPicture}
                  >
                    <IonIcon icon={trashOutline} slot="icon-only" />
                  </IonButton>
                )}
              </div>
              <label htmlFor="profile-picture-input" style={{ display: 'none' }}>
                Foto de perfil
              </label>
              <input
                id="profile-picture-input"
                ref={fileInputRef}
                type="file"
                accept="image/*"
                style={{ display: 'none' }}
                onChange={handleProfilePictureChange}
                aria-label="Seleccionar foto de perfil"
              />
              <p className="text-sm text-gray-500 mt-2 text-center">
                Haz clic en la cámara para cambiar tu foto de perfil
              </p>
            </div>
            <IonItem>
              <IonLabel position="stacked">Nombre</IonLabel>
              <IonInput
                value={firstName}
                onIonInput={(e) => setFirstName(e.detail.value!)}
                placeholder="Tu nombre"
              />
            </IonItem>
            <IonItem>
              <IonLabel position="stacked">Apellido</IonLabel>
              <IonInput
                value={lastName}
                onIonInput={(e) => setLastName(e.detail.value!)}
                placeholder="Tu apellido"
              />
            </IonItem>
            <IonItem>
              <IonLabel position="stacked">Email</IonLabel>
              <IonInput
                value={email}
                disabled
                placeholder="Tu email"
              />
            </IonItem>
            <IonItem>
              <IonLabel position="stacked">Teléfono</IonLabel>
              <IonInput
                value={phone}
                onIonInput={(e) => setPhone(e.detail.value!)}
                placeholder="Tu teléfono"
              />
            </IonItem>
            <IonButton
              expand="block"
              className="ion-margin-top"
              onClick={handleUpdateProfile}
              disabled={isUpdatingProfile}
            >
              {isUpdatingProfile ? 'Guardando...' : 'Guardar Cambios'}
            </IonButton>
          </IonCardContent>
        </IonCard>

        <IonCard>
          <IonCardHeader>
            <IonCardTitle>
              <IonIcon icon={lockClosedOutline} className="mr-2" />
              Cambiar Contraseña
            </IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            {!showPasswordSection ? (
              <IonButton
                expand="block"
                fill="outline"
                onClick={() => setShowPasswordSection(true)}
              >
                Cambiar Contraseña
              </IonButton>
            ) : (
              <>
                <IonItem>
                  <IonLabel position="stacked">Contraseña Actual</IonLabel>
                  <IonInput
                    type={showCurrentPassword ? 'text' : 'password'}
                    value={currentPassword}
                    onIonInput={(e) => setCurrentPassword(e.detail.value!)}
                    placeholder="Ingresa tu contraseña actual"
                  />
                  <IonButton
                    fill="clear"
                    slot="end"
                    onClick={() => setShowCurrentPassword(!showCurrentPassword)}
                  >
                    <IonIcon icon={showCurrentPassword ? eyeOffOutline : eyeOutline} slot="icon-only" />
                  </IonButton>
                </IonItem>
                
                <IonItem>
                  <IonLabel position="stacked">Nueva Contraseña (mín. 8 caracteres)</IonLabel>
                  <IonInput
                    type={showNewPassword ? 'text' : 'password'}
                    value={newPassword}
                    onIonInput={(e) => setNewPassword(e.detail.value!)}
                    placeholder="Ingresa tu nueva contraseña"
                  />
                  <IonButton
                    fill="clear"
                    slot="end"
                    onClick={() => setShowNewPassword(!showNewPassword)}
                  >
                    <IonIcon icon={showNewPassword ? eyeOffOutline : eyeOutline} slot="icon-only" />
                  </IonButton>
                </IonItem>
                
                <IonItem>
                  <IonLabel position="stacked">Confirmar Nueva Contraseña</IonLabel>
                  <IonInput
                    type={showConfirmPassword ? 'text' : 'password'}
                    value={confirmPassword}
                    onIonInput={(e) => setConfirmPassword(e.detail.value!)}
                    placeholder="Confirma tu nueva contraseña"
                  />
                  <IonButton
                    fill="clear"
                    slot="end"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  >
                    <IonIcon icon={showConfirmPassword ? eyeOffOutline : eyeOutline} slot="icon-only" />
                  </IonButton>
                </IonItem>
                
                <IonButton
                  expand="block"
                  className="ion-margin-top"
                  onClick={handleChangePassword}
                  disabled={isChangingPassword}
                >
                  {isChangingPassword ? 'Cambiando...' : 'Cambiar Contraseña'}
                </IonButton>
                <IonButton
                  expand="block"
                  fill="outline"
                  className="ion-margin-top"
                  onClick={() => {
                    setShowPasswordSection(false)
                    setCurrentPassword('')
                    setNewPassword('')
                    setConfirmPassword('')
                  }}
                  disabled={isChangingPassword}
                >
                  Cancelar
                </IonButton>
              </>
            )}
          </IonCardContent>
        </IonCard>

        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Información de Cuenta</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <div className="space-y-2">
              <p className="text-sm">
                <strong>Rol:</strong> {user.role === 'admin' ? 'Administrador' : 'Cliente'}
              </p>
              <p className="text-sm">
                <strong>Estado:</strong>{' '}
                {user.is_active ? (
                  <span className="text-green-600">Activo</span>
                ) : (
                  <span className="text-red-600">Inactivo</span>
                )}
              </p>
              <p className="text-sm">
                <strong>Teléfono Verificado:</strong>{' '}
                {user.is_verified ? (
                  <span className="text-green-600">Sí</span>
                ) : (
                  <span className="text-yellow-600">No</span>
                )}
                {!user.is_verified && (
                  <IonButton
                    size="small"
                    fill="outline"
                    className="ml-2"
                    onClick={() => setShowVerificationSection(true)}
                  >
                    Verificar
                  </IonButton>
                )}
              </p>
              <p className="text-sm">
                <strong>Email Verificado:</strong>{' '}
                {user.email_verified ? (
                  <span className="text-green-600">Sí</span>
                ) : (
                  <span className="text-yellow-600">No</span>
                )}
                {!user.email_verified && (
                  <IonButton
                    size="small"
                    fill="outline"
                    className="ml-2"
                    onClick={() => setShowEmailVerificationSection(true)}
                  >
                    Verificar Email
                  </IonButton>
                )}
              </p>
              {user.created_at && (
                <p className="text-sm">
                  <strong>Miembro desde:</strong>{' '}
                  {new Date(user.created_at).toLocaleDateString()}
                </p>
              )}
            </div>
          </IonCardContent>
        </IonCard>

        {/* Sección de Verificación OTP */}
        {!user.is_verified && (
          <IonCard>
            <IonCardHeader>
              <IonCardTitle>
                <IonIcon icon={checkmarkCircleOutline} className="mr-2" />
                Verificar Cuenta
              </IonCardTitle>
            </IonCardHeader>
            <IonCardContent>
              <p className="text-sm text-gray-600 mb-4">
                Para verificar tu cuenta, necesitamos confirmar tu número de teléfono mediante un código OTP (One-Time Password).
                <br /><br />
                <strong>Importante:</strong> En modo desarrollo, el código OTP aparecerá en la terminal del backend. En producción, se enviará por SMS.
              </p>
              
              {!showVerificationSection ? (
                <IonButton
                  expand="block"
                  fill="outline"
                  onClick={() => setShowVerificationSection(true)}
                >
                  <IonIcon icon={phonePortraitOutline} slot="start" />
                  Iniciar Verificación
                </IonButton>
              ) : (
                <>
                  {!otpSent ? (
                    <>
                      <p className="text-sm mb-4">
                        Se enviará un código de verificación al número: <strong>{phone || 'No configurado'}</strong>
                      </p>
                      <IonButton
                        expand="block"
                        onClick={handleRequestOTP}
                        disabled={isRequestingOTP || !phone || phone.trim() === ''}
                      >
                        {isRequestingOTP ? 'Enviando...' : 'Enviar Código OTP'}
                      </IonButton>
                      <IonButton
                        expand="block"
                        fill="outline"
                        className="ion-margin-top"
                        onClick={() => {
                          setShowVerificationSection(false)
                          setOtpSent(false)
                          setOtpCode('')
                        }}
                        disabled={isRequestingOTP}
                      >
                        Cancelar
                      </IonButton>
                    </>
                  ) : (
                    <>
                      <p className="text-sm mb-4 text-green-600">
                        ✓ Código OTP enviado. Revisa la terminal del backend para ver el código.
                        <br />
                        <strong>En desarrollo:</strong> Busca en la terminal del backend el mensaje: "Código OTP para [tu_teléfono]: XXXXXX"
                      </p>
                      <IonItem>
                        <IonLabel position="stacked">Código OTP (6 dígitos)</IonLabel>
                        <IonInput
                          type="text"
                          value={otpCode}
                          onIonInput={(e) => setOtpCode(e.detail.value!.replace(/\D/g, '').slice(0, 6))}
                          placeholder="000000"
                          maxlength={6}
                        />
                      </IonItem>
                      <IonButton
                        expand="block"
                        className="ion-margin-top"
                        onClick={handleVerifyOTP}
                        disabled={isVerifyingOTP || otpCode.length !== 6}
                      >
                        {isVerifyingOTP ? 'Verificando...' : 'Verificar Código'}
                      </IonButton>
                      <IonButton
                        expand="block"
                        fill="outline"
                        className="ion-margin-top"
                        onClick={() => {
                          setOtpSent(false)
                          setOtpCode('')
                        }}
                        disabled={isVerifyingOTP}
                      >
                        Reenviar Código
                      </IonButton>
                      <IonButton
                        expand="block"
                        fill="clear"
                        className="ion-margin-top"
                        onClick={() => {
                          setShowVerificationSection(false)
                          setOtpSent(false)
                          setOtpCode('')
                        }}
                        disabled={isVerifyingOTP}
                      >
                        Cancelar
                      </IonButton>
                    </>
                  )}
                </>
              )}
            </IonCardContent>
          </IonCard>
        )}

        {/* Sección de Verificación de Email */}
        {!user.email_verified && (
          <IonCard>
            <IonCardHeader>
              <IonCardTitle>
                <IonIcon icon={checkmarkCircleOutline} className="mr-2" />
                Verificar Correo Electrónico
              </IonCardTitle>
            </IonCardHeader>
            <IonCardContent>
              <p className="text-sm text-gray-600 mb-4">
                Para verificar tu correo electrónico ({email}), necesitamos confirmar que eres el dueño de esta cuenta mediante un código de verificación.
                <br /><br />
                <strong>Importante:</strong> En modo desarrollo, el código aparecerá en la terminal del backend. En producción, se enviará por email.
              </p>
              
              {!showEmailVerificationSection ? (
                <IonButton
                  expand="block"
                  fill="outline"
                  onClick={() => setShowEmailVerificationSection(true)}
                >
                  <IonIcon icon={phonePortraitOutline} slot="start" />
                  Iniciar Verificación de Email
                </IonButton>
              ) : (
                <>
                  {!emailOtpSent ? (
                    <>
                      <p className="text-sm mb-4">
                        Se enviará un código de verificación al correo: <strong>{email}</strong>
                      </p>
                      <IonButton
                        expand="block"
                        onClick={() => {
                          requestEmailOTP({ email: email.trim() }, {
                            onSuccess: () => {
                              setEmailOtpSent(true)
                            }
                          })
                        }}
                        disabled={isRequestingEmailOTP || !email || email.trim() === ''}
                      >
                        {isRequestingEmailOTP ? 'Enviando...' : 'Enviar Código de Verificación'}
                      </IonButton>
                      <IonButton
                        expand="block"
                        fill="outline"
                        className="ion-margin-top"
                        onClick={() => {
                          setShowEmailVerificationSection(false)
                          setEmailOtpSent(false)
                          setEmailOtpCode('')
                        }}
                        disabled={isRequestingEmailOTP}
                      >
                        Cancelar
                      </IonButton>
                    </>
                  ) : (
                    <>
                      <p className="text-sm mb-4 text-green-600">
                        ✓ Código de verificación enviado. Revisa la terminal del backend para ver el código.
                        <br />
                        <strong>En desarrollo:</strong> Busca en la terminal del backend el mensaje con el código OTP.
                      </p>
                      <IonItem>
                        <IonLabel position="stacked">Código OTP (6 dígitos)</IonLabel>
                        <IonInput
                          type="text"
                          value={emailOtpCode}
                          onIonInput={(e) => setEmailOtpCode(e.detail.value!.replace(/\D/g, '').slice(0, 6))}
                          placeholder="000000"
                          maxlength={6}
                        />
                      </IonItem>
                      <IonButton
                        expand="block"
                        className="ion-margin-top"
                        onClick={() => {
                          verifyEmailOTP({ 
                            email: email.trim(), 
                            code: emailOtpCode 
                          }, {
                            onSuccess: () => {
                              setShowEmailVerificationSection(false)
                              setEmailOtpCode('')
                              setEmailOtpSent(false)
                            }
                          })
                        }}
                        disabled={isVerifyingEmailOTP || emailOtpCode.length !== 6}
                      >
                        {isVerifyingEmailOTP ? 'Verificando...' : 'Verificar Código'}
                      </IonButton>
                      <IonButton
                        expand="block"
                        fill="outline"
                        className="ion-margin-top"
                        onClick={() => {
                          setEmailOtpSent(false)
                          setEmailOtpCode('')
                        }}
                        disabled={isVerifyingEmailOTP}
                      >
                        Reenviar Código
                      </IonButton>
                      <IonButton
                        expand="block"
                        fill="clear"
                        className="ion-margin-top"
                        onClick={() => {
                          setShowEmailVerificationSection(false)
                          setEmailOtpSent(false)
                          setEmailOtpCode('')
                        }}
                        disabled={isVerifyingEmailOTP}
                      >
                        Cancelar
                      </IonButton>
                    </>
                  )}
                </>
              )}
            </IonCardContent>
          </IonCard>
        )}

        <IonCard>
          <IonCardContent>
            <IonButton
              expand="block"
              color="danger"
              fill="outline"
              onClick={handleLogout}
            >
              <IonIcon icon={logOutOutline} slot="start" />
              Cerrar Sesión
            </IonButton>
          </IonCardContent>
        </IonCard>
      </IonContent>
    </IonPage>
  )
}

export default Profile
