import React, { useEffect } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonIcon, IonSpinner, IonGrid, IonRow, IonCol,
  IonRefresher, IonRefresherContent, RefresherEventDetail
} from '@ionic/react'
import { walletOutline, arrowDownOutline, arrowUpOutline, refreshOutline, logOutOutline } from 'ionicons/icons'
import { useNavigate } from 'react-router-dom'
import { useWallet, useTransactions, useAuth } from '../hooks/useAuth'

const Wallet: React.FC = () => {
  const navigate = useNavigate()
  const { data: wallet, isLoading, refetch } = useWallet()
  const { data: transactions, isLoading: transactionsLoading, refetch: refetchTransactions } = useTransactions(0, 20)
  const { logout } = useAuth()

  // Escuchar eventos de actualización de billetera
  useEffect(() => {
    const handleWalletUpdate = (event: any) => {
      console.log('Evento wallet-updated recibido en Wallet, actualizando...', event.detail)
      // Refetch inmediato
      refetch().then(() => {
        console.log('Wallet actualizada en Wallet page')
      }).catch(err => {
        console.error('Error actualizando wallet:', err)
      })
      refetchTransactions().then(() => {
        console.log('Transacciones actualizadas en Wallet page')
      }).catch(err => {
        console.error('Error actualizando transacciones:', err)
      })
    }
    
    window.addEventListener('wallet-updated', handleWalletUpdate as EventListener)
    return () => {
      window.removeEventListener('wallet-updated', handleWalletUpdate as EventListener)
    }
  }, [refetch, refetchTransactions])

  const handleRefresh = async (event: CustomEvent<RefresherEventDetail>) => {
    await refetch()
    await refetchTransactions()
    event.detail.complete()
  }

  if (isLoading) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonTitle>Mi Billetera</IonTitle>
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
          <IonTitle>Mi Billetera</IonTitle>
          <IonButton slot="end" fill="clear" onClick={() => refetch()}>
            <IonIcon icon={refreshOutline} />
          </IonButton>
          <IonButton slot="end" fill="clear" color="medium" onClick={logout}>
            <IonIcon icon={logOutOutline} />
          </IonButton>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonRefresher slot="fixed" onIonRefresh={handleRefresh}>
          <IonRefresherContent></IonRefresherContent>
        </IonRefresher>

        {/* Saldo actual */}
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>
              <IonIcon icon={walletOutline} className="mr-2" />
              Saldo Actual
            </IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <div className="text-center">
              <h1 className="text-5xl font-bold text-blue-600 mb-2">
                {wallet?.balance?.toLocaleString() || '0'}
              </h1>
              <p className="text-gray-600 text-lg">puntos disponibles</p>
            </div>
          </IonCardContent>
        </IonCard>

        {/* Resumen */}
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Resumen</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <IonGrid>
              <IonRow>
                <IonCol size="6">
                  <div className="text-center p-4 bg-green-50 rounded-lg">
                    <IonIcon icon={arrowDownOutline} className="text-green-600 text-2xl mb-2" />
                    <h3 className="text-xl font-bold text-green-600">
                      {wallet?.total_earned?.toLocaleString() || '0'}
                    </h3>
                    <p className="text-sm text-gray-600">Puntos Ganados</p>
                  </div>
                </IonCol>
                <IonCol size="6">
                  <div className="text-center p-4 bg-red-50 rounded-lg">
                    <IonIcon icon={arrowUpOutline} className="text-red-600 text-2xl mb-2" />
                    <h3 className="text-xl font-bold text-red-600">
                      {wallet?.total_redeemed?.toLocaleString() || '0'}
                    </h3>
                    <p className="text-sm text-gray-600">Puntos Redimidos</p>
                  </div>
                </IonCol>
              </IonRow>
            </IonGrid>
          </IonCardContent>
        </IonCard>

        {/* Acciones rápidas */}
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Acciones</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <IonButton expand="block" onClick={() => navigate('/qr-scanner')}>
              <IonIcon icon={arrowDownOutline} slot="start" />
              Escanear Código QR
            </IonButton>
            <IonButton expand="block" fill="outline" onClick={() => navigate('/products')} className="ion-margin-top">
              <IonIcon icon={walletOutline} slot="start" />
              Ver Productos para Redimir
            </IonButton>
          </IonCardContent>
        </IonCard>

        {/* Historial de transacciones */}
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Historial Reciente</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            {transactionsLoading ? (
              <div className="flex justify-center py-4">
                <IonSpinner />
              </div>
            ) : transactions && transactions.length > 0 ? (
              <div className="space-y-3">
                {transactions.map((transaction: any) => (
                  <div
                    key={transaction.id}
                    className={`flex justify-between items-center p-3 rounded-lg ${
                      transaction.amount > 0 ? 'bg-green-50' : 'bg-red-50'
                    }`}
                  >
                    <div className="flex items-center">
                      <IonIcon
                        icon={transaction.amount > 0 ? arrowDownOutline : arrowUpOutline}
                        className={`mr-3 ${transaction.amount > 0 ? 'text-green-600' : 'text-red-600'}`}
                      />
                      <div>
                        <p className="font-semibold">{transaction.description || 'Transacción'}</p>
                        <p className="text-xs text-gray-500">
                          {new Date(transaction.created_at).toLocaleString()}
                        </p>
                      </div>
                    </div>
                    <div className={`text-lg font-bold ${transaction.amount > 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {transaction.amount > 0 ? '+' : ''}
                      {transaction.amount.toLocaleString()}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-center text-gray-500 py-4">No hay transacciones recientes</p>
            )}
          </IonCardContent>
        </IonCard>
      </IonContent>
    </IonPage>
  )
}

export default Wallet
