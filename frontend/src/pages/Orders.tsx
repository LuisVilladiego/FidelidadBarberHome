import React from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonIcon, IonSpinner, IonBadge, IonBackButton, IonButtons
} from '@ionic/react'
import { listOutline, logOutOutline, receiptOutline } from 'ionicons/icons'
import { useNavigate } from 'react-router-dom'
import { useOrders, useAuth } from '../hooks/useAuth'

const Orders: React.FC = () => {
  const navigate = useNavigate()
  const { data: orders, isLoading } = useOrders(0, 100)
  const { logout } = useAuth()

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending':
        return 'warning'
      case 'confirmed':
      case 'processing':
        return 'primary'
      case 'shipped':
        return 'tertiary'
      case 'delivered':
        return 'success'
      case 'cancelled':
        return 'danger'
      default:
        return 'medium'
    }
  }

  const getStatusLabel = (status: string) => {
    const labels: Record<string, string> = {
      pending: 'Pendiente',
      confirmed: 'Confirmado',
      processing: 'En Proceso',
      shipped: 'Enviado',
      delivered: 'Entregado',
      cancelled: 'Cancelado'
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
            <IonTitle>Mis Pedidos</IonTitle>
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
          <IonTitle>Mis Pedidos</IonTitle>
          <IonButton slot="end" fill="clear" color="medium" onClick={logout}>
            <IonIcon icon={logOutOutline} slot="icon-only" />
          </IonButton>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        {orders && orders.length > 0 ? (
          <div className="space-y-4">
            {orders.map((order: any) => (
              <IonCard key={order.id}>
                <IonCardHeader>
                  <div className="flex justify-between items-start">
                    <div>
                      <IonCardTitle>Pedido #{order.id.slice(0, 8)}</IonCardTitle>
                      <p className="text-sm text-gray-500 mt-1">
                        {new Date(order.created_at).toLocaleString()}
                      </p>
                    </div>
                    <IonBadge color={getStatusColor(order.status)}>
                      {getStatusLabel(order.status)}
                    </IonBadge>
                  </div>
                </IonCardHeader>
                <IonCardContent>
                  <div className="space-y-2">
                    {order.total_price > 0 && (
                      <p className="text-sm">
                        <strong>Precio:</strong> ${order.total_price.toLocaleString()}
                      </p>
                    )}
                    {order.total_points > 0 && (
                      <p className="text-sm">
                        <strong>Puntos:</strong> {order.total_points.toLocaleString()} pts
                      </p>
                    )}
                    {order.shipping_address && (
                      <p className="text-sm">
                        <strong>Dirección:</strong> {order.shipping_address}
                      </p>
                    )}
                    {order.notes && (
                      <p className="text-sm">
                        <strong>Notas:</strong> {order.notes}
                      </p>
                    )}
                  </div>
                  <div className="mt-4">
                    <IonButton
                      expand="block"
                      fill="outline"
                      onClick={() => navigate(`/invoice/${order.id}`)}
                    >
                      <IonIcon icon={receiptOutline} slot="start" />
                      Ver Factura
                    </IonButton>
                  </div>
                </IonCardContent>
              </IonCard>
            ))}
          </div>
        ) : (
          <IonCard>
            <IonCardContent>
              <div className="text-center py-8">
                <IonIcon icon={listOutline} size="large" className="text-gray-400 mb-4" />
                <p className="text-gray-500">No tienes pedidos aún</p>
                <IonButton
                  expand="block"
                  className="ion-margin-top"
                  onClick={() => navigate('/products')}
                >
                  Ver Productos
                </IonButton>
              </div>
            </IonCardContent>
          </IonCard>
        )}
      </IonContent>
    </IonPage>
  )
}

export default Orders
