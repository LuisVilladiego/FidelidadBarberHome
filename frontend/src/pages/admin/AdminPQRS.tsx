import React, { useState, useEffect } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonBadge, IonGrid, IonRow, IonCol, IonSpinner,
  IonBackButton, IonButtons, IonSelect, IonSelectOption,
  IonModal, IonTextarea, IonItem, IonLabel, IonIcon
} from '@ionic/react'
import { arrowBackOutline, createOutline, closeOutline } from 'ionicons/icons'
import toast from 'react-hot-toast'
import apiService from '../../services/api'

interface PQR {
  id: string
  user_id: string
  type: 'petition' | 'complaint' | 'claim' | 'suggestion'
  title: string
  message: string
  status: 'open' | 'in_progress' | 'resolved' | 'closed'
  response?: string
  responded_by?: string
  responded_at?: string
  created_at: string
}

const AdminPQRS: React.FC = () => {
  const [pqrs, setPqrs] = useState<PQR[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [statusFilter, setStatusFilter] = useState<string>('')
  const [showResponseModal, setShowResponseModal] = useState(false)
  const [selectedPQR, setSelectedPQR] = useState<PQR | null>(null)
  const [responseText, setResponseText] = useState('')

  useEffect(() => {
    loadPQRS()
  }, [statusFilter])

  const loadPQRS = async () => {
    setIsLoading(true)
    try {
      const data = await apiService.getAllPQRS(0, 100, statusFilter || undefined)
      setPqrs(data)
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error cargando PQRS')
    } finally {
      setIsLoading(false)
    }
  }

  const handleRespond = (pqr: PQR) => {
    setSelectedPQR(pqr)
    setResponseText(pqr.response || '')
    setShowResponseModal(true)
  }

  const handleSubmitResponse = async () => {
    if (!selectedPQR || !responseText.trim()) {
      toast.error('Por favor ingresa una respuesta')
      return
    }

    try {
      const newStatus = selectedPQR.status === 'open' ? 'in_progress' : 'resolved'
      await apiService.updatePQR(selectedPQR.id, {
        response: responseText,
        status: newStatus
      })
      toast.success('Respuesta enviada correctamente')
      setShowResponseModal(false)
      setSelectedPQR(null)
      setResponseText('')
      loadPQRS()
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error enviando respuesta')
    }
  }

  const handleStatusChange = async (pqrId: string, newStatus: string) => {
    try {
      await apiService.updatePQR(pqrId, { status: newStatus })
      toast.success('Estado actualizado')
      loadPQRS()
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error actualizando estado')
    }
  }

  const getTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      petition: 'Petición',
      complaint: 'Queja',
      claim: 'Reclamo',
      suggestion: 'Sugerencia'
    }
    return labels[type] || type
  }

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'complaint':
        return 'danger'
      case 'claim':
        return 'warning'
      case 'suggestion':
        return 'success'
      default:
        return 'primary'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'open':
        return 'danger'
      case 'in_progress':
        return 'warning'
      case 'resolved':
        return 'success'
      case 'closed':
        return 'medium'
      default:
        return 'primary'
    }
  }

  const getStatusLabel = (status: string) => {
    const labels: Record<string, string> = {
      open: 'Abierta',
      in_progress: 'En Proceso',
      resolved: 'Resuelta',
      closed: 'Cerrada'
    }
    return labels[status] || status
  }

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonButtons slot="start">
            <IonBackButton defaultHref="/admin" />
          </IonButtons>
          <IonTitle>Gestión de PQRS</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonCard>
          <IonCardContent>
            <IonSelect
              value={statusFilter}
              placeholder="Filtrar por estado"
              onIonChange={(e) => setStatusFilter(e.detail.value)}
            >
              <IonSelectOption value="">Todas</IonSelectOption>
              <IonSelectOption value="open">Abiertas</IonSelectOption>
              <IonSelectOption value="in_progress">En Proceso</IonSelectOption>
              <IonSelectOption value="resolved">Resueltas</IonSelectOption>
              <IonSelectOption value="closed">Cerradas</IonSelectOption>
            </IonSelect>
          </IonCardContent>
        </IonCard>

        {isLoading ? (
          <div className="flex justify-center items-center h-full">
            <IonSpinner />
          </div>
        ) : pqrs.length === 0 ? (
          <IonCard>
            <IonCardContent>
              <p className="text-center text-gray-500">No hay solicitudes PQRS</p>
            </IonCardContent>
          </IonCard>
        ) : (
          <IonGrid>
            <IonRow>
              {pqrs.map((pqr) => (
                <IonCol size="12" key={pqr.id}>
                  <IonCard>
                    <IonCardHeader>
                      <div className="flex justify-between items-start">
                        <div>
                          <IonCardTitle>{pqr.title}</IonCardTitle>
                          <div className="flex gap-2 mt-2">
                            <IonBadge color={getTypeColor(pqr.type)}>
                              {getTypeLabel(pqr.type)}
                            </IonBadge>
                            <IonBadge color={getStatusColor(pqr.status)}>
                              {getStatusLabel(pqr.status)}
                            </IonBadge>
                          </div>
                        </div>
                      </div>
                    </IonCardHeader>
                    <IonCardContent>
                      <p className="mb-3">{pqr.message}</p>
                      {pqr.response && (
                        <div className="bg-gray-100 p-3 rounded mb-3">
                          <strong>Respuesta:</strong>
                          <p>{pqr.response}</p>
                          {pqr.responded_at && (
                            <p className="text-xs text-gray-500 mt-1">
                              Respondido: {new Date(pqr.responded_at).toLocaleString()}
                            </p>
                          )}
                        </div>
                      )}
                      <p className="text-xs text-gray-500 mb-3">
                        Creado: {new Date(pqr.created_at).toLocaleString()}
                      </p>
                      <div className="flex gap-2">
                        {!pqr.response && (
                          <IonButton
                            expand="block"
                            onClick={() => handleRespond(pqr)}
                          >
                            <IonIcon icon={createOutline} slot="start" />
                            Responder
                          </IonButton>
                        )}
                        <IonSelect
                          value={pqr.status}
                          placeholder="Cambiar estado"
                          onIonChange={(e) => handleStatusChange(pqr.id, e.detail.value)}
                        >
                          <IonSelectOption value="open">Abierta</IonSelectOption>
                          <IonSelectOption value="in_progress">En Proceso</IonSelectOption>
                          <IonSelectOption value="resolved">Resuelta</IonSelectOption>
                          <IonSelectOption value="closed">Cerrada</IonSelectOption>
                        </IonSelect>
                      </div>
                    </IonCardContent>
                  </IonCard>
                </IonCol>
              ))}
            </IonRow>
          </IonGrid>
        )}

        {/* Modal para responder PQRS */}
        <IonModal isOpen={showResponseModal}>
          <IonHeader>
            <IonToolbar>
              <IonTitle>Responder PQRS</IonTitle>
              <IonButton slot="end" fill="clear" onClick={() => setShowResponseModal(false)}>
                <IonIcon icon={closeOutline} />
              </IonButton>
            </IonToolbar>
          </IonHeader>
          <IonContent className="ion-padding">
            {selectedPQR && (
              <IonCard>
                <IonCardHeader>
                  <IonCardTitle>{selectedPQR.title}</IonCardTitle>
                </IonCardHeader>
                <IonCardContent>
                  <p className="mb-3">{selectedPQR.message}</p>
                  <IonItem>
                    <IonLabel position="stacked">Respuesta *</IonLabel>
                    <IonTextarea
                      value={responseText}
                      onIonInput={(e) => setResponseText(e.detail.value!)}
                      placeholder="Escribe tu respuesta aquí..."
                      rows={6}
                    />
                  </IonItem>
                  <IonButton expand="block" className="ion-margin-top" onClick={handleSubmitResponse}>
                    Enviar Respuesta
                  </IonButton>
                </IonCardContent>
              </IonCard>
            )}
          </IonContent>
        </IonModal>
      </IonContent>
    </IonPage>
  )
}

export default AdminPQRS
