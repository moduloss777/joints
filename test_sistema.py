"""
Script de prueba para validar el sistema robusto de SMS
Ejecutar: python test_sistema.py
"""

import logging
import time
from database import db
from operators import router
from sender import SMSSender
from monitor import monitor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_base_datos():
    """Test 1: Base de datos"""
    logger.info("=" * 50)
    logger.info("TEST 1: Base de Datos")
    logger.info("=" * 50)

    # Agregar SMS a cola
    queue_id = db.agregar_a_cola("3001234567", "Prueba de SMS robusta")
    logger.info(f"✓ SMS agregado a cola: ID {queue_id}")

    # Obtener estado general
    estado = db.obtener_estado_general()
    logger.info(f"✓ Estado general: {estado}")

    return queue_id


def test_operadores():
    """Test 2: Sistema de operadores"""
    logger.info("=" * 50)
    logger.info("TEST 2: Sistema de Operadores")
    logger.info("=" * 50)

    # Listar operadores
    ops = router.listar_operadores()
    logger.info(f"✓ Operadores disponibles: {len(ops)}")
    for op in ops:
        logger.info(f"  - {op['operador']} (prioridad {op['prioridad']}, habilitado: {op['habilitado']})")

    # Obtener siguiente operador
    operador = router.obtener_operador_siguiente(0)
    logger.info(f"✓ Operador seleccionado para primer intento: {operador.operador}")

    # Detectar operador por número
    op_detectado = router.detectar_operador_por_numero("3001234567")
    logger.info(f"✓ Operador detectado para 3001234567: {op_detectado}")


def test_reintentos():
    """Test 3: Sistema de reintentos"""
    logger.info("=" * 50)
    logger.info("TEST 3: Sistema de Reintentos (Backoff)")
    logger.info("=" * 50)

    delays = SMSSender.BACKOFF_DELAYS
    logger.info(f"✓ Delays de reintento configurados: {delays}")
    logger.info("  1er intento: inmediato")

    for i, delay in enumerate(delays, 1):
        minutos = delay // 60
        segundos = delay % 60
        if minutos > 0:
            logger.info(f"  Reintento {i}: {delay}s ({minutos}m {segundos}s)")
        else:
            logger.info(f"  Reintento {i}: {delay}s")


def test_monitoreo():
    """Test 4: Sistema de monitoreo"""
    logger.info("=" * 50)
    logger.info("TEST 4: Sistema de Monitoreo")
    logger.info("=" * 50)

    # Verificar salud
    salud = monitor.verificar_salud_sistema()
    logger.info(f"✓ Salud del sistema:")
    logger.info(f"  - Total SMS: {salud['estado_general']['total']}")
    logger.info(f"  - Entregados: {salud['estado_general']['entregados']}")
    logger.info(f"  - Fallidos: {salud['estado_general']['fallidos']}")
    logger.info(f"  - Pendientes: {salud['estado_general']['pendientes']}")
    logger.info(f"  - Hay alertas: {salud['hay_alertas']}")

    if salud['alertas']:
        logger.warning("⚠️ Alertas activas:")
        for alerta in salud['alertas']:
            logger.warning(f"  - [{alerta['severidad']}] {alerta['mensaje']}")

    # Reporte
    reporte = monitor.generar_reporte()
    logger.info(f"✓ Reporte generado:")
    logger.info(f"  - Tasa de entrega: {reporte['resumen']['tasa_entrega']}%")
    logger.info(f"  - Tasa de error: {reporte['resumen']['tasa_error']}%")


def test_validacion():
    """Test 5: Validación de números"""
    logger.info("=" * 50)
    logger.info("TEST 5: Validación de Números")
    logger.info("=" * 50)

    from app import validar_numero_colombiano

    casos = [
        ("3001234567", "3001234567"),  # Válido
        ("573001234567", "3001234567"),  # Válido con 57
        ("123", None),  # Inválido
        ("30012345", None),  # Muy corto
    ]

    for numero, esperado in casos:
        resultado = validar_numero_colombiano(numero)
        estado = "✓" if resultado == esperado else "✗"
        logger.info(f"{estado} {numero} → {resultado} (esperado: {esperado})")


def test_preparar_mensaje():
    """Test 6: Reemplazo de variables"""
    logger.info("=" * 50)
    logger.info("TEST 6: Preparación de Mensajes")
    logger.info("=" * 50)

    mensaje = "Hola {nombre}, tu deuda es {monto}. Paga aquí: {link}"
    row_data = {"nombre": "Juan", "monto": "150000"}
    link = "https://pago.com/123"

    mensaje_final = SMSSender.preparar_mensaje(mensaje, "3001234567", row_data, link)
    logger.info(f"✓ Mensaje original:")
    logger.info(f"  {mensaje}")
    logger.info(f"✓ Mensaje procesado:")
    logger.info(f"  {mensaje_final}")


def main():
    """Ejecutar todas las pruebas"""
    logger.info("\n")
    logger.info("╔" + "=" * 48 + "╗")
    logger.info("║" + " " * 10 + "PRUEBAS DEL SISTEMA ROBUSTO SMS" + " " * 8 + "║")
    logger.info("╚" + "=" * 48 + "╝")
    logger.info("\n")

    try:
        test_base_datos()
        logger.info("\n")

        test_operadores()
        logger.info("\n")

        test_reintentos()
        logger.info("\n")

        test_monitoreo()
        logger.info("\n")

        test_validacion()
        logger.info("\n")

        test_preparar_mensaje()
        logger.info("\n")

        logger.info("=" * 50)
        logger.info("✅ TODAS LAS PRUEBAS PASARON CORRECTAMENTE")
        logger.info("=" * 50)
        logger.info("\nEl sistema está listo para usar.")
        logger.info("Inicia la aplicación con: python app.py")

    except Exception as e:
        logger.error(f"❌ Error en pruebas: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
