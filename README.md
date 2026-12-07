# Sistema de control de asistencia

Programa de consola en Python para registrar entradas/salidas de trabajadores, consultar reportes individuales y generar un reporte general con descuentos por tardanza (exportado a CSV).

## Objetivo del proyecto

Facilitar el control de asistencia de los trabajadores mediante un programa desarrollado en Python que permita registrar los horarios de entrada y salida, identificar tardanzas y generar reportes.

## Alcance del sistema

- Registro de asistencia de los trabajadores.
- Consulta del historial individual mediante el DNI.
- Cálculo de descuentos por tardanza.
- Generación de reportes generales en formato CSV.

## Requisitos

- **Python 3.15** (o superior)
- Windows (PowerShell)
- Solo biblioteca estándar (`csv`, `datetime`); no hay dependencias externas

## Cómo levantar el programa

### 1. Ir a la carpeta del proyecto

```powershell
cd C:\Users\Admin\Documents\UPC\PROGRA\Final
```

### 2. Crear el entorno virtual (solo la primera vez)

Si aún no existe `.venv`:

```powershell
py -3.15 -m venv .venv
```

Si `py` no está disponible, usa la ruta del instalador:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python315\python.exe" -m venv .venv
```

### 3. Activar el entorno virtual

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación, ejecuta una vez:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 4. Ejecutar

```powershell
python main.py
```

## Uso del menú

1. **Registrar asistencia** — marcar entrada (límite 09:00) o salida (estándar 17:00)
2. **Reporte individual por DNI** — historial de un trabajador
3. **Reporte general y descuentos** — resumen mensual y archivo `reporte_general_asistencia.csv`
4. **Salir**

DNIs de prueba incluidos:

| DNI      | Nombre           | Cargo      |
|----------|------------------|------------|
| 71234567 | Carlos Mendoza   | Operario   |
| 72345678 | María Fernández  | Asistente  |
| 73456789 | Luis Torres      | Supervisor |
| 74567890 | Ana Rojas        | Analista   |

## Notas

- El CSV se genera al usar la opción 3; no hace falta versionarlo.
- Las asistencias viven en memoria mientras corre el programa; al cerrarlo se pierden (salvo el CSV ya exportado).
