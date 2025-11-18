import React, { useEffect } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonGrid, IonRow, IonCol, IonIcon, IonButton, IonSpinner,
  IonRefresher, IonRefresherContent, RefresherEventDetail
} from '@ionic/react'
import {
  peopleOutline, storefrontOutline, qrCodeOutline,
  documentTextOutline, cashOutline, statsChartOutline,
  helpCircleOutline, refreshOutline, logOutOutline
} from 'ionicons/icons'
import { useNavigate } from 'react-router-dom'
import { useAdminStats, useAuth } from '../../hooks/useAuth'

const AdminDashboard: React.FC = () => {
  const navigate = useNavigate()
  const { logout, isAuthenticated, user } = useAuth()
  const { data: stats, isLoading, error, refetch } = useAdminStats()

  // Debug: log stats cuando cambien
  useEffect(() => {
    console.log('AdminDashboard - Stats:', stats)
    console.log('AdminDashboard - Loading:', isLoading)
    console.log('AdminDashboard - Error:', error)
    console.log('AdminDashboard - Authenticated:', isAuthenticated)
    console.log('AdminDashboard - User:', user)
  }, [stats, isLoading, error, isAuthenticated, user])

  const handleRefresh = async (event: CustomEvent<RefresherEventDetail>) => {
    try {
      await refetch()
    } catch (error) {
      console.error('Error refreshing stats:', error)
    }
    event.detail.complete()
  }
  
  // Refrescar estadísticas cada 30 segundos
  useEffect(() => {
    const interval = setInterval(() => {
      refetch()
    }, 30000) // 30 segundos
    
    return () => clearInterval(interval)
  }, [refetch])

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  if (isLoading) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonTitle>Panel de Administración</IonTitle>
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

  if (error) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonTitle>Panel de Administración</IonTitle>
          </IonToolbar>
        </IonHeader>
        <IonContent className="ion-padding">
          <IonCard>
            <IonCardContent>
              <div className="text-center">
                <p className="text-red-600 mb-4">Error cargando estadísticas</p>
                <IonButton onClick={() => refetch()}>Reintentar</IonButton>
              </div>
            </IonCardContent>
          </IonCard>
        </IonContent>
      </IonPage>
    )
  }

  const quickStats = [
    { 
      title: 'Usuarios Totales', 
      value: stats?.total_users || 0, 
      icon: peopleOutline, 
      color: 'primary' 
    },
    { 
      title: 'Productos', 
      value: stats?.total_products || 0, 
      icon: storefrontOutline, 
      color: 'success' 
    },
    { 
      title: 'Pedidos', 
      value: stats?.total_orders || 0, 
      icon: documentTextOutline, 
      color: 'warning' 
    },
    { 
      title: 'Puntos Ganados', 
      value: stats?.total_points_earned?.toLocaleString() || '0', 
      icon: cashOutline, 
      color: 'success' 
    },
    { 
      title: 'PQRS Activas', 
      value: stats?.active_pqrs || 0, 
      icon: helpCircleOutline, 
      color: 'danger' 
    },
    { 
      title: 'QR Generados', 
      value: stats?.total_qr_codes || 0, 
      icon: qrCodeOutline, 
      color: 'tertiary' 
    }
  ]

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Panel de Administración</IonTitle>
          <IonButton slot="end" fill="clear" onClick={handleLogout}>
            <IonIcon icon={logOutOutline} />
          </IonButton>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonRefresher slot="fixed" onIonRefresh={handleRefresh}>
          <IonRefresherContent></IonRefresherContent>
        </IonRefresher>

        <div className="flex justify-between items-center mb-4">
          <h2 className="text-2xl font-bold">Bienvenido, Administrador</h2>
          <IonButton fill="outline" size="small" onClick={() => refetch()}>
            <IonIcon icon={refreshOutline} slot="start" />
            Actualizar
          </IonButton>
        </div>
        
        {/* Estadísticas rápidas */}
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Resumen General</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <IonGrid>
              <IonRow>
                {quickStats.map((stat, index) => (
                  <IonCol size="6" key={index}>
                    <div className="text-center p-4 border rounded-lg bg-gray-50">
                      <IonIcon icon={stat.icon} size="large" color={stat.color as any} />
                      <h3 className="text-xl font-bold mt-2">{stat.value}</h3>
                      <p className="text-sm text-gray-600">{stat.title}</p>
                    </div>
                  </IonCol>
                ))}
              </IonRow>
            </IonGrid>
          </IonCardContent>
        </IonCard>

        {/* Estadísticas adicionales */}
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Estadísticas de Puntos</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <IonGrid>
              <IonRow>
                <IonCol size="6">
                  <div className="text-center">
                    <p className="text-sm text-gray-600">Puntos Ganados</p>
                    <h3 className="text-2xl font-bold text-green-600">
                      {stats?.total_points_earned?.toLocaleString() || '0'}
                    </h3>
                  </div>
                </IonCol>
                <IonCol size="6">
                  <div className="text-center">
                    <p className="text-sm text-gray-600">Puntos Redimidos</p>
                    <h3 className="text-2xl font-bold text-red-600">
                      {stats?.total_points_redeemed?.toLocaleString() || '0'}
                    </h3>
                  </div>
                </IonCol>
              </IonRow>
            </IonGrid>
          </IonCardContent>
        </IonCard>

        {/* Acciones Rápidas */}
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Acciones Rápidas</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <IonGrid>
              <IonRow>
                <IonCol size="6">
                  <IonButton expand="block" fill="outline" onClick={() => navigate('/admin/products')}>
                    <IonIcon icon={storefrontOutline} slot="start" />
                    Gestionar Productos
                  </IonButton>
                </IonCol>
                <IonCol size="6">
                  <IonButton expand="block" fill="outline" onClick={() => navigate('/admin/users')}>
                    <IonIcon icon={peopleOutline} slot="start" />
                    Gestionar Usuarios
                  </IonButton>
                </IonCol>
                <IonCol size="6">
                  <IonButton expand="block" fill="outline" onClick={() => navigate('/admin/qr-codes')}>
                    <IonIcon icon={qrCodeOutline} slot="start" />
                    Códigos QR
                  </IonButton>
                </IonCol>
                <IonCol size="6">
                  <IonButton expand="block" fill="outline" onClick={() => navigate('/admin/orders')}>
                    <IonIcon icon={documentTextOutline} slot="start" />
                    Ver Pedidos
                  </IonButton>
                </IonCol>
                <IonCol size="6">
                  <IonButton expand="block" fill="outline" onClick={() => navigate('/admin/pqrs')}>
                    <IonIcon icon={helpCircleOutline} slot="start" />
                    Gestionar PQRS
                  </IonButton>
                </IonCol>
              </IonRow>
            </IonGrid>
          </IonCardContent>
        </IonCard>
      </IonContent>
    </IonPage>
  )
}

export default AdminDashboard
