import React, { useEffect } from 'react'
import {
  IonContent,
  IonHeader,
  IonPage,
  IonTitle,
  IonToolbar,
  IonCard,
  IonCardContent,
  IonCardHeader,
  IonCardTitle,
  IonButton,
  IonIcon,
  IonGrid,
  IonRow,
  IonCol,
  IonSpinner
} from '@ionic/react'
import { 
  qrCodeOutline, 
  walletOutline, 
  storefrontOutline, 
  listOutline,
  personOutline,
  helpCircleOutline,
  settingsOutline,
  logOutOutline
} from 'ionicons/icons'
import { useNavigate } from 'react-router-dom'
import { useAuth, useWallet, useTransactionStats } from '../hooks/useAuth'
import toast from 'react-hot-toast'

const Dashboard: React.FC = () => {
  const navigate = useNavigate()
  const { user, isAuthenticated, isLoading: authLoading, logout } = useAuth()
  const { data: wallet, isLoading: walletLoading, refetch: refetchWallet } = useWallet()
  const { data: stats, isLoading: statsLoading, refetch: refetchStats } = useTransactionStats()

  // Escuchar eventos de actualización de billetera
  useEffect(() => {
    const handleWalletUpdate = (event: any) => {
      console.log('Evento wallet-updated recibido en Dashboard, actualizando billetera...', event.detail)
      // Refetch inmediato
      refetchWallet().then(() => {
        console.log('Wallet actualizada en Dashboard')
      }).catch(err => {
        console.error('Error actualizando wallet:', err)
      })
      refetchStats().then(() => {
        console.log('Stats actualizadas en Dashboard')
      }).catch(err => {
        console.error('Error actualizando stats:', err)
      })
    }
    
    window.addEventListener('wallet-updated', handleWalletUpdate as EventListener)
    return () => {
      window.removeEventListener('wallet-updated', handleWalletUpdate as EventListener)
    }
  }, [refetchWallet, refetchStats])

  if (authLoading || walletLoading) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonTitle>BarberHome</IonTitle>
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

  if (!isAuthenticated) {
    navigate('/login')
    return null
  }

  const handleNav = (route: string) => {
    navigate(route)
  }

  const handleLogout = () => {
    logout()
  }

  const quickActions = [
    {
      title: 'Escanear QR',
      icon: qrCodeOutline,
      color: 'primary',
      route: '/qr-scanner'
    },
    {
      title: 'Mi Billetera',
      icon: walletOutline,
      color: 'secondary',
      route: '/wallet'
    },
    {
      title: 'Productos',
      icon: storefrontOutline,
      color: 'tertiary',
      route: '/products'
    },
    {
      title: 'Mis Pedidos',
      icon: listOutline,
      color: 'success',
      route: '/orders'
    },
    {
      title: 'Mi Perfil',
      icon: personOutline,
      color: 'medium',
      route: '/profile'
    },
    {
      title: 'PQRS',
      icon: helpCircleOutline,
      color: 'warning',
      route: '/pqrs'
    }
  ]

  if (user?.role === 'admin') {
    quickActions.push({
      title: 'Administración',
      icon: settingsOutline,
      color: 'dark',
      route: '/admin'
    })
  }

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>BarberHome</IonTitle>
          <IonButton
            slot="end"
            fill="clear"
            color="medium"
            onClick={handleLogout}
            className="ion-margin-end"
          >
            <IonIcon icon={logOutOutline} slot="icon-only" />
          </IonButton>
        </IonToolbar>
      </IonHeader>
      
      <IonContent className="ion-padding">
        {/* Saludo */}
        <IonCard className="ios-rounded-large">
          <IonCardHeader>
            <IonCardTitle>
              ¡Hola, {user?.first_name}! 👋
            </IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <p>Bienvenido a tu panel de BarberHome</p>
          </IonCardContent>
        </IonCard>

        {/* Resumen de puntos */}
        <IonCard className="ios-rounded-large">
          <IonCardHeader>
            <IonCardTitle>Mis Puntos</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <div className="text-center">
              <h1 className="text-4xl font-bold text-blue-600">
                {wallet?.balance || 0}
              </h1>
              <p className="text-gray-600">puntos disponibles</p>
              <div className="flex justify-between mt-4 text-sm">
                <span>Ganados: {wallet?.total_earned || 0}</span>
                <span>Redimidos: {wallet?.total_redeemed || 0}</span>
              </div>
            </div>
          </IonCardContent>
        </IonCard>

        {/* Estadísticas rápidas */}
        {stats && (
          <IonCard className="ios-rounded-large">
            <IonCardHeader>
              <IonCardTitle>Estadísticas del Mes</IonCardTitle>
            </IonCardHeader>
            <IonCardContent>
              <IonGrid>
                <IonRow>
                  <IonCol size="6">
                    <div className="text-center">
                      <h3 className="text-2xl font-bold text-green-600">
                        {stats.recent_transactions_count || 0}
                      </h3>
                      <p className="text-sm text-gray-600">Transacciones</p>
                    </div>
                  </IonCol>
                  <IonCol size="6">
                    <div className="text-center">
                      <h3 className="text-2xl font-bold text-blue-600">
                        {stats.current_balance || 0}
                      </h3>
                      <p className="text-sm text-gray-600">Saldo Actual</p>
                    </div>
                  </IonCol>
                </IonRow>
              </IonGrid>
            </IonCardContent>
          </IonCard>
        )}

        {/* Acciones rápidas */}
        <IonCard className="ios-rounded-large">
          <IonCardHeader>
            <IonCardTitle>Acciones Rápidas</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <IonGrid>
              <IonRow>
                {quickActions.map((action, index) => (
                  <IonCol size="6" key={index}>
                    <IonButton
                      expand="block"
                      fill="outline"
                      color={action.color as any}
                      onClick={() => handleNav(action.route)}
                      className="ios-rounded h-20"
                    >
                      <div className="flex flex-col items-center">
                        <IonIcon icon={action.icon} size="large" />
                        <span className="text-xs mt-1">{action.title}</span>
                      </div>
                    </IonButton>
                  </IonCol>
                ))}
              </IonRow>
            </IonGrid>
          </IonCardContent>
        </IonCard>

        {/* Información adicional */}
        <IonCard className="ios-rounded-large">
          <IonCardHeader>
            <IonCardTitle>¿Cómo funciona?</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <div className="space-y-3">
              <div className="flex items-start">
                <div className="bg-blue-100 rounded-full p-2 mr-3">
                  <IonIcon icon={qrCodeOutline} className="text-blue-600" />
                </div>
                <div>
                  <h4 className="font-semibold">1. Escanea códigos QR</h4>
                  <p className="text-sm text-gray-600">
                    Después de recibir un servicio, escanea el código QR para ganar puntos
                  </p>
                </div>
              </div>
              
              <div className="flex items-start">
                <div className="bg-green-100 rounded-full p-2 mr-3">
                  <IonIcon icon={walletOutline} className="text-green-600" />
                </div>
                <div>
                  <h4 className="font-semibold">2. Acumula puntos</h4>
                  <p className="text-sm text-gray-600">
                    Los puntos se acreditan automáticamente a tu billetera
                  </p>
                </div>
              </div>
              
              <div className="flex items-start">
                <div className="bg-purple-100 rounded-full p-2 mr-3">
                  <IonIcon icon={storefrontOutline} className="text-purple-600" />
                </div>
                <div>
                  <h4 className="font-semibold">3. Redime productos</h4>
                  <p className="text-sm text-gray-600">
                    Usa tus puntos para obtener productos o servicios gratuitos
                  </p>
                </div>
              </div>
            </div>
          </IonCardContent>
        </IonCard>
      </IonContent>
    </IonPage>
  )
}

export default Dashboard


