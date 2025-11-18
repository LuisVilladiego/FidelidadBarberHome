import React, { useState, useEffect, useCallback, useRef } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonIcon, IonInput, IonItem, IonLabel, IonModal,
  IonGrid, IonRow, IonCol, IonTextarea, IonSpinner, IonBackButton, IonButtons, IonBadge
} from '@ionic/react'
import { qrCodeOutline, closeOutline, addOutline, arrowBackOutline, downloadOutline, trashOutline, statsChartOutline } from 'ionicons/icons'
import toast from 'react-hot-toast'
import apiService from '../../services/api'

interface QRCode {
  id: string
  code: string
  value: number
  description?: string
  status: 'active' | 'used' | 'expired'
  expires_at?: string
  max_uses?: number | null
  use_count: number
  created_at: string
}

interface QRCodeImage {
  code: string
  image: string
  value: number
  status: string
}

const AdminQR: React.FC = () => {
  const [showModal, setShowModal] = useState(false)
  const [showStatsModal, setShowStatsModal] = useState(false)
  const [selectedQRId, setSelectedQRId] = useState<string | null>(null)
  const [qrStats, setQrStats] = useState<any>(null)
  const [loadingStats, setLoadingStats] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [qrCodes, setQRCodes] = useState<QRCode[]>([])
  const [qrImages, setQrImages] = useState<Record<string, string>>({})
  const [loadingImages, setLoadingImages] = useState<Record<string, boolean>>({})
  const loadingRef = useRef<Set<string>>(new Set())
  const [newQR, setNewQR] = useState({
    value: '',
    description: '',
    expires_in_hours: '24',
    max_uses: ''  // Vacío = ilimitado
  })

  const handleGenerateQR = async () => {
    if (!newQR.value || isNaN(Number(newQR.value))) {
      toast.error('Por favor ingresa un valor válido para los puntos')
      return
    }

    setIsLoading(true)
    try {
      const response = await apiService.createQRCode({
        value: Number(newQR.value),
        description: newQR.description || undefined,
        expires_in_hours: Number(newQR.expires_in_hours),
        max_uses: newQR.max_uses ? Number(newQR.max_uses) : undefined
      })
      
      toast.success(`Código QR ${response.code} generado exitosamente`)
      setShowModal(false)
      setNewQR({ value: '', description: '', expires_in_hours: '24', max_uses: '' })
      // Agregar el nuevo QR a la lista y cargar su imagen
      setQRCodes([response, ...qrCodes])
      if (response.status === 'active') {
        loadQRImage(response.id, response.code)
      }
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error generando código QR')
      console.error('Error:', error)
    } finally {
      setIsLoading(false)
    }
  }

  // Generar QR en el cliente como fallback usando una librería o API pública
  const generateQRClientSide = useCallback((qrId: string, code: string) => {
    // Usar API pública para generar QR
    const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodeURIComponent(code)}`
    setQrImages(prev => ({ ...prev, [qrId]: qrUrl }))
  }, [])

  // Cargar imagen del QR
  const loadQRImage = async (qrId: string, code: string) => {
    // Verificar si ya se está cargando o ya existe
    if (loadingRef.current.has(qrId) || qrImages[qrId]) {
      return
    }
    
    loadingRef.current.add(qrId)
    setLoadingImages(prev => ({ ...prev, [qrId]: true }))
    
    try {
      const data = await apiService.getQRCodeImage(qrId)
      setQrImages(prev => {
        if (prev[qrId]) return prev // Ya existe
        return { ...prev, [qrId]: data.image }
      })
    } catch (error) {
      console.error('Error cargando imagen QR:', error)
      // Generar QR en el cliente como fallback
      generateQRClientSide(qrId, code)
    } finally {
      loadingRef.current.delete(qrId)
      setLoadingImages(prev => {
        const newState = { ...prev }
        delete newState[qrId]
        return newState
      })
    }
  }

  // Cargar códigos QR al montar el componente
  useEffect(() => {
    const loadQRCodes = async () => {
      try {
        const codes = await apiService.getQRCodes()
        setQRCodes(codes)
        // Cargar imágenes para códigos activos después de un breve delay
        setTimeout(() => {
          codes.forEach(qr => {
            if (qr.status === 'active') {
              loadQRImage(qr.id, qr.code)
            }
          })
        }, 100)
      } catch (error) {
        console.error('Error cargando códigos QR:', error)
      }
    }
    loadQRCodes()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const handleDownloadQR = (qrId: string, code: string) => {
    const imageUrl = qrImages[qrId]
    if (!imageUrl) {
      toast.error('La imagen del QR aún se está cargando')
      return
    }

    const link = document.createElement('a')
    link.href = imageUrl
    link.download = `QR_${code}.png`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    toast.success('QR descargado correctamente')
  }

  const handleDeleteQR = async (qrId: string, code: string) => {
    if (!window.confirm(`¿Estás seguro de que deseas desactivar el código QR ${code}?`)) {
      return
    }

    try {
      await apiService.deleteQRCode(qrId)
      toast.success('Código QR desactivado correctamente')
      // Recargar la lista de códigos QR
      const codes = await apiService.getQRCodes()
      setQRCodes(codes)
      // Remover la imagen del QR desactivado
      setQrImages(prev => {
        const newImages = { ...prev }
        delete newImages[qrId]
        return newImages
      })
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Error al desactivar el código QR')
    }
  }

  const handleShowStats = async (qrId: string) => {
    setSelectedQRId(qrId)
    setShowStatsModal(true)
    setLoadingStats(true)
    try {
      const stats = await apiService.getQRCodeStats(qrId)
      setQrStats(stats)
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Error cargando estadísticas')
      setShowStatsModal(false)
    } finally {
      setLoadingStats(false)
    }
  }

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonButtons slot="start">
            <IonBackButton defaultHref="/admin" />
          </IonButtons>
          <IonTitle>Gestión de Códigos QR</IonTitle>
          <IonButton slot="end" onClick={() => setShowModal(true)}>
            <IonIcon icon={addOutline} slot="start" />
            Generar Nuevo QR
          </IonButton>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Códigos QR Generados</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            {qrCodes.length === 0 ? (
              <p className="text-center text-gray-500">No hay códigos QR generados aún</p>
            ) : (
              <IonGrid>
                <IonRow>
                  {qrCodes.map((qr) => (
                    <IonCol size="12" sizeMd="6" key={qr.id}>
                      <IonCard className="ion-margin-bottom">
                        <IonCardContent>
                          <div className="flex flex-col items-center text-center">
                            {/* Imagen del QR */}
                            {qr.status === 'active' ? (
                              <div className="mb-4">
                                {loadingImages[qr.id] ? (
                                  <div className="flex justify-center items-center w-48 h-48 bg-gray-100 rounded">
                                    <IonSpinner />
                                  </div>
                                ) : qrImages[qr.id] ? (
                                  <div className="relative">
                                    <img 
                                      src={qrImages[qr.id]} 
                                      alt={`QR Code ${qr.code}`}
                                      className="w-48 h-48 mx-auto border-2 border-gray-300 rounded-lg"
                                      onError={() => {
                                        // Fallback si la imagen falla
                                        generateQRClientSide(qr.id, qr.code)
                                      }}
                                    />
                                    <IonButton
                                      fill="clear"
                                      size="small"
                                      onClick={() => handleDownloadQR(qr.id, qr.code)}
                                      className="absolute top-0 right-0"
                                    >
                                      <IonIcon icon={downloadOutline} />
                                    </IonButton>
                                  </div>
                                ) : (
                                  <div className="flex justify-center items-center w-48 h-48 bg-gray-100 rounded">
                                    <IonButton
                                      fill="outline"
                                      onClick={() => loadQRImage(qr.id, qr.code)}
                                    >
                                      Generar QR
                                    </IonButton>
                                  </div>
                                )}
                              </div>
                            ) : (
                              <div className="mb-4 flex justify-center items-center w-48 h-48 bg-gray-200 rounded">
                                <p className="text-gray-500">QR no disponible</p>
                              </div>
                            )}

                            {/* Información del QR */}
                            <div className="w-full">
                              <p className="text-sm font-semibold text-gray-600 mb-1">
                                Puntos: <span className="text-lg font-bold text-blue-600">{qr.value}</span>
                              </p>
                              {qr.description && (
                                <p className="text-sm text-gray-600 mb-2">{qr.description}</p>
                              )}
                              <div className="mb-2">
                                <p className="text-xs text-gray-500">
                                  Usos: {qr.use_count || 0} {qr.max_uses ? `/ ${qr.max_uses}` : '(ilimitado)'}
                                </p>
                              </div>
                              <IonBadge 
                                color={qr.status === 'active' ? 'success' : qr.status === 'used' ? 'warning' : 'danger'}
                                className="mb-2"
                              >
                                {qr.status === 'active' ? 'Activo' : qr.status === 'used' ? 'Usado' : 'Expirado'}
                              </IonBadge>
                              <p className="text-xs text-gray-500 mt-2">
                                Creado: {new Date(qr.created_at).toLocaleDateString()}
                              </p>
                              {qr.expires_at && (
                                <p className="text-xs text-gray-500">
                                  Expira: {new Date(qr.expires_at).toLocaleDateString()}
                                </p>
                              )}
                              {/* Botones de acción */}
                              <div className="flex gap-2 mt-2">
                                <IonButton
                                  expand="block"
                                  color="primary"
                                  fill="outline"
                                  size="small"
                                  onClick={() => handleShowStats(qr.id)}
                                >
                                  <IonIcon icon={statsChartOutline} slot="start" />
                                  Estadísticas
                                </IonButton>
                                {qr.status === 'active' && (
                                  <IonButton
                                    expand="block"
                                    color="danger"
                                    fill="outline"
                                    size="small"
                                    onClick={() => handleDeleteQR(qr.id, qr.code)}
                                  >
                                    <IonIcon icon={trashOutline} slot="start" />
                                    Desactivar
                                  </IonButton>
                                )}
                              </div>
                            </div>
                          </div>
                        </IonCardContent>
                      </IonCard>
                    </IonCol>
                  ))}
                </IonRow>
              </IonGrid>
            )}
          </IonCardContent>
        </IonCard>

        {/* Modal para generar nuevo QR */}
        <IonModal isOpen={showModal}>
          <IonHeader>
            <IonToolbar>
              <IonTitle>Generar Nuevo Código QR</IonTitle>
              <IonButton slot="end" fill="clear" onClick={() => setShowModal(false)}>
                <IonIcon icon={closeOutline} />
              </IonButton>
            </IonToolbar>
          </IonHeader>
          <IonContent className="ion-padding">
            <IonCard>
              <IonCardHeader>
                <IonCardTitle>Configuración del Código QR</IonCardTitle>
              </IonCardHeader>
              <IonCardContent>
                <IonItem>
                  <IonLabel position="stacked">Valor en Puntos *</IonLabel>
                  <IonInput 
                    type="number" 
                    value={newQR.value}
                    onIonInput={(e) => setNewQR({...newQR, value: e.detail.value!})}
                    placeholder="100"
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Descripción</IonLabel>
                  <IonTextarea
                    value={newQR.description}
                    onIonInput={(e) => setNewQR({...newQR, description: e.detail.value!})}
                    placeholder="Descripción del código QR"
                    rows={3}
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Vigencia (horas)</IonLabel>
                  <IonInput 
                    type="number" 
                    value={newQR.expires_in_hours}
                    onIonInput={(e) => setNewQR({...newQR, expires_in_hours: e.detail.value!})}
                    placeholder="24"
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Límite de usos (opcional)</IonLabel>
                  <IonInput 
                    type="number" 
                    value={newQR.max_uses}
                    onIonInput={(e) => setNewQR({...newQR, max_uses: e.detail.value!})}
                    placeholder="Dejar vacío para ilimitado"
                  />
                  <p slot="helper" className="text-xs text-gray-500 mt-1">
                    Deja vacío para permitir usos ilimitados, o ingresa un número para limitar los usos
                  </p>
                </IonItem>
                <IonButton 
                  expand="block" 
                  className="ion-margin-top" 
                  onClick={handleGenerateQR}
                  disabled={isLoading}
                >
                  {isLoading ? <IonSpinner /> : (
                    <>
                      <IonIcon icon={qrCodeOutline} slot="start" />
                      Generar Código QR
                    </>
                  )}
                </IonButton>
              </IonCardContent>
            </IonCard>
          </IonContent>
        </IonModal>

        {/* Modal de estadísticas */}
        <IonModal isOpen={showStatsModal}>
          <IonHeader>
            <IonToolbar>
              <IonTitle>Estadísticas del Código QR</IonTitle>
              <IonButton slot="end" fill="clear" onClick={() => {
                setShowStatsModal(false)
                setQrStats(null)
                setSelectedQRId(null)
              }}>
                <IonIcon icon={closeOutline} />
              </IonButton>
            </IonToolbar>
          </IonHeader>
          <IonContent className="ion-padding">
            {loadingStats ? (
              <div className="flex justify-center items-center h-full">
                <IonSpinner />
              </div>
            ) : qrStats ? (
              <div className="space-y-4">
                {/* Información general */}
                <IonCard>
                  <IonCardHeader>
                    <IonCardTitle>Información del QR</IonCardTitle>
                  </IonCardHeader>
                  <IonCardContent>
                    <div className="space-y-2">
                      <p><strong>Código:</strong> {qrStats.code}</p>
                      <p><strong>Valor:</strong> {qrStats.value} puntos</p>
                      {qrStats.description && <p><strong>Descripción:</strong> {qrStats.description}</p>}
                      <p><strong>Estado:</strong> 
                        <IonBadge color={qrStats.status === 'active' ? 'success' : qrStats.status === 'used' ? 'warning' : 'danger'} className="ml-2">
                          {qrStats.status === 'active' ? 'Activo' : qrStats.status === 'used' ? 'Usado' : 'Expirado'}
                        </IonBadge>
                      </p>
                      <p><strong>Usos:</strong> {qrStats.use_count} {qrStats.max_uses ? `/ ${qrStats.max_uses}` : '(ilimitado)'}</p>
                      <p><strong>Puntos totales otorgados:</strong> {qrStats.total_points_granted} puntos</p>
                      <p><strong>Creado:</strong> {new Date(qrStats.created_at).toLocaleString()}</p>
                      {qrStats.expires_at && (
                        <p><strong>Expira:</strong> {new Date(qrStats.expires_at).toLocaleString()}</p>
                      )}
                    </div>
                  </IonCardContent>
                </IonCard>

                {/* Lista de usos */}
                <IonCard>
                  <IonCardHeader>
                    <IonCardTitle>Historial de Usos ({qrStats.usages?.length || 0})</IonCardTitle>
                  </IonCardHeader>
                  <IonCardContent>
                    {qrStats.usages && qrStats.usages.length > 0 ? (
                      <div className="space-y-3">
                        {qrStats.usages.map((usage: any, index: number) => (
                          <div key={usage.id} className="p-3 border rounded-lg">
                            <div className="flex justify-between items-start">
                              <div>
                                <p className="font-semibold">{usage.user_name}</p>
                                <p className="text-sm text-gray-600">{usage.user_email}</p>
                                <p className="text-xs text-gray-500 mt-1">
                                  {new Date(usage.used_at).toLocaleString()}
                                </p>
                              </div>
                              <IonBadge color="success">+{qrStats.value} pts</IonBadge>
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <p className="text-center text-gray-500 py-4">Este código QR aún no ha sido usado</p>
                    )}
                  </IonCardContent>
                </IonCard>
              </div>
            ) : null}
          </IonContent>
        </IonModal>
      </IonContent>
    </IonPage>
  )
}

export default AdminQR

