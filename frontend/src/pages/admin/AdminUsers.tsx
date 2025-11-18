import React, { useState, useEffect } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonIcon, IonBadge, IonGrid, IonRow, IonCol,
  IonSpinner, IonBackButton, IonButtons, IonSearchbar,
  IonAlert
} from '@ionic/react'
import { arrowBackOutline, checkmarkCircleOutline, closeCircleOutline, personOutline, trashOutline } from 'ionicons/icons'
import toast from 'react-hot-toast'
import apiService from '../../services/api'

interface User {
  id: string
  email: string
  phone: string
  first_name: string
  last_name: string
  role: 'client' | 'admin' | 'barber'
  is_active: boolean
  is_verified: boolean
  email_verified: boolean
  profile_picture?: string | null
  created_at: string
  last_login?: string
}

const AdminUsers: React.FC = () => {
  const [users, setUsers] = useState<User[]>([])
  const [filteredUsers, setFilteredUsers] = useState<User[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [showDeleteAlert, setShowDeleteAlert] = useState(false)
  const [userToDelete, setUserToDelete] = useState<User | null>(null)

  useEffect(() => {
    loadUsers()
  }, [])

  useEffect(() => {
    if (searchTerm) {
      const filtered = users.filter(user =>
        user.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
        user.first_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        user.last_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        user.phone.includes(searchTerm)
      )
      setFilteredUsers(filtered)
    } else {
      setFilteredUsers(users)
    }
  }, [searchTerm, users])

  const loadUsers = async () => {
    setIsLoading(true)
    try {
      const data = await apiService.getAllUsers(0, 100)
      setUsers(data)
      setFilteredUsers(data)
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error cargando usuarios')
    } finally {
      setIsLoading(false)
    }
  }

  const handleToggleActive = async (user: User) => {
    try {
      if (user.is_active) {
        await apiService.deactivateUser(user.id)
        toast.success('Usuario desactivado')
      } else {
        await apiService.activateUser(user.id)
        toast.success('Usuario activado')
      }
      loadUsers()
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error actualizando usuario')
    }
  }

  const handleDeleteClick = (user: User) => {
    setUserToDelete(user)
    setShowDeleteAlert(true)
  }

  const handleDeleteConfirm = async () => {
    if (!userToDelete) return

    try {
      await apiService.deleteUser(userToDelete.id)
      toast.success('Usuario eliminado definitivamente')
      setShowDeleteAlert(false)
      setUserToDelete(null)
      loadUsers()
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          'Error al eliminar usuario'
      toast.error(errorMessage)
      setShowDeleteAlert(false)
      setUserToDelete(null)
    }
  }

  const getRoleBadgeColor = (role: string) => {
    switch (role) {
      case 'admin':
        return 'danger'
      case 'barber':
        return 'warning'
      default:
        return 'primary'
    }
  }

  const displayUsers = searchTerm ? filteredUsers : users

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonButtons slot="start">
            <IonBackButton defaultHref="/admin" />
          </IonButtons>
          <IonTitle>Gestión de Usuarios</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonSearchbar
          value={searchTerm}
          onIonInput={(e) => setSearchTerm(e.detail.value!)}
          placeholder="Buscar usuarios..."
          className="ion-margin-bottom"
        />

        {isLoading ? (
          <div className="flex justify-center items-center h-full">
            <IonSpinner />
          </div>
        ) : displayUsers.length === 0 ? (
          <IonCard>
            <IonCardContent>
              <p className="text-center text-gray-500">No hay usuarios encontrados</p>
            </IonCardContent>
          </IonCard>
        ) : (
          <IonGrid>
            <IonRow>
              {displayUsers.map((user) => (
                <IonCol size="12" sizeMd="6" key={user.id}>
                  <IonCard>
                    <IonCardHeader>
                      <div className="flex justify-between items-start">
                        <div className="flex items-center gap-3">
                          {/* Foto de perfil */}
                          <div className="w-16 h-16 rounded-full overflow-hidden bg-gray-200 flex-shrink-0">
                            {user.profile_picture ? (
                              <img
                                src={user.profile_picture}
                                alt={`${user.first_name} ${user.last_name}`}
                                className="w-full h-full object-cover"
                                onError={(e) => {
                                  const target = e.target as HTMLImageElement
                                  target.style.display = 'none'
                                  if (target.parentElement) {
                                    const placeholder = document.createElement('div')
                                    placeholder.className = 'w-full h-full flex items-center justify-center bg-gray-200 text-gray-400 text-xs'
                                    placeholder.textContent = user.first_name[0] + user.last_name[0]
                                    target.parentElement.appendChild(placeholder)
                                  }
                                }}
                              />
                            ) : (
                              <div className="w-full h-full flex items-center justify-center bg-gray-200 text-gray-400 text-lg font-semibold">
                                {user.first_name[0]}{user.last_name[0]}
                              </div>
                            )}
                          </div>
                          <div>
                            <IonCardTitle>
                              {user.first_name} {user.last_name}
                            </IonCardTitle>
                            <IonBadge color={getRoleBadgeColor(user.role)}>
                              {user.role}
                            </IonBadge>
                          </div>
                        </div>
                        <div>
                          {user.is_active ? (
                            <IonBadge color="success">Activo</IonBadge>
                          ) : (
                            <IonBadge color="danger">Inactivo</IonBadge>
                          )}
                        </div>
                      </div>
                    </IonCardHeader>
                    <IonCardContent>
                      <p className="mb-1">
                        <strong>Email:</strong> {user.email}
                      </p>
                      <p className="mb-1">
                        <strong>Teléfono:</strong> {user.phone}
                      </p>
                      <div className="flex items-center gap-2 mb-2 flex-wrap">
                        {user.is_verified ? (
                          <IonBadge color="success">
                            <IonIcon icon={checkmarkCircleOutline} className="mr-1" />
                            Teléfono Verificado
                          </IonBadge>
                        ) : (
                          <IonBadge color="warning">
                            <IonIcon icon={closeCircleOutline} className="mr-1" />
                            Teléfono No Verificado
                          </IonBadge>
                        )}
                        {user.email_verified ? (
                          <IonBadge color="success">
                            <IonIcon icon={checkmarkCircleOutline} className="mr-1" />
                            Email Verificado
                          </IonBadge>
                        ) : (
                          <IonBadge color="warning">
                            <IonIcon icon={closeCircleOutline} className="mr-1" />
                            Email No Verificado
                          </IonBadge>
                        )}
                      </div>
                      {user.last_login && (
                        <p className="text-xs text-gray-500 mb-2">
                          Último acceso: {new Date(user.last_login).toLocaleDateString()}
                        </p>
                      )}
                      <p className="text-xs text-gray-500 mb-3">
                        Registrado: {new Date(user.created_at).toLocaleDateString()}
                      </p>
                      <div className="flex gap-2">
                        <IonButton
                          expand="block"
                          color={user.is_active ? 'danger' : 'success'}
                          onClick={() => handleToggleActive(user)}
                        >
                          {user.is_active ? 'Desactivar' : 'Activar'}
                        </IonButton>
                        <IonButton
                          expand="block"
                          color="danger"
                          fill="outline"
                          onClick={() => handleDeleteClick(user)}
                        >
                          <IonIcon icon={trashOutline} slot="start" />
                          Eliminar
                        </IonButton>
                      </div>
                    </IonCardContent>
                  </IonCard>
                </IonCol>
              ))}
            </IonRow>
          </IonGrid>
        )}

        <IonAlert
          isOpen={showDeleteAlert}
          onDidDismiss={() => {
            setShowDeleteAlert(false)
            setUserToDelete(null)
          }}
          header="Eliminar Usuario"
          subHeader="¿Estás seguro?"
          message={userToDelete 
            ? `Esta acción eliminará permanentemente al usuario ${userToDelete.first_name} ${userToDelete.last_name} (${userToDelete.email}). Esta acción no se puede deshacer.`
            : 'Esta acción no se puede deshacer.'}
          buttons={[
            {
              text: 'Cancelar',
              role: 'cancel',
              cssClass: 'secondary'
            },
            {
              text: 'Eliminar',
              role: 'destructive',
              handler: handleDeleteConfirm
            }
          ]}
        />
      </IonContent>
    </IonPage>
  )
}

export default AdminUsers
