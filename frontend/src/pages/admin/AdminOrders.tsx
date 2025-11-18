import React, { useState, useEffect } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonBadge, IonGrid, IonRow, IonCol, IonSpinner,
  IonBackButton, IonButtons, IonSelect, IonSelectOption, IonIcon
} from '@ionic/react'
import { arrowBackOutline, checkmarkCircleOutline } from 'ionicons/icons'
import toast from 'react-hot-toast'
import { apiService } from '../../services/api'

interface Order {
  id: string
  user_id: string
  total_price: number
  total_points: number
  status: 'pending' | 'confirmed' | 'processing' | 'shipped' | 'delivered' | 'cancelled'
  shipping_address?: string
  notes?: string
  created_at: string
  items: Array<{
    id: string
    product_id: string
    quantity: number
    unit_price: number
    total_price: number
    product: {
      title: string
    }
  }>
}

const AdminOrders: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [statusFilter, setStatusFilter] = useState<string>('')

  useEffect(() => {
    loadOrders()
  }, [statusFilter])

  const loadOrders = async () => {
    setIsLoading(true)
    try {
      const data = await apiService.getAllOrders(0, 100, statusFilter || undefined)
      setOrders(data)
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error cargando pedidos')
    } finally {
      setIsLoading(false)
    }
  }

  const handleStatusChange = async (orderId: string, newStatus: string) => {
    try {
      await apiService.updateOrderStatus(orderId, newStatus)
      toast.success('Estado del pedido actualizado')
      loadOrders()
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error actualizando estado')
    }
  }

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

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonButtons slot="start">
            <IonBackButton defaultHref="/admin" />
          </IonButtons>
          <IonTitle>Gestión de Pedidos</IonTitle>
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
              <IonSelectOption value="">Todos</IonSelectOption>
              <IonSelectOption value="pending">Pendiente</IonSelectOption>
              <IonSelectOption value="confirmed">Confirmado</IonSelectOption>
              <IonSelectOption value="processing">En Proceso</IonSelectOption>
              <IonSelectOption value="shipped">Enviado</IonSelectOption>
              <IonSelectOption value="delivered">Entregado</IonSelectOption>
              <IonSelectOption value="cancelled">Cancelado</IonSelectOption>
            </IonSelect>
          </IonCardContent>
        </IonCard>

        {isLoading ? (
          <div className="flex justify-center items-center h-full">
            <IonSpinner />
          </div>
        ) : orders.length === 0 ? (
          <IonCard>
            <IonCardContent>
              <p className="text-center text-gray-500">No hay pedidos</p>
            </IonCardContent>
          </IonCard>
        ) : (
          <IonGrid>
            <IonRow>
              {orders.map((order) => (
                <IonCol size="12" key={order.id}>
                  <IonCard>
                    <IonCardHeader>
                      <div className="flex justify-between items-start">
                        <div>
                          <IonCardTitle>Pedido #{order.id.slice(0, 8)}</IonCardTitle>
                          <IonBadge color={getStatusColor(order.status)}>
                            {getStatusLabel(order.status)}
                          </IonBadge>
                        </div>
                        <div className="text-right">
                          <p className="text-lg font-bold">${order.total_price.toLocaleString()}</p>
                          {order.total_points > 0 && (
                            <p className="text-sm text-gray-600">{order.total_points} puntos</p>
                          )}
                        </div>
                      </div>
                    </IonCardHeader>
                    <IonCardContent>
                      <div className="mb-3">
                        <strong>Productos:</strong>
                        <ul className="list-disc list-inside mt-1">
                          {order.items.map((item) => (
                            <li key={item.id}>
                              {item.product.title} x{item.quantity} - ${item.total_price.toLocaleString()}
                            </li>
                          ))}
                        </ul>
                      </div>
                      {order.shipping_address && (
                        <p className="mb-2">
                          <strong>Dirección:</strong> {order.shipping_address}
                        </p>
                      )}
                      {order.notes && (
                        <p className="mb-2 text-gray-600">
                          <strong>Notas:</strong> {order.notes}
                        </p>
                      )}
                      <p className="text-xs text-gray-500 mb-3">
                        Creado: {new Date(order.created_at).toLocaleDateString()}
                      </p>
                      
                      {/* Botón destacado para marcar como entregado si está pendiente */}
                      {order.status === 'pending' && (
                        <IonButton
                          expand="block"
                          color="success"
                          onClick={() => handleStatusChange(order.id, 'delivered')}
                          className="ion-margin-bottom"
                        >
                          <IonIcon icon={checkmarkCircleOutline} slot="start" />
                          Marcar como Entregado
                        </IonButton>
                      )}
                      
                      {/* Selector de estado para otros cambios */}
                      <IonSelect
                        value={order.status}
                        placeholder="Cambiar estado"
                        onIonChange={(e) => handleStatusChange(order.id, e.detail.value)}
                      >
                        <IonSelectOption value="pending">Pendiente</IonSelectOption>
                        <IonSelectOption value="confirmed">Confirmado</IonSelectOption>
                        <IonSelectOption value="processing">En Proceso</IonSelectOption>
                        <IonSelectOption value="shipped">Enviado</IonSelectOption>
                        <IonSelectOption value="delivered">Entregado</IonSelectOption>
                        <IonSelectOption value="cancelled">Cancelado</IonSelectOption>
                      </IonSelect>
                    </IonCardContent>
                  </IonCard>
                </IonCol>
              ))}
            </IonRow>
          </IonGrid>
        )}
      </IonContent>
    </IonPage>
  )
}

export default AdminOrders
