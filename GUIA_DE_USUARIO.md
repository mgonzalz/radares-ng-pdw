# Guía de usuario de VIGÍA NG-PDW

Esta guía explica cómo utilizar el simulador sin necesidad de conocimientos de programación.

## 1. ¿Qué hace la aplicación?

VIGÍA simula un entorno en el que funcionan varios radares al mismo tiempo. Cada radar genera pulsos con sus propias características y la aplicación combina todos esos pulsos en una única línea temporal.

Durante la simulación se puede observar:

- La frecuencia de los pulsos.
- Su potencia recibida.
- El ángulo de llegada o AOA.
- El tiempo de llegada de cada pulso.
- Los datos NG-PDW generados en tiempo real.
- El porcentaje aproximado de pulsos perdidos.

Al detener la simulación se genera un archivo CSV que puede abrirse con Excel, LibreOffice Calc u otras herramientas de análisis.

## 2. Cómo iniciar la aplicación

1. Abra la carpeta `radares`.
2. Haga clic con el botón derecho en una zona vacía de la carpeta.
3. Seleccione **Abrir en Terminal** o **Abrir PowerShell aquí**.
4. Copie y ejecute estas dos líneas:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\iniciar.ps1
```

La primera vez puede tardar unos minutos porque se prepara el entorno y se instalan los componentes necesarios.

Cuando termine, el navegador abrirá automáticamente esta dirección:

<http://127.0.0.1:8000>

No cierre la ventana de PowerShell mientras esté utilizando la aplicación.

## 3. Pantalla principal

La pantalla está dividida en tres zonas:

### Panel izquierdo

Permite gestionar el escenario y sus emisores radar.

### Zona central

Contiene las pestañas **Monitor**, **Configuración** y **Datos NG-PDW**.

### Barra inferior

Permite elegir la velocidad, iniciar la simulación y detenerla.

## 4. Escenario inicial

Al abrir la aplicación aparece un escenario de demostración con tres emisores:

- Vigilancia Alfa.
- Hopper Bravo.
- Stagger Eco.

Puede iniciar directamente esta demostración pulsando **Iniciar simulación**.

## 5. Crear un escenario

1. Pulse el botón **+** situado junto al título **Escenario**.
2. Escriba un nombre para el escenario.
3. Añada una descripción si lo desea.
4. Añada los emisores radar necesarios.
5. Pulse **Guardar JSON**.

El escenario quedará disponible en el selector **Biblioteca** para utilizarlo posteriormente.

## 6. Añadir y configurar un emisor

Pulse el botón **+** situado junto a **Emisores**. Después seleccione el emisor creado para abrir la pestaña de configuración.

### Identificación

- **TrackID:** número único que identifica al radar. No puede repetirse dentro del escenario.
- **Nombre:** nombre descriptivo del emisor.
- **Color:** color con el que aparecerá en las gráficas.
- **Tipo:** comportamiento general del radar.

Los tipos disponibles son:

- **Fixed:** utiliza valores fijos.
- **Diversity:** introduce variaciones en sus pulsos.
- **Hopping:** cambia entre varias frecuencias.
- **Stagger:** utiliza una secuencia de intervalos PRI.
- **LPI/FMCW:** aproximación pulsada de señales avanzadas con modulación interna.

### Frecuencia

- **Central:** frecuencia principal del radar en MHz.
- **BW instantáneo:** ancho de banda instantáneo en MHz.
- **Secuencia hopping:** frecuencias entre las que saltará el radar, separadas por comas. Por ejemplo: `2900, 3050, 3200`.
- **Pulsos por dwell:** cantidad de pulsos emitidos antes de cambiar de frecuencia.
- **Canal RF:** canal de recepción asociado al pulso.

### Temporización

- **Tipo PRI:** indica si el intervalo entre pulsos es fijo, variable, stagger o dwell & switch.
- **PRI:** intervalo normal entre pulsos, expresado en microsegundos.
- **PRI mínimo y máximo:** límites utilizados cuando se selecciona Jitter.
- **Patrón stagger:** secuencia de PRI separada por comas. Por ejemplo: `800, 950, 1100`.

### Pulso e intra-pulso

- **Modo PW:** ancho de pulso fijo, dentro de un rango o seleccionado de un conjunto.
- **PW:** duración del pulso en microsegundos.
- **PW mínimo y máximo:** límites utilizados en el modo rango.
- **Opciones PW:** conjunto de duraciones separadas por comas.
- **IPM:** tipo de modulación interna, por ejemplo LFM, NLFM o PSK.
- **Slope:** pendiente de frecuencia del pulso.
- **Chip rate:** tasa de chips para modulaciones codificadas.

### Antena

- **Periodo de escaneo:** tiempo necesario para completar una vuelta.
- **Ancho de haz:** anchura del haz de antena en grados.
- **AOA:** dirección desde la que llega la señal.
- **Amplitud base:** potencia base recibida en dBm.
- **Array AESA:** indica que el radar utiliza una antena AESA.
- **Coherente:** indica que mantiene coherencia entre pulsos.

Los botones **Duplicar** y **Eliminar** permiten copiar o retirar el emisor seleccionado.

## 7. Guardar, cargar e importar escenarios

### Guardar

Pulse **Guardar JSON** después de configurar el escenario.

### Cargar

Seleccione un escenario guardado utilizando el desplegable **Biblioteca**.

### Importar

Pulse **Importar** y seleccione un archivo de escenario con extensión `.json`.

## 8. Iniciar la simulación

1. Compruebe que existe al menos un emisor.
2. Seleccione la velocidad en la barra inferior.
3. Pulse **Iniciar simulación**.

Mientras la simulación está activa, los emisores quedan bloqueados. Esto es intencionado: cambiar sus parámetros a mitad de una sesión rompería la coherencia temporal de los datos.

Las velocidades superiores a `×1` hacen que el tiempo simulado avance más rápidamente que el tiempo real.

## 9. Interpretar el monitor

En la parte superior se muestran cuatro indicadores:

- **Pulsos recibidos:** cantidad de PDW aceptados por el receptor simulado.
- **Tiempo simulado:** tiempo recorrido dentro del escenario.
- **Pérdida:** porcentaje de pulsos que no han sido recibidos. Su valor esperado es aproximadamente un 2 %.
- **Emisores activos:** cantidad de radares del escenario.

Las gráficas muestran:

- **Frecuencia / TOA:** evolución de la frecuencia de cada radar a lo largo del tiempo.
- **Amplitud:** variación de la potencia recibida.
- **Cobertura angular:** dirección AOA de los emisores.

La tabla **Traza en vivo** contiene los últimos pulsos recibidos.

## 10. Detener y descargar los resultados

1. Pulse **Detener y cerrar CSV**.
2. Abra la pestaña **Datos NG-PDW**.
3. Pulse **Descargar CSV**.

Es importante detener la simulación antes de descargar el archivo. De esta forma se garantiza que todos los datos pendientes han sido escritos correctamente.

Los archivos también se guardan automáticamente en:

```text
data\exports
```

El nombre incluye el escenario y la fecha de creación, por ejemplo:

```text
ng_pdw_Estrecho_Norte_20260620T212904Z.csv
```

## 11. Abrir el CSV en Excel

1. Abra Excel.
2. Seleccione **Datos > Desde texto/CSV**.
3. Elija el archivo generado.
4. Compruebe que la codificación seleccionada sea UTF-8.
5. Pulse **Cargar**.

Cada fila representa un PDW recibido y cada columna contiene uno de sus parámetros.

## 12. Cerrar la aplicación

1. Detenga primero la simulación desde la página.
2. Vuelva a la ventana de PowerShell.
3. Pulse `Ctrl+C`.
4. Ya puede cerrar PowerShell y el navegador.

## 13. Solución de problemas

### La página no se abre

Abra manualmente <http://127.0.0.1:8000> y compruebe que la ventana de PowerShell siga abierta.

### La página aparece vacía o desactualizada

Pulse `Ctrl+F5` en el navegador para hacer una recarga completa.

### No aparecen datos

Compruebe lo siguiente:

- Existe al menos un emisor.
- Ha pulsado **Iniciar simulación**.
- El indicador superior muestra **Generando en vivo**.
- La ventana de PowerShell no muestra un error.

### El botón de descarga está desactivado

Pulse primero **Detener y cerrar CSV**.

### PowerShell impide ejecutar el script

Ejecute de nuevo:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\iniciar.ps1
```

Este permiso sólo afecta a la ventana actual de PowerShell.

### El puerto 8000 está ocupado

Puede iniciar la aplicación en otro puerto:

```powershell
.\iniciar.ps1 -Puerto 8080
```

En ese caso la página se abrirá en <http://127.0.0.1:8080>.

## 14. Nota sobre LPI/FMCW

El modo LPI/FMCW de esta aplicación genera una representación pulsada con campos avanzados como pendiente y modulación intra-pulso. Según el documento técnico, las señales continuas FMCW puras deben describirse mediante NG-CDW y no mediante NG-PDW.

## 15. Cómo simula el programa los radares

La aplicación no reproduce físicamente una onda de radio ni transmite ninguna señal. Su función es crear una representación matemática de los pulsos que recibiría un sistema ESM.

Por cada pulso detectado se genera un registro NG-PDW con información como el tiempo de llegada, la frecuencia, la duración, la potencia y el ángulo de llegada.

### 15.1 Una copia fija del escenario

Cuando se pulsa **Iniciar simulación**, el backend Python realiza una copia completa del escenario y de todos sus emisores.

La simulación trabaja únicamente con esa copia. Por este motivo la interfaz bloquea los parámetros durante la ejecución: un cambio en el PRI, la frecuencia o la antena a mitad de la sesión produciría una traza temporal incoherente.

### 15.2 Un reloj independiente para cada radar

Cada emisor dispone de su propio reloj virtual. Este reloj conserva:

- El instante en el que debe producirse su siguiente pulso.
- La cantidad de pulsos que ha generado.
- El dwell en el que se encuentra.
- La posición actual dentro de sus patrones PRI, PW o hopping.

Por ejemplo, un radar puede generar un pulso cada 800 microsegundos y otro cada 1.200 microsegundos. Los dos avanzan de manera independiente.

### 15.3 Cómo se mezclan los pulsos

El simulador mantiene una cola ordenada con el próximo pulso de cada radar. Siempre procesa primero el pulso cuyo tiempo de llegada sea menor.

Después calcula la siguiente emisión de ese mismo radar y vuelve a introducirla en la cola. El proceso se repite continuamente.

Un ejemplo simplificado sería:

```text
Radar A:  0 ───── 800 ───── 1600 ───── 2400 µs
Radar B:  0 ─────── 1200 ─────── 2400 µs

Salida:   0 A, 0 B, 800 A, 1200 B, 1600 A, 2400 A, 2400 B
```

Así se obtiene un único escenario electromagnético en el que los pulsos de todos los emisores aparecen entrelazados y ordenados por TOA.

### 15.4 Cálculo del PRI

El PRI determina cuánto tiempo transcurre hasta el siguiente pulso.

- **Fijo:** siempre se utiliza el valor configurado en PRI.
- **Jitter:** se elige aleatoriamente un valor entre PRI mínimo y PRI máximo.
- **Stagger:** se recorren en orden los valores del patrón. Al llegar al último se vuelve al primero.
- **Dwell & switch:** conserva el PRI configurado y utiliza el contador de dwell para representar agrupaciones de pulsos.

El valor elegido se convierte de microsegundos a nanosegundos y se suma al reloj del emisor para obtener el siguiente TOA.

### 15.5 Cálculo de la frecuencia

La frecuencia depende del tipo de radar:

- **Fixed:** conserva siempre la frecuencia central.
- **Diversity:** introduce una variación aleatoria dentro del ancho de banda configurado.
- **Hopping:** utiliza una frecuencia durante el número indicado de pulsos por dwell y después pasa a la siguiente frecuencia de la lista.
- **LPI/FMCW:** desplaza progresivamente la frecuencia dentro del ancho de banda para representar un barrido simplificado.

Cuando una secuencia termina, vuelve a comenzar desde el primer valor.

### 15.6 Cálculo del ancho de pulso

El ancho de pulso o PW se calcula según el modo seleccionado:

- **Fijo:** utiliza siempre el mismo PW.
- **Rango:** selecciona un valor aleatorio entre el mínimo y el máximo.
- **Conjunto:** recorre las opciones de PW configuradas.

El CSV conserva tanto el PW del pulso actual como los valores mínimo y máximo del patrón completo.

### 15.7 Simulación de la antena

La antena gira virtualmente durante el periodo de escaneo configurado. El programa compara la dirección instantánea del haz con el AOA del emisor.

La potencia se modela mediante un haz gaussiano:

- Cuando el centro del haz apunta hacia el emisor, la potencia recibida es máxima.
- Al alejarse del centro, la potencia disminuye suavemente.
- Cuanto menor sea el ancho de haz, más rápida será la caída de potencia.

También se añade una pequeña variación aleatoria para evitar una señal artificialmente perfecta. La potencia final se limita al rango NG-PDW de −90 a +10 dBm.

Esta variación periódica es la que se observa en la gráfica de amplitud.

### 15.8 Simulación de la pérdida de pulsos

Antes de registrar cada pulso, el programa genera una decisión aleatoria con una probabilidad de pérdida del 2 %.

Si el pulso se pierde:

- Se incrementa el contador de pérdidas.
- No se envía a la tabla en vivo.
- No se escribe como pulso recibido en el CSV.
- El reloj del radar continúa avanzando normalmente.

Por esta razón el porcentaje mostrado no será siempre exactamente 2 %. En sesiones cortas puede variar bastante; en sesiones largas tenderá a aproximarse al 2 %.

### 15.9 Creación del registro NG-PDW

Cuando un pulso no se pierde, el backend reúne sus parámetros y crea una fila NG-PDW. Entre otros, calcula:

- `TOA_ns`: tiempo de llegada desde el inicio de la simulación.
- `TrackID`: radar al que pertenece el pulso.
- `Freq_MHz`: frecuencia instantánea.
- `BW_inst_MHz`: ancho de banda instantáneo.
- `PA_dBm`: potencia recibida tras aplicar el patrón de antena.
- `SNR_dB`: relación señal-ruido estimada.
- `PW_us` y `PRI_us`: duración y separación del pulso.
- `AOA_deg`: ángulo de llegada.
- `ChannelID`: canal RF asociado.
- `IPM_Type`, `Slope_MHzPerUs` y `ChipRate_Mcps`: modulación intra-pulso.
- Parámetros derivados de PRI, dwell y diversidad.
- Periodo, tasa de escaneo y ancho de haz de la antena.
- Indicadores de validez, coherencia, clipping y pérdida.

La marca `TimestampGPS_ns` se obtiene sumando el TOA a la fecha y hora UTC en la que comenzó la sesión.

### 15.10 Envío de datos a la pantalla

Los PDW se agrupan en pequeños lotes y se envían al navegador mediante una conexión WebSocket. Esta conexión permite actualizar las gráficas y las tablas sin recargar la página.

Para mantener la interfaz fluida, el navegador conserva únicamente una ventana reciente de datos para las visualizaciones. El archivo CSV no tiene esa limitación y recibe todos los pulsos válidos de la sesión.

### 15.11 Escritura del CSV

Al comenzar la simulación se crea un único archivo CSV para la sesión. Cada nuevo PDW válido se añade inmediatamente a ese archivo.

Al pulsar **Detener y cerrar CSV**:

1. Se detiene la generación de nuevos pulsos.
2. Se escriben los datos pendientes.
3. Se cierra correctamente el archivo.
4. Se habilita su descarga desde la interfaz.

### 15.12 Velocidad de simulación

La velocidad modifica la relación entre el tiempo real y el tiempo virtual:

- `×0.5`: medio segundo simulado por cada segundo real.
- `×1`: tiempo simulado y real avanzan al mismo ritmo.
- `×5`: cinco segundos simulados por cada segundo real.
- `×20`: veinte segundos simulados por cada segundo real.

La velocidad no cambia los parámetros de los radares. Únicamente hace que el motor recorra la línea temporal más deprisa o más despacio.

## 16. Resumen del proceso interno

El recorrido completo de cada pulso es el siguiente:

```text
Configuración del emisor
          ↓
Cálculo del siguiente PRI y TOA
          ↓
Selección de frecuencia y PW
          ↓
Cálculo de antena, potencia y SNR
          ↓
Aplicación de la probabilidad de pérdida
          ↓
Creación del registro NG-PDW
          ↓
Envío a la interfaz y escritura en el CSV
```

Cada emisor repite este proceso con su propio reloj. La cola temporal común se encarga de combinar todos los resultados en el orden correcto.
