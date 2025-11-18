import React, { useState, useEffect } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonIcon, IonSpinner, IonGrid, IonRow, IonCol,
  IonBadge, IonBackButton, IonButtons, IonModal, IonText
} from '@ionic/react'
import { storefrontOutline, cartOutline, walletOutline, logOutOutline, checkmarkCircleOutline, receiptOutline, printOutline, closeOutline } from 'ionicons/icons'
import { useNavigate } from 'react-router-dom'
import { useProducts, useWallet, useCreateOrder, useAuth } from '../hooks/useAuth'
import toast from 'react-hot-toast'

const Products: React.FC = () => {
  const navigate = useNavigate()
  const { data: products, isLoading } = useProducts(0, 100)
  const { data: wallet } = useWallet()
  const { mutate: createOrder, isPending: isCreatingOrder } = useCreateOrder()
  const { logout } = useAuth()
  const [showSuccessModal, setShowSuccessModal] = useState(false)
  const [orderDetails, setOrderDetails] = useState<any>(null)
  const [lastInvoiceId, setLastInvoiceId] = useState<string | null>(null)

  // Verificar si hay una factura reciente vista
  useEffect(() => {
    const savedInvoiceId = localStorage.getItem('lastViewedInvoiceId')
    if (savedInvoiceId) {
      setLastInvoiceId(savedInvoiceId)
    }
  }, [])

  // Escuchar evento de pedido creado
  useEffect(() => {
    const handleOrderCreated = (event: CustomEvent) => {
      console.log('Evento order-created recibido:', event.detail)
      setOrderDetails(event.detail)
      setShowSuccessModal(true)
      console.log('Modal de éxito debería mostrarse ahora')
    }

    window.addEventListener('order-created', handleOrderCreated as EventListener)
    console.log('Listener de order-created registrado')
    return () => {
      window.removeEventListener('order-created', handleOrderCreated as EventListener)
    }
  }, [])

  const handlePurchase = (product: any) => {
    if (!wallet || wallet.balance < product.price_points) {
      toast.error('No tienes suficientes puntos para redimir este producto')
      return
    }

    if (product.stock <= 0) {
      toast.error('Este producto no está disponible en este momento')
      return
    }

    createOrder({
      items: [{ product_id: product.id, quantity: 1 }]
    })
  }

  const handleCloseModal = () => {
    setShowSuccessModal(false)
    setOrderDetails(null)
  }

  const handleViewOrder = () => {
    setShowSuccessModal(false)
    navigate('/orders')
  }

  if (isLoading) {
    return (
      <IonPage>
        <IonHeader>
          <IonToolbar>
            <IonButtons slot="start">
              <IonBackButton defaultHref="/dashboard" />
            </IonButtons>
            <IonTitle>Productos</IonTitle>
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
          <IonTitle>Productos</IonTitle>
          {lastInvoiceId && (
            <IonButton slot="end" fill="clear" onClick={() => {
              navigate(`/invoice/${lastInvoiceId}`)
              localStorage.removeItem('lastViewedInvoiceId')
            }}>
              <IonIcon icon={receiptOutline} slot="icon-only" />
            </IonButton>
          )}
          <IonButton slot="end" fill="clear" onClick={() => navigate('/wallet')}>
            <IonIcon icon={walletOutline} className="mr-1" />
            {wallet?.balance || 0} pts
          </IonButton>
          <IonButton slot="end" fill="clear" color="medium" onClick={logout}>
            <IonIcon icon={logOutOutline} slot="icon-only" />
          </IonButton>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        {products && products.length > 0 ? (
          <IonGrid>
            <IonRow>
              {products.map((product: any) => (
                <IonCol size="12" sizeMd="6" key={product.id}>
                  <IonCard>
                    <IonCardContent>
                      <div className="flex flex-col items-center">
                        {/* Imagen del producto en círculo */}
                        {product.images && product.images.length > 0 && product.images[0] ? (
                          <div className="w-48 h-48 rounded-full overflow-hidden bg-gray-100 flex items-center justify-center mb-4 border-4 border-gray-200 shadow-lg">
                            <img
                              src={product.images[0]}
                              alt={product.title}
                              className="w-full h-full object-cover"
                              onError={(e) => {
                                // Si la imagen falla, mostrar un placeholder de forma segura
                                const target = e.target as HTMLImageElement
                                target.style.display = 'none'
                                if (target.parentElement) {
                                  // Usar React en lugar de innerHTML para prevenir XSS
                                  const placeholder = document.createElement('div')
                                  placeholder.className = 'w-full h-full flex items-center justify-center text-gray-400 text-sm'
                                  const span = document.createElement('span')
                                  span.textContent = 'Sin imagen'
                                  placeholder.appendChild(span)
                                  target.parentElement.appendChild(placeholder)
                                }
                              }}
                            />
                          </div>
                        ) : (
                          <div className="w-48 h-48 rounded-full bg-gray-100 flex items-center justify-center mb-4 border-4 border-gray-200 shadow-lg">
                            <span className="text-gray-400 text-sm text-center px-2">Sin imagen</span>
                          </div>
                        )}
                      </div>
                    </IonCardContent>
                    <IonCardHeader>
                      <div className="flex justify-between items-start">
                        <IonCardTitle>{product.title}</IonCardTitle>
                        {product.stock > 0 && (
                          <IonBadge color="success">{product.stock} disponibles</IonBadge>
                        )}
                      </div>
                    </IonCardHeader>
                    <IonCardContent>
                      <p className="mb-3 text-gray-600">{product.description}</p>
                      <div className="flex justify-between items-center mb-3">
                        <div>
                          <p className="text-lg font-bold text-blue-600">
                            {product.price_points} puntos
                          </p>
                          {product.price > 0 && (
                            <p className="text-sm text-gray-500">
                              o ${product.price.toLocaleString()}
                            </p>
                          )}
                        </div>
                      </div>
                      <IonButton
                        expand="block"
                        onClick={() => handlePurchase(product)}
                        disabled={!product.stock || product.stock === 0 || isCreatingOrder}
                      >
                        <IonIcon icon={cartOutline} slot="start" />
                        {product.stock === 0 ? 'Sin stock' : 'Redimir con Puntos'}
                      </IonButton>
                    </IonCardContent>
                  </IonCard>
                </IonCol>
              ))}
            </IonRow>
          </IonGrid>
        ) : (
          <IonCard>
            <IonCardContent>
              <p className="text-center text-gray-500">No hay productos disponibles</p>
            </IonCardContent>
          </IonCard>
        )}

        {/* Modal de confirmación de pedido exitoso */}
        <IonModal isOpen={showSuccessModal} onDidDismiss={handleCloseModal}>
          <IonHeader>
            <IonToolbar>
              <IonTitle>Confirmación de Pedido</IonTitle>
              <IonButtons slot="end">
                <IonButton onClick={handleCloseModal}>
                  <IonIcon icon={closeOutline} slot="icon-only" />
                </IonButton>
              </IonButtons>
            </IonToolbar>
          </IonHeader>
          <IonContent className="ion-padding" scrollY={true}>
            <div className="flex flex-col items-center py-4">
              <IonCard className="w-full max-w-md">
                <IonCardContent className="ion-text-center ion-padding">
                  {/* Icono de éxito */}
                  <div className="mb-4">
                    <IonIcon 
                      icon={checkmarkCircleOutline} 
                      style={{ fontSize: '80px', color: '#28a745' }} 
                    />
                  </div>
                  
                  {/* Título */}
                  <h2 className="text-2xl font-bold text-gray-800 mb-2">
                    ¡Pedido Creado Exitosamente!
                  </h2>
                  
                  {/* Detalles del pedido */}
                  {orderDetails && (
                    <div className="space-y-3 mt-4 text-left">
                      <div className="bg-gray-50 p-3 rounded-lg">
                        <p className="text-sm text-gray-600 mb-1">
                          <strong>Número de Pedido:</strong>
                        </p>
                        <p className="text-lg font-semibold text-blue-600">
                          #{orderDetails.order?.id?.slice(0, 8).toUpperCase() || 'N/A'}
                        </p>
                      </div>
                      
                      <div className="bg-gray-50 p-3 rounded-lg">
                        <p className="text-sm text-gray-600 mb-1">
                          <strong>Puntos Redimidos:</strong>
                        </p>
                        <p className="text-lg font-semibold text-orange-600">
                          {orderDetails.pointsRedeemed?.toLocaleString() || 0} puntos
                        </p>
                      </div>
                      
                      <div className="bg-green-50 p-3 rounded-lg border border-green-200">
                        <p className="text-sm text-gray-600 mb-1">
                          <strong>Nuevo Saldo:</strong>
                        </p>
                        <p className="text-xl font-bold text-green-600">
                          {orderDetails.newBalance?.toLocaleString() || 0} puntos
                        </p>
                      </div>
                      
                      <div className="mt-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
                        <IonIcon icon={receiptOutline} className="text-blue-600 mr-2" />
                        <IonText color="primary" className="text-sm">
                          Recibirás un SMS de confirmación en tu teléfono
                        </IonText>
                      </div>
                    </div>
                  )}
                  
                  {/* Botones de acción */}
                  <div className="mt-6 space-y-3">
                    <IonButton 
                      expand="block" 
                      onClick={() => {
                        if (orderDetails?.order?.id) {
                          navigate(`/invoice/${orderDetails.order.id}`)
                        }
                        setShowSuccessModal(false)
                      }}
                      className="ion-margin-bottom"
                    >
                      <IonIcon icon={printOutline} slot="start" />
                      Ver Factura
                    </IonButton>
                    
                    <IonButton 
                      expand="block" 
                      fill="outline"
                      onClick={handleViewOrder}
                    >
                      <IonIcon icon={receiptOutline} slot="start" />
                      Ver Mis Pedidos
                    </IonButton>
                    
                    <IonButton 
                      expand="block" 
                      fill="outline" 
                      onClick={handleCloseModal}
                    >
                      Continuar Comprando
                    </IonButton>
                  </div>
                </IonCardContent>
              </IonCard>
            </div>
          </IonContent>
        </IonModal>
      </IonContent>
    </IonPage>
  )
}

export default Products
