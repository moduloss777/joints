# ⚡ Quick Start - 5 Minutos para Comenzar

## 1️⃣ Instalación (1 minuto)

```bash
# En la carpeta del proyecto
pip install Flask pandas requests pytz openpyxl
```

## 2️⃣ Verificar que funciona (1 minuto)

```bash
# Ejecutar pruebas
python test_sistema.py
```

Deberías ver:
```
✓ SMS agregado a cola: ID 1
✓ Operadores disponibles: 3
✓ Salud del sistema: 100 SMS pendientes
✅ TODAS LAS PRUEBAS PASARON
```

## 3️⃣ Iniciar la aplicación (1 minuto)

```bash
# Ejecutar el servidor
python app.py
```

Verás:
```
🚀 SMS Marketing API iniciando en puerto 5000
📊 Usando base de datos: sms_marketing.db
📡 Operadores disponibles: ['principal', 'backup1', 'backup2']
```

## 4️⃣ Abrir en navegador (1 minuto)

Abre: http://localhost:5000

Verás la interfaz gráfica con:
- Dashboard de estadísticas
- Tab "Envío Masivo" para cargar CSV
- Tab "Pruebas" para enviar SMS individual
- Tab "Historial" para ver envíos

## 5️⃣ Enviar tu primer SMS (1 minuto)

### Opción A: Por GUI
1. Ir a tab "Pruebas"
2. Ingresar número: `3001234567`
3. Mensaje: `Hola mundo`
4. Click "Enviar Prueba"

### Opción B: Por cURL
```bash
curl -X POST http://localhost:5000/test \
  -H "Content-Type: application/json" \
  -d '{"numero":"3001234567", "mensaje":"Hola desde API"}'
```

Respuesta esperada:
```json
{"status":"ok","message":"SMS enviado correctamente"}
```

---

## 📊 Ver Progreso en Tiempo Real

```bash
# En otra terminal
curl http://localhost:5000/monitor/dashboard | jq .metricas

# O actualizar cada 2 segundos
watch -n 2 'curl -s http://localhost:5000/monitor/dashboard | jq .metricas'
```

---

## 📁 Envío Masivo (CSV)

### Crear archivo `clientes.csv`
```csv
numero,nombre,monto
3001234567,Juan,150000
3109876543,María,200000
3201122334,Carlos,180000
```

### Enviar
```bash
curl -X POST http://localhost:5000/enviar \
  -F "archivo=@clientes.csv" \
  -F "mensaje=Hola {nombre}, tu deuda es {monto}"
```

### O por GUI
1. Tab "Envío Masivo"
2. Cargar `clientes.csv`
3. Escribir mensaje con variables: `{nombre}`, `{monto}`
4. Click "Enviar Campaña"

---

## 🔍 Verificar Estado

### ¿Está funcionando?
```bash
curl http://localhost:5000/monitor/salud | jq .hay_alertas
```

Debería responder `false` (sin problemas)

### Ver métricas
```bash
curl http://localhost:5000/monitor/dashboard | jq .metricas
```

### ¿Hay errores?
```bash
tail -f sms_marketing.log
```

---

## ⚙️ Configuración Básica

### Cambiar velocidad
Editar `config.py`:
```python
MAX_SMS_POR_MINUTO = 150  # Por defecto 100
```

### Cambiar operador
Editar `operators.py` línea ~50:
```python
'principal': OperadorConfig(
    'principal',
    'http://tu-api-sms.com/send',  # Tu URL
    'tu_cuenta',                    # Tu cuenta
    'tu_contraseña',                # Tu contraseña
    'tu_sender_id',                 # Tu sender
)
```

---

## 🎯 Próximos Pasos

1. **Configurar operador real**: Editar `operators.py`
2. **Habilitar webhooks**: Validar entrega en `/webhook/entregado`
3. **Crear backup operador**: Descomentar y configurar `backup1`
4. **Monitorear en producción**: Usar `/monitor/reporte`

---

## 📚 Documentación Completa

- `README_NUEVO.md` - Overview completo
- `GUIA_INTEGRACION.md` - Integración detallada
- `QUICK_START.md` - Este archivo

---

## 🆘 Problemas Comunes

### Error: "No module named 'flask'"
```bash
pip install -r requirements_nuevo.txt
```

### Error: "Address already in use"
```bash
# Cambiar puerto en app.py (línea final)
# O buscar proceso usando puerto 5000:
lsof -i :5000
kill -9 <PID>
```

### SMS no llegan
1. Revisar `sms_marketing.log`
2. Verificar `/monitor/salud`
3. Confirmar operador en `operators.py`

---

## ✅ Checklist de Setup

- [ ] Instalar dependencias
- [ ] Ejecutar `python test_sistema.py`
- [ ] Iniciar `python app.py`
- [ ] Abrir http://localhost:5000
- [ ] Enviar SMS de prueba
- [ ] Verificar `/monitor/dashboard`
- [ ] Leer `GUIA_INTEGRACION.md`
- [ ] Configurar operador real

---

**¡Listo! Tienes un sistema robusto de SMS 🚀**
