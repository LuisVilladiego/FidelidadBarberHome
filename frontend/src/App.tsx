import React, { Suspense } from 'react'
import { IonApp } from '@ionic/react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'

// Páginas
import Dashboard from './pages/Dashboard'
import QRScanner from './pages/QRScanner'
import Login from './pages/Login'
import Register from './pages/Register'
import ResetPassword from './pages/ResetPassword'
import Wallet from './pages/Wallet'
import Products from './pages/Products'
import Orders from './pages/Orders'
import Invoice from './pages/Invoice'
import Profile from './pages/Profile'
import PQRS from './pages/PQRS'
import TermsAndConditions from './pages/TermsAndConditions'

// Páginas de Administrador
import AdminDashboard from './pages/admin/AdminDashboard'
import AdminProducts from './pages/admin/AdminProducts'
import AdminUsers from './pages/admin/AdminUsers'
import AdminQR from './pages/admin/AdminQR'
import AdminOrders from './pages/admin/AdminOrders'
import AdminPQRS from './pages/admin/AdminPQRS'

// Componentes
import LoadingSpinner from './components/LoadingSpinner'
import ErrorBoundary from './components/ErrorBoundary'

const App: React.FC = () => {
  return (
    <ErrorBoundary>
      <IonApp>
        <BrowserRouter>
          <Suspense fallback={<LoadingSpinner />}>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="/reset-password" element={<ResetPassword />} />
              <Route path="/terms-and-conditions" element={<TermsAndConditions />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/qr-scanner" element={<QRScanner />} />
              <Route path="/wallet" element={<Wallet />} />
              <Route path="/products" element={<Products />} />
              <Route path="/orders" element={<Orders />} />
              <Route path="/invoice/:orderId" element={<Invoice />} />
              <Route path="/profile" element={<Profile />} />
              <Route path="/pqrs" element={<PQRS />} />
              
              {/* Rutas de Administrador */}
              <Route path="/admin" element={<AdminDashboard />} />
              <Route path="/admin/products" element={<AdminProducts />} />
              <Route path="/admin/users" element={<AdminUsers />} />
              <Route path="/admin/qr-codes" element={<AdminQR />} />
              <Route path="/admin/orders" element={<AdminOrders />} />
              <Route path="/admin/pqrs" element={<AdminPQRS />} />
              
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Suspense>
        </BrowserRouter>
      </IonApp>
    </ErrorBoundary>
  )
}

export default App


