import React, { useState } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonIcon, IonSpinner, IonItem, IonLabel, IonInput,
  IonTextarea, IonSelect, IonSelectOption, IonBadge, IonBackButton,
  IonButtons, IonModal
} from '@ionic/react'
import { helpCircleOutline, addOutline, closeOutline, logOutOutline } from 'ionicons/icons'
import { useNavigate } from 'react-router-dom'
import { usePQRS, useCreatePQR, useAuth } from '../hooks/useAuth'
import toast from 'react-hot-toast'

const PQRS: React.FC = () => {
  const navigate = useNavigate()
  const { data: pqrs, isLoading } = usePQRS(0, 100)
  const { mutate: createPQR, isPending: isCreatingPQR } = useCreatePQR()
  const { logout } = useAuth()
  const [showModal, setShowModal] = useState(false)
  const [type, setType] = useState<string>('petition')
  const [title, setTitle] = useState('')
  const [message, setMessage] = useState('')

  const handleCreatePQR = () => {
    if (!title || !message) {
      toast.error('Por favor completa todos los campos')
      return
    }

    createPQR({
      type: type as any,
      title,
      message
    })
    setShowModal(false)
    setTitle('')
    setMessage('')
    setType('petition')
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

  if (isLoading) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonButtons slot="start">
              <IonBackButton defaultHref="/dashboard" />
            </IonButtons>
            <IonTitle>PQRS</IonTitle>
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
          <IonTitle>PQRS</IonTitle>
          <IonButton slot="end" fill="clear" onClick={() => setShowModal(true)}>
            <IonIcon icon={addOutline} />
          </IonButton>
          <IonButton slot="end" fill="clear" color="medium" onClick={logout}>
            <IonIcon icon={logOutOutline} slot="icon-only" />
          </IonButton>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        {pqrs && pqrs.length > 0 ? (
          <div className="space-y-4">
            {pqrs.map((pqr: any) => (
              <IonCard key={pqr.id}>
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
                  <p className="text-xs text-gray-500">
                    Creado: {new Date(pqr.created_at).toLocaleString()}
                  </p>
                </IonCardContent>
              </IonCard>
            ))}
          </div>
        ) : (
          <IonCard>
            <IonCardContent>
              <div className="text-center py-8">
                <IonIcon icon={helpCircleOutline} size="large" className="text-gray-400 mb-4" />
                <p className="text-gray-500">No tienes PQRS registradas</p>
                <IonButton
                  expand="block"
                  className="ion-margin-top"
                  onClick={() => setShowModal(true)}
                >
                  <IonIcon icon={addOutline} slot="start" />
                  Crear PQRS
                </IonButton>
              </div>
            </IonCardContent>
          </IonCard>
        )}

        {/* Modal para crear PQRS */}
        <IonModal isOpen={showModal} onDidDismiss={() => setShowModal(false)}>
          <IonHeader>
            <IonToolbar>
              <IonTitle>Crear PQRS</IonTitle>
              <IonButton slot="end" fill="clear" onClick={() => setShowModal(false)}>
                <IonIcon icon={closeOutline} />
              </IonButton>
            </IonToolbar>
          </IonHeader>
          <IonContent className="ion-padding">
            <IonCard>
              <IonCardContent>
                <IonItem>
                  <IonLabel position="stacked">Tipo *</IonLabel>
                  <IonSelect value={type} onIonChange={(e) => setType(e.detail.value)}>
                    <IonSelectOption value="petition">Petición</IonSelectOption>
                    <IonSelectOption value="complaint">Queja</IonSelectOption>
                    <IonSelectOption value="claim">Reclamo</IonSelectOption>
                    <IonSelectOption value="suggestion">Sugerencia</IonSelectOption>
                  </IonSelect>
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Título *</IonLabel>
                  <IonInput
                    value={title}
                    onIonInput={(e) => setTitle(e.detail.value!)}
                    placeholder="Título de tu PQRS"
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Mensaje *</IonLabel>
                  <IonTextarea
                    value={message}
                    onIonInput={(e) => setMessage(e.detail.value!)}
                    placeholder="Describe tu petición, queja, reclamo o sugerencia..."
                    rows={6}
                  />
                </IonItem>
                <IonButton
                  expand="block"
                  className="ion-margin-top"
                  onClick={handleCreatePQR}
                  disabled={isCreatingPQR || !title || !message}
                >
                  {isCreatingPQR ? 'Enviando...' : 'Enviar PQRS'}
                </IonButton>
              </IonCardContent>
            </IonCard>
          </IonContent>
        </IonModal>
      </IonContent>
    </IonPage>
  )
}

export default PQRS
