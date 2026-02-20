# 📋 Guía de Integración - Sistema Robusto de Entregabilidad SMS

## 🎯 Resumen de Cambios

Tu API ha sido **completamente modernizada** con una arquitectura empresarial de 6 capas que garantiza la entregabilidad de mensajes SMS.

---

## 📊 ARQUITECTURA IMPLEMENTADA

### **Capa 1: Persistencia en Base de Datos** ✅
- **Archivo:** `database.py`
- **Características:**
  - SQLite (fácil) o PostgreSQL (recomendado producción)
  - Tablas: `sms_queue`, `sms_log`, `operator_stats`, `webhooks`, `alertas`
  - **Beneficio:** Los SMS nunca se pierden aunque caiga la API

### **Capa 2: Multi-Operador con Fallover** ✅
- **Archivo:** `operators.py`
- **Características:**
  - Soporte para múltiples proveedores SMS (Movistar, Claro, WOM, etc.)
  - Detección automática de operador por prefijo celular
  - Priorización inteligente de operadores
  - **Beneficio:** Si falla un operador, automáticamente salta al siguiente

### **Capa 3: Reintentos Inteligentes** ✅
- **Archivo:** `sender.py`
- **Características:**
  - Backoff exponencial: 1s → 5s → 30s → 5min → 30min
  - Máximo 5 reintentos configurables
  - Cambio de operador en cada reintento
  - **Beneficio:** Recuperación automática de fallos temporales

### **Capa 4: Rate Limiting Adaptativo** ✅
- **Archivo:** `rate_limiter.py`
- **Características:**
  - Token Bucket Algorithm
  - Adaptación automática según tasa de errores
  - Respeta límites de cada operador
  - **Beneficio:** Velocidad óptima sin sobrecargar operadores

### **Capa 5: Webhook de Confirmación** ✅
- **Endpoint:** `POST /webhook/entregado`
- **Características:**
  - Confirmación real de entrega por operador
  - Estados: PENDIENTE → ENVIADO → ENTREGADO
  - **Beneficio:** Sabes exactamente qué SMS llegaron

### **Capa 6: Monitoreo y Alertas** ✅
- **Archivo:** `monitor.py`
- **Endpoints:**
  - `GET /monitor/salud` - Salud del sistema
  - `GET /monitor/dashboard` - Datos en tiempo real
  - `GET /monitor/reporte` - Reportes
  - **Beneficio:** Visibilidad total y alertas automáticas

---

## 🚀 CÓMO USAR

### 1. **Instalación de Dependencias**
```bash
pip install flask pandas requests
```

### 2. **Configurar Variables de Entorno** (Opcional)
```bash
# .env o variables del sistema
AMBIENTE=produccion
SMS_DB_PATH=./sms_marketing.db
MAX_SMS_POR_MINUTO=100
TIMEOUT_API_SEGUNDOS=10
HABILITAR_WEBHOOKS=True
```

### 3. **Iniciar la Aplicación**
```bash
python app.py
```

---

## 📡 NUEVOS ENDPOINTS

### **Envío de SMS (Mejorado)**
```bash
POST /enviar
- Archivo CSV/Excel con números
- Mensaje con variables {nombre}, {link}, etc.
- ✅ Automáticamente encolado y con reintentos
```

### **Monitoreo**
```bash
# Salud general
GET /monitor/salud

# Dashboard en tiempo real
GET /monitor/dashboard

# Reporte de actividad
GET /monitor/reporte

# Estadísticas por operador
GET /monitor/operadores

# Estado del sistema
GET /sistema/estado
```

### **Webhooks (Confirmación de Entrega)**
```bash
POST /webhook/entregado
Body: {
  "numero": "3001234567",
  "codigo": "0",
  "timestamp": "2024-01-20T10:30:00"
}
```

### **Control Manual**
```bash
# Procesar cola manualmente
POST /procesar-cola

# Reintentar SMS fallidos
POST /reintentar-fallidos

# Habilitar/deshabilitar operador
POST /config/operador/principal/habilitar
Body: {"habilitado": true}
```

---

## 🔧 CONFIGURACIÓN DE OPERADORES

### Agregar Nuevo Operador

**En `operators.py`:**

```python
# Agregar configuración
operador_backup = OperadorConfig(
    'claro',
    'https://api-claro.sms.com/send',
    'cuenta_claro',
    'contraseña_claro',
    'sender_claro',
    prioridad=2,
    max_reintentos=5
)

# Registrar
router.agregar_operador(operador_backup)
router.habilitar_operador('claro', True)
```

---

## 📊 FLUJO DE UN SMS

```
1. Usuario carga archivo CSV
   ↓
2. SMS encolados en BD (persistencia)
   ↓
3. Worker obtiene SMS pendientes
   ↓
4. Envía a operador principal
   ├─ ✓ Exitoso → estado "enviado"
   └─ ✗ Fallo → reintento exponencial
   ↓
5. Operador envía webhook de confirmación
   ↓
6. API marca SMS como "entregado"
   ↓
7. Estadísticas actualizadas en tiempo real
```

---

## 📈 MÉTRICAS DISPONIBLES

### Global
- Total de SMS procesados
- SMS entregados, enviados, fallidos
- SMS pendientes
- Tasa de entrega
- Tasa de error

### Por Operador
- Total enviado
- Tasa de éxito
- Tiempo promedio de respuesta
- Último error
- Estado (activo/inactivo)

---

## ⚙️ CONFIGURACIÓN RECOMENDADA POR AMBIENTE

### Desarrollo
```
MAX_SMS_POR_MINUTO=50
TIMEOUT_API_SEGUNDOS=10
DEBUG=True
```

### Producción
```
MAX_SMS_POR_MINUTO=200
TIMEOUT_API_SEGUNDOS=15
DEBUG=False
HABILITAR_WEBHOOKS=True
```

---

## 🔍 TROUBLESHOOTING

### "SMS no llegan"
1. Verificar `/monitor/salud`
2. Revisar `/monitor/operadores` (¿está habilitado?)
3. Revisar `sms_marketing.log`
4. Revisar `/monitor/dashboard` (¿hay errores?)

### "Operador no responde"
1. Revisar configuración en `operators.py`
2. Probar `/test` con SMS manual
3. Verificar conectividad a la API del operador
4. Ver última fila de `operator_stats` en BD

### "Reintentos no funcionan"
1. Verificar `HABILITAR_REINTENTOS=True` en config
2. Revisar worker thread en logs
3. Verificar estado en `/sistema/estado`

---

## 📝 BASE DE DATOS

### Tablas Principales

**sms_queue**
- `id` - ID único
- `numero` - Teléfono
- `mensaje` - Contenido
- `estado` - pendiente/enviado/entregado/fallido/reintentando
- `intentos` - Número de reintentos
- `operador` - Operador actual
- `proximo_reintento` - Timestamp del siguiente intento

**sms_log**
- Historial detallado de cada intento
- `respuesta_api` - Respuesta del operador
- `error` - Mensaje de error si falló
- `tiempo_respuesta_ms` - Latencia

**operator_stats**
- Métricas por operador
- Tasas de error y éxito
- Últimos timestamps de error/éxito

**webhooks**
- Confirmaciones recibidas del operador
- `estado` - entregado/no_entregado
- `codigo_error` - Código de error si aplica

---

## 🎓 EJEMPLOS DE USO

### 1. Envío Simple
```bash
curl -X POST http://localhost:5000/enviar \
  -F "archivo=@clientes.csv" \
  -F "mensaje=Hola {nombre}, tienes una deuda de {monto}"
```

### 2. Envío con Link Dinámico
```bash
curl -X POST http://localhost:5000/enviar \
  -F "archivo=@clientes.csv" \
  -F "mensaje=Verifica tu estado: {link}" \
  -F "campana_id=campana_123"
```

### 3. Monitorear Progreso
```bash
# En tiempo real
curl http://localhost:5000/monitor/dashboard | jq .

# Cada 2 segundos
watch -n 2 'curl -s http://localhost:5000/monitor/dashboard | jq'
```

### 4. Ver Alertas Activas
```bash
curl http://localhost:5000/monitor/salud | jq '.alertas'
```

---

## 🔐 SEGURIDAD

- ✅ Validación de números colombianos
- ✅ Sanitización de entrada
- ✅ Timeout en todas las llamadas API
- ✅ Logging detallado para auditoría
- ✅ Manejo de errores robusto

---

## 📞 SOPORTE TÉCNICO

Si tienes problemas:

1. **Revisar logs:** `sms_marketing.log`
2. **Verificar salud:** `GET /monitor/salud`
3. **Revisar estado DB:** `GET /sistema/estado`
4. **Ver alertas:** `GET /monitor/reporte`

---

## 🎉 BENEFICIOS

| Antes | Después |
|-------|---------|
| ❌ SMS se pierden si falla | ✅ Persistencia en BD |
| ❌ Sin reintentos | ✅ Backoff exponencial |
| ❌ Un operador = punto único de fallo | ✅ Multi-operador con fallover |
| ❌ No sé qué pasó | ✅ Webhook y confirmación real |
| ❌ Sin monitoreo | ✅ Dashboard + alertas |
| ❌ Velocidad fija lenta | ✅ Rate limiting inteligente |

---

**🚀 Tu sistema está listo para producción.**
