import React from 'react'
import {
  IonContent, IonHeader, IonPage, IonTitle, IonToolbar,
  IonCard, IonCardContent, IonCardHeader, IonCardTitle,
  IonButton, IonButtons, IonBackButton
} from '@ionic/react'
import { useNavigate } from 'react-router-dom'

const TermsAndConditions: React.FC = () => {
  const navigate = useNavigate()

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonButtons slot="start">
            <IonBackButton defaultHref="/register" />
          </IonButtons>
          <IonTitle>Términos y Condiciones</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonCard>
          <IonCardHeader>
            <IonCardTitle>Términos y Condiciones de Uso</IonCardTitle>
          </IonCardHeader>
          <IonCardContent>
            <div style={{ lineHeight: '1.6', fontSize: '14px' }}>
              <p style={{ marginBottom: '16px', fontWeight: 'bold' }}>
                Última actualización: {new Date().toLocaleDateString('es-ES', { year: 'numeric', month: 'long', day: 'numeric' })}
              </p>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>1. Aceptación de los Términos</h2>
                <p style={{ marginBottom: '12px' }}>
                  Al acceder y utilizar la plataforma BarberHome, usted acepta cumplir con estos términos y condiciones de uso. 
                  Si no está de acuerdo con alguna parte de estos términos, no debe utilizar nuestros servicios.
                </p>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>2. Descripción del Servicio</h2>
                <p style={{ marginBottom: '12px' }}>
                  BarberHome es una plataforma que permite a los usuarios ganar puntos mediante el escaneo de códigos QR, 
                  realizar pedidos de productos y gestionar su billetera de puntos. Los puntos pueden ser canjeados por 
                  productos o servicios disponibles en la plataforma.
                </p>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>3. Registro de Usuario</h2>
                <p style={{ marginBottom: '12px' }}>
                  Para utilizar nuestros servicios, debe crear una cuenta proporcionando información precisa y completa. 
                  Usted es responsable de mantener la confidencialidad de su contraseña y de todas las actividades que 
                  ocurran bajo su cuenta.
                </p>
                <ul style={{ marginLeft: '20px', marginTop: '8px' }}>
                  <li>Debe proporcionar información veraz y actualizada</li>
                  <li>Debe mantener la seguridad de su cuenta</li>
                  <li>Debe notificarnos inmediatamente de cualquier uso no autorizado</li>
                  <li>Debe tener al menos 18 años o contar con autorización de un tutor legal</li>
                </ul>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>4. Sistema de Puntos</h2>
                <p style={{ marginBottom: '12px' }}>
                  Los puntos obtenidos mediante el escaneo de códigos QR o por otras actividades promocionales tienen las siguientes características:
                </p>
                <ul style={{ marginLeft: '20px', marginTop: '8px' }}>
                  <li>Los puntos no tienen valor monetario real</li>
                  <li>Los puntos pueden ser canjeados únicamente por productos o servicios disponibles en la plataforma</li>
                  <li>Nos reservamos el derecho de modificar el valor de los puntos o los productos disponibles</li>
                  <li>Los puntos pueden expirar según las políticas establecidas</li>
                  <li>No se permiten transferencias de puntos entre cuentas</li>
                </ul>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>5. Uso Aceptable</h2>
                <p style={{ marginBottom: '12px' }}>
                  Usted se compromete a utilizar la plataforma de manera legal y ética. Está prohibido:
                </p>
                <ul style={{ marginLeft: '20px', marginTop: '8px' }}>
                  <li>Intentar manipular o explotar el sistema de puntos</li>
                  <li>Usar códigos QR de manera fraudulenta</li>
                  <li>Crear múltiples cuentas para obtener ventajas</li>
                  <li>Compartir su cuenta con terceros</li>
                  <li>Realizar actividades que puedan dañar la plataforma o a otros usuarios</li>
                  <li>Violar cualquier ley o regulación aplicable</li>
                </ul>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>6. Pedidos y Productos</h2>
                <p style={{ marginBottom: '12px' }}>
                  Al realizar un pedido, usted acepta:
                </p>
                <ul style={{ marginLeft: '20px', marginTop: '8px' }}>
                  <li>Proporcionar información de contacto y envío precisa</li>
                  <li>Pagar el precio total o canjear los puntos requeridos</li>
                  <li>Revisar y confirmar los detalles del pedido antes de completarlo</li>
                  <li>Entender que los productos están sujetos a disponibilidad</li>
                </ul>
                <p style={{ marginTop: '12px' }}>
                  Nos reservamos el derecho de cancelar pedidos en caso de errores, disponibilidad limitada o actividades sospechosas.
                </p>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>7. Privacidad y Protección de Datos</h2>
                <p style={{ marginBottom: '12px' }}>
                  El uso de su información personal está regido por nuestra Política de Privacidad. Al utilizar nuestros servicios, 
                  usted consiente la recopilación y uso de su información de acuerdo con dicha política.
                </p>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>8. Modificaciones del Servicio</h2>
                <p style={{ marginBottom: '12px' }}>
                  Nos reservamos el derecho de modificar, suspender o discontinuar cualquier aspecto del servicio en cualquier momento, 
                  con o sin previo aviso. No seremos responsables ante usted ni ante ningún tercero por cualquier modificación, 
                  suspensión o discontinuación del servicio.
                </p>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>9. Limitación de Responsabilidad</h2>
                <p style={{ marginBottom: '12px' }}>
                  En la máxima medida permitida por la ley, BarberHome no será responsable de daños indirectos, incidentales, 
                  especiales, consecuentes o punitivos, incluyendo pero no limitado a pérdida de beneficios, datos o uso, 
                  resultantes del uso o la imposibilidad de usar el servicio.
                </p>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>10. Terminación</h2>
                <p style={{ marginBottom: '12px' }}>
                  Nos reservamos el derecho de suspender o terminar su acceso al servicio en cualquier momento, con o sin causa, 
                  con o sin previo aviso, por cualquier motivo, incluyendo pero no limitado a violación de estos términos.
                </p>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>11. Modificaciones de los Términos</h2>
                <p style={{ marginBottom: '12px' }}>
                  Nos reservamos el derecho de modificar estos términos en cualquier momento. Las modificaciones entrarán en vigor 
                  inmediatamente después de su publicación. Su uso continuado del servicio después de cualquier modificación 
                  constituye su aceptación de los nuevos términos.
                </p>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>12. Ley Aplicable</h2>
                <p style={{ marginBottom: '12px' }}>
                  Estos términos se regirán e interpretarán de acuerdo con las leyes de Colombia, sin dar efecto a ningún 
                  principio de conflictos de leyes.
                </p>
              </section>

              <section style={{ marginBottom: '24px' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '12px' }}>13. Contacto</h2>
                <p style={{ marginBottom: '12px' }}>
                  Si tiene preguntas sobre estos términos y condiciones, puede contactarnos a través de la sección de PQRS 
                  en la plataforma o mediante los canales de comunicación oficiales.
                </p>
              </section>

              <div style={{ marginTop: '32px', padding: '16px', backgroundColor: '#f5f5f5', borderRadius: '8px' }}>
                <p style={{ fontSize: '12px', color: '#666', margin: 0 }}>
                  Al registrarse en BarberHome, usted confirma que ha leído, entendido y acepta estar sujeto a estos 
                  términos y condiciones de uso.
                </p>
              </div>
            </div>

            <div style={{ marginTop: '24px' }}>
              <IonButton expand="block" onClick={() => navigate('/register')}>
                Volver al Registro
              </IonButton>
            </div>
          </IonCardContent>
        </IonCard>
      </IonContent>
    </IonPage>
  )
}

export default TermsAndConditions

