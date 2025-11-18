import React from 'react'
import { IonPage, IonContent, IonSpinner } from '@ionic/react'

const LoadingSpinner: React.FC = () => {
  return (
    <IonPage>
      <IonContent className="ion-padding ion-text-center">
        <div style={{ 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center', 
          height: '100%',
          flexDirection: 'column'
        }}>
          <IonSpinner name="crescent" />
          <p>Cargando...</p>
        </div>
      </IonContent>
    </IonPage>
  )
}

export default LoadingSpinner


