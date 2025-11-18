import React, { useState } from 'react'

interface LogoProps {
  size?: 'small' | 'medium' | 'large' | 'xlarge'
  showText?: boolean // Se ignora, la imagen ya incluye el texto
  className?: string
  variant?: 'light' | 'dark' // Se ignora, la imagen tiene su propio estilo
}

const Logo: React.FC<LogoProps> = ({ 
  size = 'medium', 
  showText = true, // Se mantiene para compatibilidad pero se ignora
  className = '',
  variant = 'dark' // Se mantiene para compatibilidad pero se ignora
}) => {
  const [imageError, setImageError] = useState(false)
  
  // Tamaños para la imagen completa del logo - usando solo max-height para mantener proporción natural
  const sizeStyles = {
    small: { maxHeight: '64px' },      // Logo pequeño para headers
    medium: { maxHeight: '96px' },     // Logo mediano
    large: { maxHeight: '128px' },     // Logo grande para páginas principales
    xlarge: { maxHeight: '192px' }     // Logo extra grande para facturas
  }

  const logoPath = '/logo-luis-villadiego.png'
  const logoAlt = 'Luis Villadiego Barber Home'

  // Si hay error, mostrar fallback
  if (imageError) {
    return (
      <div 
        className={`flex flex-col items-center justify-center bg-black rounded-lg p-2 ${className}`}
        style={{
          ...sizeStyles[size],
          minWidth: '120px'
        }}
      >
        <div className="text-yellow-400 font-bold text-xl mb-1">LV</div>
        <div className="text-yellow-400 font-bold text-xs">LUIS VILLADIEGO</div>
        <div className="text-yellow-400 text-[10px]">BARBER HOME</div>
      </div>
    )
  }

  return (
    <div className={`flex items-center justify-center ${className}`}>
      <img 
        src={logoPath}
        alt={logoAlt}
        style={{
          ...sizeStyles[size],
          width: 'auto',
          height: 'auto',
          maxWidth: '100%',
          objectFit: 'contain',
          display: 'block'
        }}
        onError={() => {
          setImageError(true)
        }}
        onLoad={(e) => {
          // Asegurar que la imagen mantenga su proporción natural sin distorsión
          const img = e.target as HTMLImageElement
          if (img.naturalWidth && img.naturalHeight) {
            const aspectRatio = img.naturalWidth / img.naturalHeight
            const maxHeight = parseInt(sizeStyles[size].maxHeight.replace('px', ''))
            
            // Calcular dimensiones manteniendo la proporción
            let finalHeight = maxHeight
            let finalWidth = maxHeight * aspectRatio
            
            // Si el ancho calculado es muy grande, ajustar basándose en el ancho máximo
            const maxWidth = window.innerWidth * 0.9 // 90% del ancho de la ventana
            if (finalWidth > maxWidth) {
              finalWidth = maxWidth
              finalHeight = maxWidth / aspectRatio
            }
            
            img.style.width = `${finalWidth}px`
            img.style.height = `${finalHeight}px`
            img.style.maxWidth = '100%'
            img.style.maxHeight = sizeStyles[size].maxHeight
          }
        }}
      />
    </div>
  )
}

export default Logo

