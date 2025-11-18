import React from 'react'
import ReactDOM from 'react-dom/client'
import { QueryClient, QueryClientProvider } from 'react-query'
import { ReactQueryDevtools } from 'react-query/devtools'
import { Toaster } from 'react-hot-toast'
import { setupIonicReact } from '@ionic/react'
import App from './App'
import './index.css'

/* Core CSS required for Ionic components to work properly */
import '@ionic/react/css/core.css'

/* Basic CSS for apps built with Ionic */
import '@ionic/react/css/normalize.css'
import '@ionic/react/css/structure.css'
import '@ionic/react/css/typography.css'

/* Optional CSS utils that can be commented out */
import '@ionic/react/css/padding.css'
import '@ionic/react/css/float-elements.css'
import '@ionic/react/css/text-alignment.css'
import '@ionic/react/css/text-transformation.css'
import '@ionic/react/css/flex-utils.css'
import '@ionic/react/css/display.css'

// Configurar Ionic React
setupIonicReact({
  mode: 'ios',
  rippleEffect: true,
  animated: true
})

// Configurar React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 3,
      retryDelay: attemptIndex => Math.min(1000 * 2 ** attemptIndex, 30000),
      staleTime: 5 * 60 * 1000, // 5 minutos
      cacheTime: 10 * 60 * 1000, // 10 minutos
      refetchOnWindowFocus: false,
      refetchOnReconnect: true
    },
    mutations: {
      retry: 1,
      retryDelay: 1000
    }
  }
})

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />
      <Toaster
        position="top-center"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#ffffff',
            color: '#1c1c1e',
            borderRadius: '12px',
            boxShadow: '0 10px 20px rgba(0, 0, 0, 0.19), 0 6px 6px rgba(0, 0, 0, 0.23)',
            fontSize: '14px',
            fontWeight: '500',
            padding: '16px 20px',
            border: '1px solid rgba(0, 0, 0, 0.1)',
            maxWidth: '400px'
          },
          success: {
            style: {
              background: '#ffffff',
              color: '#1c1c1e',
              borderLeft: '4px solid #34c759'
            },
            iconTheme: {
              primary: '#34c759',
              secondary: '#ffffff'
            }
          },
          error: {
            style: {
              background: '#ffffff',
              color: '#1c1c1e',
              borderLeft: '4px solid #ff3b30'
            },
            iconTheme: {
              primary: '#ff3b30',
              secondary: '#ffffff'
            }
          }
        }}
      />
      {process.env.NODE_ENV === 'development' && (
        <ReactQueryDevtools initialIsOpen={false} />
      )}
    </QueryClientProvider>
  </React.StrictMode>
)


