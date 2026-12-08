import csv
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    ZONA_PERU = ZoneInfo("America/Lima")
except Exception:
    ZONA_PERU = timezone(timedelta(hours=-5))


# ==============================================================================
# BLOQUE 1 — DATOS Y CONFIGURACIÓN DEL SISTEMA
# Expositor: Persona 1
# Qué explicar: nómina (diccionario), lista de asistencias en memoria,
#               reglas de horario, descuento y clave de permiso.
# ==============================================================================
trabajadores = {
    "72893233": {"nombre": "Alejandro Rojas", "cargo": "Auxiliar", "sueldo_base": 1400.0, "meta_horas": 160.0},
    "72893231": {"nombre": "Gustavo Herrera", "cargo": "Auxiliar", "sueldo_base": 1400.0, "meta_horas": 160.0},
    "72893232": {"nombre": "Diego Vera", "cargo": "Auxiliar", "sueldo_base": 1400.0, "meta_horas": 160.0},
    "71234567": {"nombre": "Enrique Vans", "cargo": "Operario", "sueldo_base": 1500.0, "meta_horas": 160.0},
    "71234568": {"nombre": "Carlos Mendoza", "cargo": "Operario", "sueldo_base": 1500.0, "meta_horas": 160.0},
    "72345678": {"nombre": "María Fernández", "cargo": "Asistente", "sueldo_base": 1800.0, "meta_horas": 160.0},
    "73456789": {"nombre": "Luis Torres", "cargo": "Supervisor", "sueldo_base": 2500.0, "meta_horas": 160.0},
    "74567890": {"nombre": "Ana Rojas", "cargo": "Analista", "sueldo_base": 2200.0, "meta_horas": 160.0},
}

# Historial de asistencias en memoria
# Cada elemento: {"dni", "fecha", "hora_entrada", "hora_salida", "horas_trabajadas", "tardanza_minutos"}
registros_asistencia = []

# Reglas de horario, permisos y descuento
HORA_ENTRADA_OFICIAL = 9           # 09:00 a.m. hora peruana
MINUTO_ENTRADA_OFICIAL = 0
DESCUENTO_POR_MINUTO_TARDE = 0.25  # S/ 0.25 por cada minuto de tardanza
CLAVE_REPORTE_GENERAL = "RRHH2026" # Clave de permiso para generar reporte general


# ==============================================================================
# BLOQUE 2 — FUNCIONES AUXILIARES
# Expositor: Persona 2
# Qué explicar: zona horaria Perú, validación de DNI, cálculo de tardanza,
#               autorización del reporte general y datos de demostración.
# ==============================================================================
def obtener_hora_peru() -> datetime:
    return datetime.now(ZONA_PERU)   #Devuelve la fecha y hora actual en zona horaria de Perú (America/Lima, UTC-5)


def normalizar_dni(dni_crudo: str) -> str:
    """Limpia espacios y caracteres de control enviados por teclado o escáner."""
    return dni_crudo.strip()


def es_formato_dni_valido(dni: str) -> bool:
    """Valida que el DNI tenga exactamente 8 dígitos numéricos."""
    return dni.isdigit() and len(dni) == 8


def calcular_minutos_tardanza(hora_entrada: datetime) -> int:
    """Calcula los minutos de tardanza respecto a las 09:00:00 (hora peruana)."""
    limite = hora_entrada.replace(
        hour=HORA_ENTRADA_OFICIAL,
        minute=MINUTO_ENTRADA_OFICIAL,
        second=0,
        microsecond=0
    )
    if hora_entrada > limite:
        return int((hora_entrada - limite).total_seconds() // 60)
    return 0


def tiene_permiso_reporte_general() -> bool:
    """Solicita y valida la clave de autorización para generar el reporte general."""
    print("\n--- AUTORIZACIÓN REQUERIDA PARA REPORTE GENERAL ---")
    intentos_maximos = 3
    for intento in range(1, intentos_maximos + 1):
        clave = input("Ingrese la clave de permiso de RR. HH. / Supervisor: ").strip()
        if clave == CLAVE_REPORTE_GENERAL:
            print("[PERMISO CONCEDIDO] Acceso autorizado al reporte general.")
            return True
        restantes = intentos_maximos - intento
        if restantes > 0:
            print(f"[ACCESO DENEGADO] Clave incorrecta. Intentos restantes: {restantes}.")
        else:
            print("[ACCESO DENEGADO] Se agotaron los intentos permitidos para generar el reporte.")
    return False


def cargar_datos_demostracion():
    """Carga registros de ejemplo (en hora peruana) solo si no existen marcaciones previas."""
    registros_asistencia.extend([
        {
            "dni": "71234567",
            "fecha": "2026-11-02",
            "hora_entrada": datetime(2026, 11, 2, 9, 15, 0, tzinfo=ZONA_PERU),
            "hora_salida": datetime(2026, 11, 2, 17, 15, 0, tzinfo=ZONA_PERU),
            "horas_trabajadas": 8.0,
            "tardanza_minutos": 15,
        },
        {
            "dni": "71234567",
            "fecha": "2026-11-03",
            "hora_entrada": datetime(2026, 11, 3, 8, 55, 0, tzinfo=ZONA_PERU),
            "hora_salida": datetime(2026, 11, 3, 17, 5, 0, tzinfo=ZONA_PERU),
            "horas_trabajadas": 8.17,
            "tardanza_minutos": 0,
        },
        {
            "dni": "72345678",
            "fecha": "2026-11-02",
            "hora_entrada": datetime(2026, 11, 2, 9, 30, 0, tzinfo=ZONA_PERU),
            "hora_salida": datetime(2026, 11, 2, 17, 0, 0, tzinfo=ZONA_PERU),
            "horas_trabajadas": 7.5,
            "tardanza_minutos": 30,
        },
    ])


# ==============================================================================
# BLOQUE 3 — REGISTRO DE ASISTENCIA (ENTRADA / SALIDA)
# Expositor: Persona 3
# Qué explicar: flujo de marcación, validaciones (DNI, domingo, duplicados),
#               cálculo de jornada y guardado en memoria.
# ==============================================================================
def registrar_asistencia():
    ahora_peru = obtener_hora_peru()
    print("\n--- REGISTRO DE ASISTENCIA (HORA PERUANA) ---")
    print(f"Fecha y hora actual (Perú): {ahora_peru.strftime('%Y-%m-%d %H:%M:%S')}")
    print("1. Marcar ENTRADA (Límite oficial: 09:00 a.m.)")
    print("2. Marcar SALIDA")
    tipo_marca = input("Seleccione el tipo de marcación (1 o 2): ").strip()

    if tipo_marca not in ("1", "2"):
        print("[ERROR] Opción no válida. Regresando al menú principal.")
        return

    dni = normalizar_dni(input("Escanee o ingrese el número de DNI (8 dígitos): "))

    if not es_formato_dni_valido(dni):
        print("\n[ERROR] El DNI debe contener exactamente 8 dígitos numéricos.")
        return

    if dni not in trabajadores:
        print(f"\n[ACCESO DENEGADO] El DNI {dni} no se encuentra registrado en la nómina.")
        return

    ahora = obtener_hora_peru()
    fecha_actual = ahora.strftime("%Y-%m-%d")
    dia_semana = ahora.weekday()  # 0: Lunes ... 5: Sábado, 6: Domingo
    nombre_empleado = trabajadores[dni]["nombre"]

    if dia_semana == 6:
        print("\n[AVISO] Hoy es Domingo (Día no laborable). No se registran asistencias.")
        return

    if tipo_marca == "1":
        for reg in registros_asistencia:
            if reg["dni"] == dni and reg["fecha"] == fecha_actual and reg["hora_salida"] is None:
                print(f"\n[ALERTA] {nombre_empleado} ya tiene una ENTRADA abierta hoy sin marcar SALIDA.")
                return

        tardanza_min = calcular_minutos_tardanza(ahora)
        if tardanza_min > 0:
            print(f"\n[TARDANZA DETECTADA] {nombre_empleado} llegó {tardanza_min} min después de las 09:00 a.m")

        nuevo_registro = {
            "dni": dni,
            "fecha": fecha_actual,
            "hora_entrada": ahora,
            "hora_salida": None,
            "horas_trabajadas": 0.0,
            "tardanza_minutos": tardanza_min,
        }
        registros_asistencia.append(nuevo_registro)
        print(f"\n[ÉXITO] ENTRADA registrada | Trabajador: {nombre_empleado} | Hora Perú: {ahora.strftime('%H:%M:%S')}")

    elif tipo_marca == "2":
        registro_activo = None
        for reg in reversed(registros_asistencia):
            if reg["dni"] == dni and reg["fecha"] == fecha_actual and reg["hora_salida"] is None:
                registro_activo = reg
                break

        if registro_activo is None:
            print(f"\n[ERROR] No existe una ENTRADA activa hoy para el DNI {dni}. Marque su entrada primero.")
            return

        if ahora < registro_activo["hora_entrada"]:
            print("\n[ERROR] La hora peruana actual es anterior a la hora de entrada registrada.")
            return

        horas_jornada = round((ahora - registro_activo["hora_entrada"]).total_seconds() / 3600, 2)
        registro_activo["hora_salida"] = ahora
        registro_activo["horas_trabajadas"] = horas_jornada
        print(
            f"\n[ÉXITO] SALIDA registrada | Trabajador: {nombre_empleado} | "
            f"Hora Perú: {ahora.strftime('%H:%M:%S')} | Jornada: {horas_jornada:.2f} h"
        )


# ==============================================================================
# BLOQUE 4 — REPORTES Y MENÚ PRINCIPAL
# Expositor: Persona 4
# Qué explicar: reporte individual, reporte general con descuentos + CSV,
#               bucle while del menú y arranque del programa.
# ==============================================================================
def generar_reporte_por_dni():
    dni_buscado = normalizar_dni(input("\nIngrese el DNI del trabajador a consultar (8 dígitos): "))
    if not es_formato_dni_valido(dni_buscado):
        print("[ERROR] Formato de DNI inválido.")
        return

    if dni_buscado not in trabajadores:
        print("[ERROR] El DNI ingresado no existe en la base de datos.")
        return

    info = trabajadores[dni_buscado]
    print("\n" + "=" * 82)
    print(f"REPORTE DIARIO INDIVIDUAL - {info['nombre'].upper()} (DNI: {dni_buscado})")
    print("=" * 82)
    print(f"{'FECHA':<13} {'ENTRADA':<11} {'SALIDA':<12} {'HORAS':<8} {'TARDANZA':<14}")
    print("-" * 82)

    encontrados = False
    total_horas_dni = 0.0

    for reg in registros_asistencia:
        if reg["dni"] == dni_buscado:
            encontrados = True
            f_str = reg["fecha"]
            e_str = reg["hora_entrada"].strftime("%H:%M:%S") if reg["hora_entrada"] else "Sin marca"
            if reg["hora_salida"]:
                s_str = reg["hora_salida"].strftime("%H:%M:%S")
                h_str = f"{reg['horas_trabajadas']:.2f}h"
                total_horas_dni += reg["horas_trabajadas"]
            else:
                s_str = "Pendiente"
                h_str = "0.00h"

            t_str = f"{reg['tardanza_minutos']} min" if reg["tardanza_minutos"] > 0 else "Puntual"
            print(f"{f_str:<13} {e_str:<11} {s_str:<12} {h_str:<8} {t_str:<14}")

    if not encontrados:
        print("No se encontraron registros de asistencia para este trabajador.")
    else:
        print("-" * 82)
        print(f"Total horas acumuladas registradas: {total_horas_dni:.2f} h / Meta: {info['meta_horas']:.1f} h")
    print("=" * 82)


def generar_reporte_general_y_descuentos():
    if not tiene_permiso_reporte_general():
        return

    if not registros_asistencia:
        print("\n[AVISO] No había registros en memoria; se cargaron datos de prueba para visualización.")
        cargar_datos_demostracion()

    emision_peru = obtener_hora_peru().strftime("%Y-%m-%d %H:%M:%S (PE)")

    print("\n" + "=" * 96)
    print(f"{'REPORTE GENERAL MENSUAL Y CÁLCULO DE DESCUENTOS POR TARDANZA':^96}")
    print(f"{'Generado en hora peruana: ' + emision_peru:^96}")
    print("=" * 96)
    print(
        f"{'DNI':<10} {'TRABAJADOR':<20} {'JORNADAS':<9} {'HORAS':<8} "
        f"{'MIN. TARD.':<11} {'DESCUENTO':<14}"
    )
    print("-" * 96)

    datos_para_csv = []
    total_descuentos = 0.0

    for dni, info in trabajadores.items():
        jornadas = 0
        horas_acum = 0.0
        minutos_tarde_acum = 0

        for reg in registros_asistencia:
            if reg["dni"] == dni:
                if reg["hora_salida"] is not None:
                    jornadas += 1
                    horas_acum += reg["horas_trabajadas"]
                minutos_tarde_acum += reg["tardanza_minutos"]

        monto_descuento = round(minutos_tarde_acum * DESCUENTO_POR_MINUTO_TARDE, 2)
        total_descuentos += monto_descuento
        dscto_formateado = f"S/ {monto_descuento:.2f}"

        print(
            f"{dni:<10} {info['nombre']:<20} {jornadas:<9} {horas_acum:<8.2f} "
            f"{minutos_tarde_acum:<11} {dscto_formateado:<14}"
        )

        datos_para_csv.append([
            dni,
            info["nombre"],
            info["cargo"],
            jornadas,
            round(horas_acum, 2),
            minutos_tarde_acum,
            monto_descuento,
            emision_peru,
        ])

    print("=" * 96)
    print(f"Total descuentos calculados en el reporte: S/ {total_descuentos:.2f}")

    nombre_archivo = "reporte_general_asistencia.csv"
    try:
        with open(nombre_archivo, mode="w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow([
                "DNI", "Nombre", "Cargo", "Jornadas_Completas",
                "Horas_Trabajadas", "Minutos_Tardanza", "Descuento_Soles",
                "Fecha_Hora_Emision_Peru"
            ])
            escritor.writerows(datos_para_csv)
        print(f"[EXPORTACIÓN EXITOSA] El archivo '{nombre_archivo}' ha sido generado correctamente.\n")
    except OSError as e:
        print(f"[ERROR] No se pudo guardar el archivo CSV: {e}\n")


def menu_principal():
    print("==================================================================")
    print("   SISTEMA DE CONTROL DE ASISTENCIA Y GESTIÓN DE INCIDENCIAS      ")
    print("==================================================================")

    while True:
        ahora_peru = obtener_hora_peru().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n--- MENÚ PRINCIPAL | Hora Perú: {ahora_peru} ---")
        print("1. Registrar asistencia (Marcar Entrada / Salida)")
        print("2. Generar reporte individual por DNI")
        print("3. Generar reporte general mensual y descuentos (Requiere permiso)")
        print("4. Salir del sistema")

        opcion = input("\nSeleccione una opción (1-4): ").strip()

        if opcion == "1":
            registrar_asistencia()
        elif opcion == "2":
            generar_reporte_por_dni()
        elif opcion == "3":
            generar_reporte_general_y_descuentos()
        elif opcion == "4":
            print("\nCerrando sistema de asistencia. ¡Hasta luego!")
            break
        else:
            print("[ERROR] Opción no válida. Intente nuevamente.")


if __name__ == "__main__":
    menu_principal()
