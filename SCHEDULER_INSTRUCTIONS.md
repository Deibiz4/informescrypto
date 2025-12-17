# Programador de Tareas (Windows) — Ejecutar informe diario

Opciones rápidas para programar la ejecución diaria del informe en Windows.

1) Ejecutar una vez desde PowerShell (prueba):

```powershell
# Desde la raíz del proyecto
.\.venv\Scripts\python.exe report_builder.py
```

2) Crear una tarea programada (ejecuta diariamente a las 08:00):

Abre PowerShell como administrador y ejecuta:

```powershell
$action = '"' + (Resolve-Path .\.venv\Scripts\python.exe) + '" "' + (Resolve-Path report_builder.py) + '"'
# Ejecutar a las 08:00 todos los días
schtasks /Create /SC DAILY /TN "InformesCrypto_Diario" /TR $action /ST 08:00 /F
```

Si prefieres usar el script `run_daily_report.ps1` (incluye logging):

```powershell
schtasks /Create /SC DAILY /TN "InformesCrypto_Diario" /TR "powershell -NoProfile -ExecutionPolicy Bypass -File \"<ruta_al_repo>\run_daily_report.ps1\"" /ST 08:00 /F
```

3) Notas
- Asegúrate de que la tarea use un usuario con permisos y rutas correctas.
- Si tu entorno requiere activar variables de entorno (por ejemplo `.env`), `report_builder.py` ya carga `.env` mediante `python-dotenv`.
- Para enviar el resultado por Telegram/Discord, crea un wrapper que llame a `report_builder.py` y luego use la API para enviar el archivo `reports\crypto_report_*.md`.
