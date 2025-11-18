import React, { useState, useEffect } from 'react'
import {
  IonContent, IonPage, IonHeader, IonToolbar, IonTitle,
  IonCard, IonCardHeader, IonCardTitle, IonCardContent,
  IonButton, IonIcon, IonModal, IonInput, IonItem, IonLabel,
  IonTextarea, IonGrid, IonRow, IonCol, IonSpinner, IonBadge,
  IonButtons, IonSelect, IonSelectOption, IonBackButton
} from '@ionic/react'
import { addOutline, createOutline, trashOutline, closeOutline, arrowBackOutline } from 'ionicons/icons'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import apiService from '../../services/api'

interface Product {
  id: string
  title: string
  description?: string
  price: number
  price_points: number
  stock: number
  category?: string
  images?: string[]
  is_active: boolean
  created_at: string
}

const AdminProducts: React.FC = () => {
  const navigate = useNavigate()
  const [products, setProducts] = useState<Product[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [showModal, setShowModal] = useState(false)
  const [editingProduct, setEditingProduct] = useState<Product | null>(null)
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    price: '',
    price_points: '',
    stock: '',
    category: '',
    images: ''
  })

  useEffect(() => {
    loadProducts()
  }, [])

  const loadProducts = async () => {
    setIsLoading(true)
    try {
      const data = await apiService.getProducts(0, 100)
      setProducts(data)
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error cargando productos')
    } finally {
      setIsLoading(false)
    }
  }

  const handleCreate = () => {
    setEditingProduct(null)
    setFormData({
      title: '',
      description: '',
      price: '',
      price_points: '',
      stock: '',
      category: '',
      images: ''
    })
    setShowModal(true)
  }

  const handleEdit = (product: Product) => {
    setEditingProduct(product)
    setFormData({
      title: product.title,
      description: product.description || '',
      price: product.price.toString(),
      price_points: product.price_points.toString(),
      stock: product.stock.toString(),
      category: product.category || '',
      images: product.images?.join(',') || ''
    })
    setShowModal(true)
  }

  const handleDelete = async (id: string) => {
    if (!window.confirm('¿Estás seguro de eliminar este producto?')) return

    try {
      await apiService.deleteProduct(id)
      toast.success('Producto eliminado correctamente')
      loadProducts()
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error eliminando producto')
    }
  }

  const handleSubmit = async () => {
    if (!formData.title || !formData.price || !formData.price_points || !formData.stock) {
      toast.error('Por favor completa todos los campos requeridos')
      return
    }

    try {
      const productData = {
        title: formData.title,
        description: formData.description || undefined,
        price: parseFloat(formData.price),
        price_points: parseFloat(formData.price_points),
        stock: parseInt(formData.stock),
        category: formData.category || undefined,
        images: formData.images ? formData.images.split(',').map(img => img.trim()) : undefined
      }

      if (editingProduct) {
        await apiService.updateProduct(editingProduct.id, productData)
        toast.success('Producto actualizado correctamente')
      } else {
        await apiService.createProduct(productData)
        toast.success('Producto creado correctamente')
      }

      setShowModal(false)
      loadProducts()
    } catch (error: any) {
      toast.error(error.response?.data?.message || 'Error guardando producto')
    }
  }

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonButtons slot="start">
            <IonBackButton defaultHref="/admin" />
          </IonButtons>
          <IonTitle>Gestión de Productos</IonTitle>
          <IonButton slot="end" onClick={handleCreate}>
            <IonIcon icon={addOutline} slot="start" />
            Nuevo Producto
          </IonButton>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        {isLoading ? (
          <div className="flex justify-center items-center h-full">
            <IonSpinner />
          </div>
        ) : products.length === 0 ? (
          <IonCard>
            <IonCardContent>
              <p className="text-center text-gray-500">No hay productos registrados</p>
              <IonButton expand="block" className="ion-margin-top" onClick={handleCreate}>
                <IonIcon icon={addOutline} slot="start" />
                Crear Primer Producto
              </IonButton>
            </IonCardContent>
          </IonCard>
        ) : (
          <IonGrid>
            <IonRow>
              {products.map((product) => (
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
                        <div className="flex-1">
                          <IonCardTitle>{product.title}</IonCardTitle>
                          {product.category && (
                            <IonBadge color="tertiary" className="mt-1">{product.category}</IonBadge>
                          )}
                        </div>
                        <div className="flex gap-1">
                          <IonButton
                            fill="clear"
                            size="small"
                            onClick={() => handleEdit(product)}
                          >
                            <IonIcon icon={createOutline} />
                          </IonButton>
                          <IonButton
                            fill="clear"
                            color="danger"
                            size="small"
                            onClick={() => handleDelete(product.id)}
                          >
                            <IonIcon icon={trashOutline} />
                          </IonButton>
                        </div>
                      </div>
                    </IonCardHeader>
                    <IonCardContent>
                      {product.description && <p className="mb-2 text-sm text-gray-600">{product.description}</p>}
                      <div className="flex justify-between items-center mb-2">
                        <div>
                          <p className="text-lg font-bold text-blue-600">${product.price.toLocaleString()}</p>
                          <p className="text-sm text-gray-600">{product.price_points.toLocaleString()} puntos</p>
                        </div>
                        <IonBadge color={product.stock > 0 ? 'success' : 'danger'}>
                          Stock: {product.stock}
                        </IonBadge>
                      </div>
                      {product.images && product.images.length > 1 && (
                        <div className="flex gap-1 mt-2 mb-2">
                          {product.images.slice(1, 4).map((img, idx) => (
                            <img
                              key={idx}
                              src={img}
                              alt={`${product.title} ${idx + 2}`}
                              className="w-12 h-12 object-cover rounded border border-gray-200"
                              onError={(e) => {
                                const target = e.target as HTMLImageElement
                                target.style.display = 'none'
                              }}
                            />
                          ))}
                          {product.images.length > 4 && (
                            <div className="w-12 h-12 bg-gray-200 rounded border border-gray-200 flex items-center justify-center text-xs text-gray-500">
                              +{product.images.length - 4}
                            </div>
                          )}
                        </div>
                      )}
                      <p className="text-xs text-gray-500 mt-2">
                        Creado: {new Date(product.created_at).toLocaleDateString()}
                      </p>
                    </IonCardContent>
                  </IonCard>
                </IonCol>
              ))}
            </IonRow>
          </IonGrid>
        )}

        {/* Modal para crear/editar producto */}
        <IonModal isOpen={showModal}>
          <IonHeader>
            <IonToolbar>
              <IonTitle>{editingProduct ? 'Editar Producto' : 'Nuevo Producto'}</IonTitle>
              <IonButton slot="end" fill="clear" onClick={() => setShowModal(false)}>
                <IonIcon icon={closeOutline} />
              </IonButton>
            </IonToolbar>
          </IonHeader>
          <IonContent className="ion-padding">
            <IonCard>
              <IonCardContent>
                <IonItem>
                  <IonLabel position="stacked">Título *</IonLabel>
                  <IonInput
                    value={formData.title}
                    onIonInput={(e) => setFormData({ ...formData, title: e.detail.value! })}
                    placeholder="Nombre del producto"
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Descripción</IonLabel>
                  <IonTextarea
                    value={formData.description}
                    onIonInput={(e) => setFormData({ ...formData, description: e.detail.value! })}
                    placeholder="Descripción del producto"
                    rows={3}
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Precio ($) *</IonLabel>
                  <IonInput
                    type="number"
                    value={formData.price}
                    onIonInput={(e) => setFormData({ ...formData, price: e.detail.value! })}
                    placeholder="0.00"
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Precio en Puntos *</IonLabel>
                  <IonInput
                    type="number"
                    value={formData.price_points}
                    onIonInput={(e) => setFormData({ ...formData, price_points: e.detail.value! })}
                    placeholder="0"
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Stock *</IonLabel>
                  <IonInput
                    type="number"
                    value={formData.stock}
                    onIonInput={(e) => setFormData({ ...formData, stock: e.detail.value! })}
                    placeholder="0"
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">Categoría</IonLabel>
                  <IonInput
                    value={formData.category}
                    onIonInput={(e) => setFormData({ ...formData, category: e.detail.value! })}
                    placeholder="Categoría"
                  />
                </IonItem>
                <IonItem>
                  <IonLabel position="stacked">URLs de Imágenes (separadas por coma)</IonLabel>
                  <IonTextarea
                    value={formData.images}
                    onIonInput={(e) => setFormData({ ...formData, images: e.detail.value! })}
                    placeholder="https://ejemplo.com/imagen1.jpg, https://ejemplo.com/imagen2.jpg"
                    rows={2}
                  />
                </IonItem>
                <IonButton expand="block" className="ion-margin-top" onClick={handleSubmit}>
                  {editingProduct ? 'Actualizar Producto' : 'Crear Producto'}
                </IonButton>
              </IonCardContent>
            </IonCard>
          </IonContent>
        </IonModal>
      </IonContent>
    </IonPage>
  )
}

export default AdminProducts
