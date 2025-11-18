import React, { Component, ErrorInfo, ReactNode } from 'react'
import { IonPage, IonContent, IonHeader, IonToolbar, IonTitle, IonButton } from '@ionic/react'

interface Props {
  children: ReactNode
}

interface State {
  hasError: boolean
  error?: Error
}

class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props)
    this.state = { hasError: false }
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('Error capturado por ErrorBoundary:', error, errorInfo)
  }

  render() {
    if (this.state.hasError) {
      return (
        <IonPage>
          <IonHeader>
            <IonToolbar>
              <IonTitle>Error</IonTitle>
            </IonToolbar>
          </IonHeader>
          <IonContent className="ion-padding ion-text-center">
            <h2>¡Oops! Algo salió mal</h2>
            <p>{this.state.error?.message}</p>
            <IonButton onClick={() => window.location.reload()}>
              Recargar Página
            </IonButton>
          </IonContent>
        </IonPage>
      )
    }

    return this.props.children
  }
}

export default ErrorBoundary


