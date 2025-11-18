import React, { useEffect, useState } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonButton, IonIcon, IonBackButton, IonButtons, IonSpinner
} from '@ionic/react'
import { printOutline, downloadOutline, arrowBackOutline, storefrontOutline } from 'ionicons/icons'
import { useParams, useNavigate } from 'react-router-dom'
import { useCurrentUser } from '../hooks/useAuth'
import { apiService } from '../services/api'
import Logo from '../components/Logo'
import './Invoice.css'

const Invoice: React.FC = () => {
  const { orderId } = useParams<{ orderId: string }>()
  const navigate = useNavigate()
  const { data: user } = useCurrentUser()
  const [order, setOrder] = useState<any>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const fetchOrder = async () => {
      if (!orderId) return
      try {
        const orderData = await apiService.getOrder(orderId)
        setOrder(orderData)
      } catch (error) {
        console.error('Error cargando pedido:', error)
      } finally {
        setIsLoading(false)
      }
    }
    fetchOrder()
  }, [orderId])

  const handlePrint = () => {
    window.print()
  }

  const handleDownload = () => {
    window.print()
  }

  if (isLoading) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonButtons slot="start">
              <IonBackButton defaultHref="/orders" />
            </IonButtons>
            <IonTitle>Factura</IonTitle>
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

  if (!order) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonButtons slot="start">
              <IonBackButton defaultHref="/orders" />
            </IonButtons>
            <IonTitle>Factura</IonTitle>
          </IonToolbar>
        </IonHeader>
        <IonContent className="ion-padding">
          <div className="text-center">
            <p>Pedido no encontrado</p>
          </div>
        </IonContent>
      </IonPage>
    )
  }

  const orderDate = new Date(order.created_at)
  const formattedDate = orderDate.toLocaleDateString('es-CO', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })

  const orderIdShort = order.id ? order.id.slice(0, 8).toUpperCase() : 'N/A'

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonButtons slot="start">
            <IonButton onClick={() => navigate('/orders')}>
              <IonIcon icon={arrowBackOutline} slot="icon-only" />
            </IonButton>
          </IonButtons>
          <IonTitle>Factura</IonTitle>
          <IonButtons slot="end">
            <IonButton onClick={handlePrint}>
              <IonIcon icon={printOutline} slot="icon-only" />
            </IonButton>
          </IonButtons>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <div className="invoice-container">
          {/* Encabezado de la factura */}
          <div className="invoice-header">
            <div className="invoice-company">
              <div className="invoice-logo">
                <Logo size="xlarge" />
              </div>
              <p className="company-info">Sistema de Fidelización y Marketplace</p>
              <p className="company-info">Factura de Canje de Puntos</p>
            </div>
            <div className="invoice-number">
              <h2>FACTURA</h2>
              <p className="invoice-id">#{orderIdShort}</p>
              <p className="invoice-date">{formattedDate}</p>
            </div>
          </div>

          {/* Información del cliente */}
          <div className="invoice-section">
            <h3 className="section-title">Información del Cliente</h3>
            <div className="info-grid">
              <div>
                <p><strong>Nombre:</strong> {user?.first_name} {user?.last_name}</p>
                <p><strong>Email:</strong> {user?.email}</p>
                <p><strong>Teléfono:</strong> {user?.phone}</p>
              </div>
              <div>
                <p><strong>Número de Pedido:</strong> {orderIdShort}</p>
                <p><strong>Fecha:</strong> {formattedDate}</p>
                <p><strong>Estado:</strong> <span className={`status-${order.status}`}>{getStatusLabel(order.status)}</span></p>
              </div>
            </div>
          </div>

          {/* Productos */}
          <div className="invoice-section">
            <h3 className="section-title">Productos Canjeados</h3>
            <table className="invoice-table">
              <thead>
                <tr>
                  <th>Producto</th>
                  <th>Cantidad</th>
                  <th>Puntos Unitarios</th>
                  <th>Total Puntos</th>
                </tr>
              </thead>
              <tbody>
                {order.items && order.items.length > 0 ? (
                  order.items.map((item: any, index: number) => (
                    <tr key={item.id || index}>
                      <td>{item.product?.title || 'Producto'}</td>
                      <td className="text-center">{item.quantity}</td>
                      <td className="text-right">{item.unit_points?.toLocaleString() || 0} pts</td>
                      <td className="text-right">{item.total_points?.toLocaleString() || 0} pts</td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={4} className="text-center">No hay productos en este pedido</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Resumen */}
          <div className="invoice-summary">
            <div className="summary-row">
              <span>Subtotal (Puntos):</span>
              <span>{order.total_points?.toLocaleString() || 0} puntos</span>
            </div>
            {order.total_price > 0 && (
              <div className="summary-row">
                <span>Subtotal (Dinero):</span>
                <span>${order.total_price?.toLocaleString() || 0}</span>
              </div>
            )}
            <div className="summary-row total">
              <span><strong>Total Canjeado:</strong></span>
              <span><strong>{order.total_points?.toLocaleString() || 0} puntos</strong></span>
            </div>
          </div>

          {/* Información adicional */}
          {order.shipping_address && (
            <div className="invoice-section">
              <h3 className="section-title">Dirección de Entrega</h3>
              <p>{order.shipping_address}</p>
            </div>
          )}

          {order.notes && (
            <div className="invoice-section">
              <h3 className="section-title">Notas</h3>
              <p>{order.notes}</p>
            </div>
          )}

          {/* Pie de página */}
          <div className="invoice-footer">
            <div className="footer-notice">
              <p><strong>IMPORTANTE:</strong></p>
              <p>Esta factura es tu comprobante de canje de puntos. Preséntala al administrador para validar y recibir tu producto.</p>
              <p>Conserva esta factura hasta que recibas tu producto.</p>
            </div>
            <div className="footer-info">
              <p>Factura generada el {formattedDate}</p>
              <div className="footer-logo">
                <Logo size="medium" />
              </div>
            </div>
          </div>

          {/* Botones de acción (no se imprimen) */}
          <div className="invoice-actions no-print">
            <IonButton expand="block" onClick={handlePrint}>
              <IonIcon icon={printOutline} slot="start" />
              Imprimir Factura
            </IonButton>
            <IonButton expand="block" fill="outline" onClick={() => navigate('/orders')}>
              Ver Mis Pedidos
            </IonButton>
            <IonButton expand="block" fill="outline" onClick={() => {
              // Guardar el orderId en localStorage para poder volver a esta factura desde Products
              if (orderId) {
                localStorage.setItem('lastViewedInvoiceId', orderId)
              }
              navigate('/products')
            }}>
              <IonIcon icon={storefrontOutline} slot="start" />
              Continuar Comprando
            </IonButton>
          </div>
        </div>
      </IonContent>
    </IonPage>
  )

  function getStatusLabel(status: string): string {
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
}

export default Invoice

