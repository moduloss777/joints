# 📁 Archivos Nuevos - Descripción Técnica

## Archivos Creados (Sistema Robusto)

### 1. **database.py** - Capa de Persistencia
**Responsabilidad:** Gestionar toda la persistencia de datos

**Clases principales:**
- `DatabaseManager` - Gestor ACID de transacciones

**Tablas:**
- `sms_queue` - Cola de SMS con reintentos
- `sms_log` - Historial detallado
- `operator_stats` - Métricas por operador
- `operator_config` - Configuración de operadores
- `webhooks` - Confirmaciones recibidas
- `alertas` - Alertas del sistema

**Métodos clave:**
- `agregar_a_cola()` - Agregar SMS a procesamiento
- `obtener_pendientes()` - Get SMS ready to send
- `actualizar_intento()` - Actualizar resultado de envío
- `confirmar_entrega()` - Marcar como entregado (webhook)
- `obtener_estado_general()` - Estadísticas globales

**Ventaja:** Garantiza que NO SE PIERDEN SMS incluso si cae la aplicación

---

### 2. **operators.py** - Sistema Multi-Operador
**Responsabilidad:** Gestionar múltiples proveedores SMS

**Clases principales:**
- `OperadorConfig` - Configuración de un operador
- `OperadorRouter` - Enrutamiento inteligente y fallover

**Características:**
- Detección automática de operador por prefijo celular
- Priorización de operadores
- Fallover automático entre operadores
- Estadísticas por operador

**Métodos clave:**
- `detectar_operador_por_numero()` - Detectar operador probable
- `obtener_operador_siguiente()` - Seleccionar operador para intento
- `habilitar_operador()` - Activar/desactivar
- `obtener_stats_operadores()` - Métricas

**Ventaja:** Si un operador cae, automáticamente salta al siguiente

---

### 3. **sender.py** - Sistema de Envío con Reintentos
**Responsabilidad:** Enviar SMS con reintentos exponenciales

**Clases principales:**
- `SMSSender` - Gestor de envío

**Características:**
- Backoff exponencial: 1s, 5s, 30s, 5min, 30min
- Reemplazo de variables dinámicas
- Rate limiting integrado
- Cambio automático de operador en reintentos

**Métodos clave:**
- `preparar_mensaje()` - Reemplazar variables {nombre}, {link}
- `enviar_sms_ahora()` - Envío inmediato
- `procesar_cola()` - Procesar SMS pendientes
- `reintentar_fallidos()` - Procesar reintentos

**Ventaja:** Recuperación automática de fallos temporales

---

### 4. **rate_limiter.py** - Control de Velocidad Adaptativo
**Responsabilidad:** Regular velocidad de envío inteligentemente

**Clases principales:**
- `RateLimiter` - Rate limiter por operador
- `RateLimiterGlobal` - Rate limiter global

**Algoritmo:** Token Bucket (estándar industrial)

**Características:**
- Adaptación automática según tasa de errores
- Aumenta velocidad si funciona bien
- Reduce velocidad si hay muchos errores
- Token refill dinámico

**Métodos clave:**
- `esperar()` - Bloquea hasta tener capacidad
- `registrar_error()` - Registra error para adaptación
- `registrar_exito()` - Registra envío exitoso
- `obtener_stats()` - Estadísticas

**Ventaja:** Velocidad óptima sin sobrecargar operadores

---

### 5. **monitor.py** - Sistema de Monitoreo y Alertas
**Responsabilidad:** Vigilancia del sistema y detección de anomalías

**Clases principales:**
- `SistemaMonitor` - Monitor de salud

**Características:**
- Detección automática de anomalías
- Alertas por umbral de error
- Monitoreo de operadores
- Generación de reportes

**Métodos clave:**
- `verificar_salud_sistema()` - Análisis completo
- `generar_reporte()` - Reporte de actividad
- `obtener_dashboard_datos()` - Datos en tiempo real

**Umbrales de alerta:**
- Tasa error crítica: > 50%
- Tasa error alta: > 20%
- Timeout operador: > 5 min sin éxito
- Cola grande: > 1000 SMS pendientes

**Ventaja:** Visibilidad total del sistema

---

### 6. **config.py** - Configuración Centralizada
**Responsabilidad:** Variables de configuración en un lugar

**Clases principales:**
- `Config` - Base de configuración
- `ConfigDesarrollo` - Para desarrollo
- `ConfigProduccion` - Para producción

**Variables configurables:**
- Base de datos
- Rate limiting
- Timeouts
- Niveles de logging
- Features

**Uso:**
```python
from config import config_activa
print(config_activa.MAX_SMS_POR_MINUTO)
```

**Ventaja:** Fácil cambio entre ambientes sin editar código

---

### 7. **test_sistema.py** - Suite de Pruebas
**Responsabilidad:** Validar que todo funciona

**Tests incluidos:**
1. Base de datos - Crear y leer SMS
2. Operadores - Listar y detectar
3. Reintentos - Validar delays
4. Monitoreo - Verificar salud
5. Validación - Números colombianos
6. Variables - Reemplazo de {nombre}, {link}

**Uso:**
```bash
python test_sistema.py
```

**Ventaja:** Verifica que la instalación es correcta

---

### 8. **app.py** - Aplicación Flask (MEJORADA)
**Cambios realizados:**

**Importaciones nuevas:**
```python
from database import db
from operators import router
from sender import SMSSender
from monitor import monitor
```

**Nuevos endpoints:**
- `GET /monitor/salud` - Salud del sistema
- `GET /monitor/dashboard` - Datos en tiempo real
- `GET /monitor/reporte` - Reportes
- `GET /monitor/operadores` - Stats operadores
- `POST /webhook/entregado` - Confirmación de entrega
- `POST /procesar-cola` - Procesar manualmente
- `POST /reintentar-fallidos` - Reintentos
- `GET /sistema/estado` - Estado general
- `POST /config/operador/<nombre>/habilitar` - Activar operador

**Mejoras a endpoints existentes:**
- `/enviar` - Ahora usa cola persistente + reintentos
- `/test` - Ahora usa sistema robusto

**Worker thread:**
- Nuevo thread que procesa SMS continuamente
- Cada 5 segundos verifica cola y reintentos

---

## Archivos de Documentación

### **README_NUEVO.md** - Overview completo
- Introducción al sistema
- Arquitectura visual
- Instalación rápida
- Endpoints principales
- Ejemplos de uso
- Troubleshooting

### **GUIA_INTEGRACION.md** - Guía detallada
- Análisis de problemas originales
- Solución propuesta
- Cómo usar cada capa
- Ejemplos de integración
- Configuración de operadores
- Troubleshooting avanzado

### **QUICK_START.md** - Setup en 5 minutos
- Instalación rápida
- Primeros pasos
- Verificación
- Problemas comunes
- Checklist de setup

### **ARCHIVOS_NUEVOS.md** - Este archivo
- Descripción técnica de cada archivo
- Responsabilidades
- Métodos principales
- Ventajas de cada componente

---

## Diagrama de Dependencias

```
app.py (Flask)
├── database.py (Persistencia)
├── operators.py (Multi-operador)
├── sender.py (Envío + reintentos)
│   ├── database.py
│   ├── operators.py
│   └── rate_limiter.py
├── rate_limiter.py (Control velocidad)
├── monitor.py (Monitoreo)
│   └── database.py
├── config.py (Configuración)
└── test_sistema.py (Pruebas)
    ├── database.py
    ├── operators.py
    ├── sender.py
    └── monitor.py
```

---

## Flujo de Datos

```
Usuario carga CSV
      ↓
   app.py /enviar
      ↓
  database.py agregar_a_cola()
      ↓
   (guardado en BD)
      ↓
  worker thread
      ↓
  database.py obtener_pendientes()
      ↓
 operators.py seleccionar operador
      ↓
 sender.py enviar_sms_ahora()
      ↓
  ¿Éxito?
  ├─ SÍ → database.py actualizar_intento('enviado')
  └─ NO → esperar delay → reintentar con otro operador
      ↓
 Webhook operador → /webhook/entregado
      ↓
 database.py confirmar_entrega()
      ↓
 monitor.py actualiza estadísticas
      ↓
 Dashboard muestra progreso
```

---

## Índice de Métodos Nuevos (app.py)

| Endpoint | Método | Propósito |
|----------|--------|-----------|
| `/monitor/salud` | GET | Verificar salud sistema |
| `/monitor/dashboard` | GET | Datos en tiempo real |
| `/monitor/reporte` | GET | Reportes de actividad |
| `/monitor/operadores` | GET | Stats de operadores |
| `/sistema/estado` | GET | Estado general |
| `/webhook/entregado` | POST | Confirmación operador |
| `/procesar-cola` | POST | Procesar manualmente |
| `/reintentar-fallidos` | POST | Reintentar fallos |
| `/config/operador/<nombre>/habilitar` | POST | Activar/desactivar |

---

## Archivos NO Modificados (Compatibles)

- `templates/index.html` - La GUI sigue funcionando igual
- `templates/` (carpeta) - Estructura igual

**Nota:** La GUI se puede mejorar luego para mostrar nuevos datos del dashboard.

---

## Variables Globales Nuevas (app.py)

```python
# Importadas de módulos
db = database.DatabaseManager()
router = operators.OperadorRouter()
monitor = monitor.SistemaMonitor()
rate_limiter_global = rate_limiter.RateLimiterGlobal()

# Logger global
logger = logging.getLogger(__name__)

# Worker thread
worker_thread = threading.Thread(target=worker_procesar_sms, daemon=True)
```

---

## Instalación de Dependencias

**requirements_nuevo.txt:**
```
Flask==2.3.3
pandas==2.0.3
requests==2.31.0
pytz==2023.3
openpyxl==3.1.2
```

Todas son dependencias estándar, sin complicaciones.

---

## Próximas Mejoras Sugeridas (Futuro)

1. **PostgreSQL** - Cambiar de SQLite (para producción)
2. **Redis** - Para caché y message queue
3. **Webhooks bidireccionales** - Confirmar también al usuario
4. **Machine Learning** - Predicción de fallas
5. **Dashboard avanzado** - Gráficos en tiempo real
6. **API REST completa** - Más endpoints
7. **Autenticación** - API keys / JWT
8. **Multitenant** - Múltiples usuarios

---

**¡Sistema listo para producción! 🚀**
