import React, { useState, useRef, useEffect } from 'react'
import {
  IonContent,
  IonHeader,
  IonPage,
  IonTitle,
  IonToolbar,
  IonButton,
  IonIcon,
  IonCard,
  IonCardContent,
  IonCardHeader,
  IonCardTitle,
  IonSpinner,
  IonAlert,
  IonFab,
  IonFabButton
} from '@ionic/react'
import { qrCodeOutline, cameraOutline, flashOutline, flashOffOutline, logOutOutline } from 'ionicons/icons'
import { BrowserQRCodeReader } from '@zxing/library'
import { useQRScanner, useAuth } from '../hooks/useAuth'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'

const QRScanner: React.FC = () => {
  const navigate = useNavigate()
  const [isScanning, setIsScanning] = useState(false)
  const [hasPermission, setHasPermission] = useState<boolean | null>(null)
  const [flashOn, setFlashOn] = useState(false)
  const [showAlert, setShowAlert] = useState(false)
  const [scannedCode, setScannedCode] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  
  const videoRef = useRef<HTMLVideoElement>(null)
  const codeReader = useRef<BrowserQRCodeReader | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const scanningControllerRef = useRef<any>(null)
  const isProcessingRef = useRef<boolean>(false)
  const lastScannedCodeRef = useRef<string | null>(null)
  const showAlertRef = useRef<boolean>(false)
  const currentScannedCodeRef = useRef<string | null>(null)
  const isScanningRef = useRef<boolean>(false)
  
  const { mutate: scanQR, isPending: isScanningQR, reset } = useQRScanner()
  const { logout, isAuthenticated, isLoading: authLoading } = useAuth()

  // Verificar autenticación y redirigir si no está autenticado
  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      toast.error('Debes iniciar sesión para escanear códigos QR')
      navigate('/login')
    }
  }, [isAuthenticated, authLoading, navigate])

  useEffect(() => {
    // Solo inicializar si está autenticado
    if (isAuthenticated) {
      codeReader.current = new BrowserQRCodeReader()
    }
    
    return () => {
      stopScanning()
    }
  }, [isAuthenticated])

  const requestCameraPermission = async () => {
    try {
      // Detener cualquier stream existente antes de crear uno nuevo
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop())
        streamRef.current = null
      }
      
      if (videoRef.current) {
        videoRef.current.srcObject = null
      }
      
      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: 'environment', // Cámara trasera
          width: { ideal: 1280 },
          height: { ideal: 720 }
        }
      })
      
      setHasPermission(true)
      streamRef.current = stream
      
      if (videoRef.current) {
        videoRef.current.srcObject = stream
        // Esperar a que el video esté listo antes de intentar reproducirlo
        await new Promise((resolve) => {
          if (videoRef.current) {
            videoRef.current.onloadedmetadata = () => {
              videoRef.current?.play().catch(err => {
                console.warn('Error reproduciendo video:', err)
              })
              resolve(null)
            }
          } else {
            resolve(null)
          }
        })
      }
      
      return stream
    } catch (error: any) {
      console.error('Error accediendo a la cámara:', error)
      setHasPermission(false)
      
      // Mensajes de error más amigables según el tipo de error
      let errorMessage = 'No se pudo acceder a la cámara'
      
      if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
        errorMessage = 'Se necesita permiso para usar la cámara. Por favor permite el acceso a la cámara en la configuración de tu navegador.'
      } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
        errorMessage = 'No se encontró ninguna cámara en tu dispositivo. Por favor verifica que tu dispositivo tenga una cámara disponible.'
      } else if (error.name === 'NotReadableError' || error.name === 'TrackStartError') {
        errorMessage = 'La cámara está siendo usada por otra aplicación. Por favor cierra otras aplicaciones que usen la cámara e intenta nuevamente.'
      } else if (error.name === 'OverconstrainedError' || error.name === 'ConstraintNotSatisfiedError') {
        errorMessage = 'Tu cámara no cumple con los requisitos necesarios. Por favor intenta con otro dispositivo.'
      } else if (error.message) {
        errorMessage = `No se pudo acceder a la cámara: ${error.message}`
      }
      
      toast.error(errorMessage)
      return null
    }
  }

  const startScanning = async () => {
    if (!codeReader.current) return
    
    // Si ya está procesando, no iniciar un nuevo escaneo
    if (isProcessingRef.current || isScanningQR) {
      return
    }

    try {
      // Asegurarse de que cualquier escaneo anterior esté detenido
      stopScanning()
      
      // Pequeño delay para asegurar que todo esté limpio
      await new Promise(resolve => setTimeout(resolve, 200))
      
      // Limpiar estados antes de iniciar (después de detener)
      lastScannedCodeRef.current = null
      currentScannedCodeRef.current = null
      isProcessingRef.current = false
      setIsProcessing(false)
      setScannedCode(null)
      showAlertRef.current = false
      setShowAlert(false)
      
      const stream = await requestCameraPermission()
      if (!stream) return

      setIsScanning(true)
      isScanningRef.current = true
      
      // Configurar el lector
      const result = await codeReader.current.decodeFromVideoDevice(
        undefined,
        videoRef.current!,
        (result, error) => {
          // Si el escáner está detenido o el modal está abierto, no procesar
          if (!isScanningRef.current || showAlertRef.current || isProcessingRef.current || isScanningQR) {
            return
          }
          
          if (result) {
            let code = result.getText()?.trim() || ''
            
            // Normalizar el código: reemplazar espacios y guiones con guiones bajos después de BH
            if (code) {
              // Si comienza con "BH " o "BH-", normalizarlo a "BH_"
              code = code.replace(/^BH[\s-]+/i, 'BH_')
              // Eliminar espacios adicionales en el código
              code = code.replace(/\s+/g, '')
            }
            
            // Validar formato del código (debe comenzar con BH_)
            if (code && (code.startsWith('BH_') || code.toUpperCase().startsWith('BH_'))) {
              // Normalizar a mayúsculas después de BH_
              const normalizedCode = 'BH_' + code.substring(3).toUpperCase().replace(/[^A-Z0-9]/g, '')
              
              // Evitar detectar el mismo código múltiples veces
              if (normalizedCode === lastScannedCodeRef.current || normalizedCode === currentScannedCodeRef.current) {
                return
              }
              
              // Verificar nuevamente que no estemos procesando (doble verificación)
              if (isProcessingRef.current || isScanningQR || showAlertRef.current) {
                return
              }
              
              console.log('Código QR detectado:', normalizedCode)
              
              // Marcar el código como detectado para evitar múltiples detecciones
              lastScannedCodeRef.current = normalizedCode
              currentScannedCodeRef.current = normalizedCode
              
              // Detener escaneo inmediatamente antes de mostrar el modal
              stopScanning()
              
              // Mostrar el modal de confirmación
              showAlertRef.current = true
              setScannedCode(normalizedCode)
              setShowAlert(true)
            } else if (code) {
              console.warn('Código QR con formato inválido:', code)
              // Solo mostrar error si no hay otro modal abierto
              if (!showAlertRef.current) {
                toast.error('Este código QR no es válido. Los códigos de BarberHome deben comenzar con "BH_". Por favor escanea un código válido.')
              }
            }
          }
          
          // NotFoundException es normal cuando no hay QR visible, no es un error
          if (error && error.name !== 'NotFoundException' && error.name !== 'NotFoundException2') {
            console.warn('Advertencia al escanear QR:', error.name, error.message)
          }
        }
      )
      
      scanningControllerRef.current = result
      
    } catch (error: any) {
      console.error('Error iniciando escaneo:', error)
      
      let errorMessage = 'No se pudo iniciar el escáner'
      
      if (error.message?.includes('cámara') || error.message?.includes('camera')) {
        errorMessage = 'No se pudo acceder a la cámara. Por favor verifica los permisos e intenta nuevamente.'
      } else if (error.message) {
        errorMessage = `Error al iniciar el escáner: ${error.message}`
      }
      
      toast.error(errorMessage)
      setIsScanning(false)
    }
  }

  const stopScanning = () => {
    setIsScanning(false)
    isScanningRef.current = false
    
    // Detener el decoder si está activo
    if (scanningControllerRef.current) {
      try {
        // Intentar diferentes métodos para detener el decoder
        if (typeof scanningControllerRef.current.stop === 'function') {
          scanningControllerRef.current.stop()
        } else if (typeof scanningControllerRef.current.stopAsyncDecode === 'function') {
          scanningControllerRef.current.stopAsyncDecode()
        } else if (typeof scanningControllerRef.current.reset === 'function') {
          scanningControllerRef.current.reset()
        }
        scanningControllerRef.current = null
      } catch (error) {
        console.error('Error deteniendo decoder:', error)
      }
    }
    
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => {
        track.stop()
      })
      streamRef.current = null
    }
    
    if (videoRef.current) {
      videoRef.current.srcObject = null
    }
    
    // Asegurarse de que el estado de alerta esté sincronizado
    // No cambiar showAlertRef aquí, solo limpiar si no hay modal abierto
  }

  const handleScanConfirm = () => {
    const codeToScan = scannedCode
    if (!codeToScan || isScanningQR || isProcessingRef.current) {
      return
    }
    
    // Verificar autenticación antes de escanear
    if (!isAuthenticated) {
      toast.error('Debes iniciar sesión para escanear códigos QR')
      navigate('/login')
      return
    }
    
    // Cerrar el modal inmediatamente
    showAlertRef.current = false
    setShowAlert(false)
    
    // Marcar como procesando inmediatamente para evitar múltiples escaneos
    isProcessingRef.current = true
    setIsProcessing(true)
    
    // Asegurarse de que el escáner esté detenido
    stopScanning()
    
    scanQR(codeToScan, {
      onSuccess: (transaction) => {
        console.log('Escaneo exitoso en componente, transacción recibida:', transaction)
        
        // Limpiar todo el estado después del éxito
        setIsProcessing(false)
        isProcessingRef.current = false
        
        // Mantener el código escaneado en lastScannedCodeRef para evitar re-escaneo inmediato
        // Solo limpiarlo después de un tiempo o cuando el usuario inicie un nuevo escaneo
        // lastScannedCodeRef.current se limpiará cuando se inicie un nuevo escaneo
        
        // Limpiar el código escaneado del estado
        setScannedCode(null)
        currentScannedCodeRef.current = null
        
        // Mantener lastScannedCodeRef para evitar re-escaneo inmediato del mismo código
        // Se limpiará cuando el usuario inicie un nuevo escaneo
        
        // Esperar un momento para que se actualice la billetera
        setTimeout(() => {
          // Forzar actualización del dashboard si está abierto
          console.log('Enviando evento wallet-updated')
          window.dispatchEvent(new CustomEvent('wallet-updated', { detail: { transaction } }))
        }, 300)
        
        reset() // Resetear el estado de la mutación
        
        // NO reiniciar el escáner automáticamente - el usuario debe hacer clic en "Iniciar Escaneo"
      },
      onError: (error: any) => {
        console.error('Error en escaneo:', error)
        console.error('Detalles completos del error:', {
          message: error?.message,
          response: error?.response?.data,
          status: error?.response?.status
        })
        
        // Si es un error de autenticación, redirigir al login
        if (error?.response?.status === 401 || 
            (error?.response?.status === 403 && 
             (error?.response?.data?.detail === 'Not authenticated' || 
              error?.response?.data?.detail?.includes('Not authenticated'))) ||
            error?.message?.includes('No estás autenticado')) {
          toast.error('Tu sesión ha expirado. Por favor inicia sesión nuevamente.')
          setTimeout(() => {
            navigate('/login')
          }, 1500)
          return
        }
        
        // El mensaje de error ya se muestra en el hook useQRScanner
        // Aquí solo limpiamos el estado para permitir reintentar
        
        // Limpiar estado después del error
        setIsProcessing(false)
        isProcessingRef.current = false
        setScannedCode(null)
        currentScannedCodeRef.current = null
        
        // Limpiar lastScannedCodeRef para permitir reintentar con el mismo código
        // después de un breve delay
        setTimeout(() => {
          lastScannedCodeRef.current = null
        }, 2000) // Esperar 2 segundos antes de permitir re-escaneo del mismo código
        
        reset() // Resetear el estado de la mutación
        
        // NO reiniciar el escáner automáticamente - el usuario debe hacer clic en "Iniciar Escaneo"
      }
    })
  }

  const toggleFlash = () => {
    if (streamRef.current) {
      const videoTrack = streamRef.current.getVideoTracks()[0]
      if (videoTrack && videoTrack.getCapabilities().torch) {
        videoTrack.applyConstraints({
          advanced: [{ torch: !flashOn }]
        }).then(() => {
          setFlashOn(!flashOn)
        }).catch(error => {
          console.error('Error cambiando flash:', error)
        })
      }
    }
  }

  // Mostrar spinner mientras se verifica la autenticación
  if (authLoading) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonTitle>Escanear QR</IonTitle>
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

  // Si no está autenticado, no mostrar nada (ya se redirigió)
  if (!isAuthenticated) {
    return null
  }

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Escanear QR</IonTitle>
          <IonButton slot="end" fill="clear" color="medium" onClick={logout}>
            <IonIcon icon={logOutOutline} slot="icon-only" />
          </IonButton>
        </IonToolbar>
      </IonHeader>
      
      <IonContent className="ion-padding">
        {/* Instrucciones */}
        <IonCard className="ios-rounded-large mb-4">
          <IonCardHeader>
            <IonCardTitle>
              <IonIcon icon={qrCodeOutline} className="mr-2" />
              Escáner de Códigos QR
            </IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <p className="text-gray-600">
              Apunta la cámara hacia el código QR que recibiste después de tu servicio
            </p>
          </IonCardContent>
        </IonCard>

        {/* Contenedor de la cámara */}
        <div className="relative bg-black rounded-xl overflow-hidden ios-shadow-lg">
          <video
            ref={videoRef}
            className="w-full h-64 object-cover"
            playsInline
            muted
          />
          
          {/* Overlay de escaneo */}
          {isScanning && (
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="border-2 border-white border-dashed w-48 h-48 rounded-lg flex items-center justify-center">
                <IonSpinner name="crescent" color="light" />
              </div>
            </div>
          )}
          
          {/* Botón de flash */}
          {isScanning && (
            <IonFab vertical="top" horizontal="end" slot="fixed">
              <IonFabButton size="small" onClick={toggleFlash}>
                <IonIcon icon={flashOn ? flashOffOutline : flashOutline} />
              </IonFabButton>
            </IonFab>
          )}
        </div>

        {/* Controles */}
        <div className="mt-6 space-y-4">
          {!isScanning ? (
            <IonButton
              expand="block"
              size="large"
              onClick={startScanning}
              disabled={hasPermission === false}
              className="ios-rounded-large"
            >
              <IonIcon icon={cameraOutline} slot="start" />
              {hasPermission === false ? 'Cámara no disponible' : 'Iniciar Escaneo'}
            </IonButton>
          ) : (
            <IonButton
              expand="block"
              size="large"
              fill="outline"
              color="danger"
              onClick={stopScanning}
              className="ios-rounded-large"
            >
              Detener Escaneo
            </IonButton>
          )}
        </div>

        {/* Información adicional */}
        <IonCard className="ios-rounded-large mt-6">
          <IonCardHeader>
            <IonCardTitle>Consejos para escanear</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <ul className="space-y-2 text-sm text-gray-600">
              <li>• Asegúrate de que el código QR esté bien iluminado</li>
              <li>• Mantén el teléfono estable</li>
              <li>• El código debe estar completamente visible en la pantalla</li>
              <li>• Los códigos QR de BarberHome comienzan con "BH_"</li>
            </ul>
          </IonCardContent>
        </IonCard>

        {/* Alert de confirmación */}
        <IonAlert
          isOpen={showAlert && !isProcessing}
          onDidDismiss={() => {
            // Solo permitir cerrar si no está procesando
            if (!isProcessingRef.current && !isScanningQR) {
              showAlertRef.current = false
              setShowAlert(false)
              setScannedCode(null)
              currentScannedCodeRef.current = null
              // Limpiar lastScannedCodeRef después de un delay más largo para evitar re-detección
              setTimeout(() => {
                lastScannedCodeRef.current = null
              }, 3000) // Aumentar a 3 segundos para evitar bucles
            }
          }}
          header="Código QR Detectado"
          message={`¿Deseas escanear el código: ${scannedCode}?`}
          buttons={[
            {
              text: 'Cancelar',
              role: 'cancel',
              handler: () => {
                // Limpiar estado al cancelar
                showAlertRef.current = false
                setShowAlert(false)
                setScannedCode(null)
                currentScannedCodeRef.current = null
                setIsProcessing(false)
                isProcessingRef.current = false
                // Limpiar después de un delay más largo para evitar re-detección inmediata
                setTimeout(() => {
                  lastScannedCodeRef.current = null
                }, 3000) // Aumentar a 3 segundos para evitar bucles
              }
            },
            {
              text: isScanningQR || isProcessing ? 'Procesando...' : 'Escanear',
              handler: handleScanConfirm,
              disabled: isScanningQR || isProcessing
            }
          ]}
        />
      </IonContent>
    </IonPage>
  )
}

export default QRScanner


