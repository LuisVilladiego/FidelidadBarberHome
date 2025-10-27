import React from 'react'
import { IonApp, IonRouterOutlet, IonSplitPane, setupIonicReact } from '@ionic/react'
import { IonReactRouter } from '@ionic/react-router'
import { Route, Redirect } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from 'react-query'
import { ReactQueryDevtools } from 'react-query/devtools'

// Páginas
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import QRScanner from './pages/QRScanner'
import Wallet from './pages/Wallet'
import Products from './pages/Products'
import ProductDetail from './pages/ProductDetail'
import Cart from './pages/Cart'
import Orders from './pages/Orders'
import Profile from './pages/Profile'
import PQRS from './pages/PQRS'
import AdminDashboard from './pages/admin/AdminDashboard'
import AdminProducts from './pages/admin/AdminProducts'
import AdminUsers from './pages/admin/AdminUsers'
import AdminQR from './pages/admin/AdminQR'
import AdminOrders from './pages/admin/AdminOrders'
import AdminPQRS from './pages/admin/AdminPQRS'

// Componentes
import Menu from './components/Menu'
import LoadingSpinner from './components/LoadingSpinner'
import ErrorBoundary from './components/ErrorBoundary'

// Hooks
import { useAuth } from './hooks/useAuth'

// Configuración
setupIonicReact({
  mode: 'ios',
  rippleEffect: true,
  animated: true
})

const App: React.FC = () => {
  const { isAuthenticated, isLoading, user } = useAuth()

  if (isLoading) {
    return <LoadingSpinner />
  }

  return (
    <ErrorBoundary>
      <IonApp>
        <IonReactRouter>
          <IonSplitPane contentId="main">
            <Menu />
            <IonRouterOutlet id="main">
              {/* Rutas públicas */}
              <Route exact path="/login" component={Login} />
              <Route exact path="/register" component={Register} />
              
              {/* Rutas protegidas */}
              <Route exact path="/dashboard" component={Dashboard} />
              <Route exact path="/qr-scanner" component={QRScanner} />
              <Route exact path="/wallet" component={Wallet} />
              <Route exact path="/products" component={Products} />
              <Route exact path="/products/:id" component={ProductDetail} />
              <Route exact path="/cart" component={Cart} />
              <Route exact path="/orders" component={Orders} />
              <Route exact path="/profile" component={Profile} />
              <Route exact path="/pqrs" component={PQRS} />
              
              {/* Rutas de administrador */}
              {user?.role === 'admin' && (
                <>
                  <Route exact path="/admin" component={AdminDashboard} />
                  <Route exact path="/admin/products" component={AdminProducts} />
                  <Route exact path="/admin/users" component={AdminUsers} />
                  <Route exact path="/admin/qr-codes" component={AdminQR} />
                  <Route exact path="/admin/orders" component={AdminOrders} />
                  <Route exact path="/admin/pqrs" component={AdminPQRS} />
                </>
              )}
              
              {/* Redirección por defecto */}
              <Route exact path="/">
                <Redirect to={isAuthenticated ? "/dashboard" : "/login"} />
              </Route>
              
              {/* Redirección para rutas no encontradas */}
              <Route>
                <Redirect to={isAuthenticated ? "/dashboard" : "/login"} />
              </Route>
            </IonRouterOutlet>
          </IonSplitPane>
        </IonReactRouter>
      </IonApp>
    </ErrorBoundary>
  )
}

export default App


