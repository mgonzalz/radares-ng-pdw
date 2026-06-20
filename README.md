# VIGÍA · Simulador NG‑PDW

Aplicación interactiva con backend Python/FastAPI y frontend web sin proceso de compilación. Genera y entrelaza en tiempo real PDW de múltiples emisores, modela pérdida del 2 %, haz gaussiano y escaneo mecánico, guarda escenarios JSON y produce un único CSV UTF‑8 por sesión.

## Puesta en marcha

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

Abrir <http://127.0.0.1:8000>. Para verificar el motor:

```powershell
pytest -q
```

Los escenarios se guardan en `data/scenarios` y las sesiones cerradas en `data/exports`. Durante una simulación, el backend trabaja con una copia inmutable del escenario y rechaza cambios persistentes.

## Nota técnica

Los campos CSV siguen las cinco tablas NG‑PDW 5.7 del documento adjunto. El modo `LPI/FMCW` ofrece una aproximación pulsada con campos intra‑pulso (slope/IPM); para una señal continua pura el documento prescribe NG‑CDW, fuera del alcance de este exportador NG‑PDW.

