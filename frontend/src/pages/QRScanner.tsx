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
import { qrCodeOutline, cameraOutline, flashOutline, flashOffOutline } from 'ionicons/icons'
import { BrowserQRCodeReader } from '@zxing/library'
import { useQRScanner } from '../hooks/useAuth'
import toast from 'react-hot-toast'

const QRScanner: React.FC = () => {
  const [isScanning, setIsScanning] = useState(false)
  const [hasPermission, setHasPermission] = useState<boolean | null>(null)
  const [flashOn, setFlashOn] = useState(false)
  const [showAlert, setShowAlert] = useState(false)
  const [scannedCode, setScannedCode] = useState<string | null>(null)
  
  const videoRef = useRef<HTMLVideoElement>(null)
  const codeReader = useRef<BrowserQRCodeReader | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  
  const { mutate: scanQR, isPending: isScanningQR } = useQRScanner()

  useEffect(() => {
    // Inicializar el lector de códigos QR
    codeReader.current = new BrowserQRCodeReader()
    
    return () => {
      stopScanning()
    }
  }, [])

  const requestCameraPermission = async () => {
    try {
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
      }
      
      return stream
    } catch (error) {
      console.error('Error accediendo a la cámara:', error)
      setHasPermission(false)
      toast.error('No se pudo acceder a la cámara')
      return null
    }
  }

  const startScanning = async () => {
    if (!codeReader.current) return

    try {
      const stream = await requestCameraPermission()
      if (!stream) return

      setIsScanning(true)
      
      // Configurar el lector
      const result = await codeReader.current.decodeFromVideoDevice(
        undefined,
        videoRef.current!,
        (result, error) => {
          if (result) {
            const code = result.getText()
            console.log('Código QR detectado:', code)
            
            // Validar formato del código
            if (code.startsWith('BH_')) {
              setScannedCode(code)
              setShowAlert(true)
              stopScanning()
            } else {
              toast.error('Código QR inválido')
            }
          }
          
          if (error && error.name !== 'NotFoundException') {
            console.error('Error escaneando QR:', error)
          }
        }
      )
      
    } catch (error) {
      console.error('Error iniciando escaneo:', error)
      toast.error('Error iniciando el escáner')
      setIsScanning(false)
    }
  }

  const stopScanning = () => {
    setIsScanning(false)
    
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop())
      streamRef.current = null
    }
    
    if (videoRef.current) {
      videoRef.current.srcObject = null
    }
  }

  const handleScanConfirm = () => {
    if (scannedCode) {
      scanQR(scannedCode)
      setScannedCode(null)
      setShowAlert(false)
    }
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

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Escanear QR</IonTitle>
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
          isOpen={showAlert}
          onDidDismiss={() => setShowAlert(false)}
          header="Código QR Detectado"
          message={`¿Deseas escanear el código: ${scannedCode}?`}
          buttons={[
            {
              text: 'Cancelar',
              role: 'cancel'
            },
            {
              text: 'Escanear',
              handler: handleScanConfirm
            }
          ]}
        />
      </IonContent>
    </IonPage>
  )
}

export default QRScanner


