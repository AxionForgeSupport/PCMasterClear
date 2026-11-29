# PC Master Clear 1.0.21: qué hace y cómo se usa

**Programa:** `dist\PC Master Clear <versión>.exe`, por ejemplo `PC Master Clear 1.0.21.exe` (un solo archivo, no necesita instalarse).
Funciona 100% sin internet, sin anuncios y sin enviar nada a ningún lado.

Al abrirlo, el programa explica por qué necesita permisos de administrador. Presiona **Continuar** y, cuando Windows pregunte, responde **Sí**. Si cierras ese aviso sin dar permiso, el programa no se abre.

## Los módulos (menú de la izquierda)

Al final del menú está **Manual de usuario**, que explica todo esto dentro del programa.

**1. Limpieza (pantalla principal)**
Presiona **Analizar**: verás cada categoría con su tamaño y, arriba, el total que puedes liberar. Marca o desmarca las casillas. Con "Ver lista" ves cada archivo. Al presionar **Limpiar** aparece la lista exacta de lo que se borrará, y solo se borra si confirmas. Antes de borrar, el programa crea un punto de restauración. Mientras limpia verás una barra de progreso y un registro en vivo. Al final aparece un resumen con el espacio que se liberó.
- Vienen marcadas por defecto las categorías seguras: temporales, Papelera, caché de navegadores, restos de Windows Update, registros, volcados, miniaturas, sombreadores, Optimización de entrega e informes de errores.
- También limpia la caché de Steam, Discord, Spotify, Zoom, Teams, Office, OneDrive, la Tienda de Windows y los archivos temporales de internet. Solo caché: nunca juegos, partidas, mensajes, música sin conexión, grabaciones, sesiones ni documentos.
- Vienen desmarcadas (⚠) las delicadas: Prefetch, cookies, archivo de hibernación, Windows.old y DISM. Si marcas una con ⚠, tienes que confirmar que entiendes lo que hace.
- Si un archivo está en uso, se salta y queda anotado. El programa nunca cierra tus programas.

**2. Disco:** muestra qué carpetas ocupan más espacio y los 100 archivos más grandes. Puedes abrir la ubicación de un archivo o borrarlo de uno en uno. Lo que borras se envía a la Papelera. Los archivos de Windows y de los programas instalados están bloqueados.

**3. Duplicados:** busca archivos idénticos comparando su contenido. Por defecto busca solo en Descargas, y puedes agregar más carpetas. "Marcar copias extra" deja la copia más antigua de cada grupo. El programa no te deja borrar todas las copias de un archivo. Lo borrado va a la Papelera.

**4. Inicio:** muestra los programas que arrancan con Windows, con su impacto y lo que hace cada uno. "Desactivar" funciona igual que en el Administrador de tareas: no borra nada y lo puedes volver a activar.

**5. Apps:** muestra los programas instalados, del más pesado al más liviano, con un buscador. "Desinstalar" abre el desinstalador normal de ese programa. Puedes seleccionar varios a la vez con Ctrl+clic o Mayús+clic: el programa muestra la lista completa y pide confirmación, luego abre el desinstalador de cada uno, en orden y de uno en uno (la barra de estado dice, por ejemplo, "Desinstalando 2 de 5: ..."). Si uno se cancela o falla, sigue con los demás; al final muestra un resumen de cuáles se desinstalaron y cuáles quedaron, y busca los residuos solo de los que sí se desinstalaron.

**Residuos tras desinstalar (en Apps):** cuando el desinstalador termina, el programa busca automáticamente lo que esa app dejó: carpetas en Archivos de programa, AppData y ProgramData, carpetas con su nombre en Documentos, y accesos directos huérfanos en el Escritorio y en el menú Inicio. Después te muestra la lista con casillas (todas marcadas) y el total. Puedes desmarcar lo que quieras conservar y presionar "Eliminar seleccionados". Antes de borrar te pide confirmación y crea un punto de restauración. Lo eliminado se envía a la Papelera y queda anotado en el Historial. Con el botón "Buscar residuos" puedes hacer lo mismo con una app que desinstalaste antes. El programa nunca marca carpetas genéricas o compartidas (Microsoft, Windows, Common Files, Google, NVIDIA, etc.) ni carpetas de otros programas que siguen instalados, y no toca el registro de Windows.

**Apps de Windows:** debajo de Apps en el menú. Muestra las apps de la Microsoft Store instaladas para tu usuario, ordenadas por nombre, con buscador, editor, versión y tamaño. Las apps críticas del sistema (Microsoft Store, barra de tareas y menú Inicio, Seguridad de Windows, librerías como VCLibs, UI.Xaml o .NET) no aparecen nunca. Las que son de Windows aparecen marcadas como "Sistema" y piden una confirmación extra. "Desinstalar" pide confirmación y quita la app solo para tu usuario (se puede reinstalar desde la Tienda). También puedes seleccionar varias apps y desinstalarlas todas seguidas con una sola confirmación (las de "Sistema" siguen pidiendo la confirmación extra); al final verás un resumen. Luego busca sus residuos, igual que con los programas clásicos. Todo queda en el Historial.

**6. Restauración:** muestra tus puntos de restauración. Puedes crear uno nuevo o borrar los viejos (el más reciente siempre se conserva). También tiene un botón para abrir "Restaurar sistema" de Windows.

**7. Historial:** muestra cada limpieza con su fecha, el espacio liberado y lo que se borró. El registro detallado de cada archivo se guarda en `C:\ProgramData\PCMasterClear\registros`.

## Configuración (idioma y tema)
Abajo del todo en el menú, separado por una línea, está **⚙ Configuración**. Ahí eliges:
- **Idioma:** Español o English. Al cambiarlo, todo el programa cambia de inmediato, incluido el Manual.
- **Tema:** Modo oscuro o Modo claro. Al cambiarlo, todo el programa cambia de inmediato.
- **Mostrar aviso de permisos de administrador:** viene encendido. Si lo apagas (o marcas "No mostrar de nuevo" en el aviso al abrir), el programa ya no muestra esa explicación y Windows pide el permiso directamente. Esto no cambia la seguridad: se sigue creando el punto de restauración y siempre verás la lista antes de borrar.

Los ajustes se guardan en `C:\ProgramData\PCMasterClear\configuracion.json` (o en `%LOCALAPPDATA%\PCMasterClear` si no hay permiso) y se mantienen al volver a abrir el programa.

## Limpieza programada
Sirve para que PC Master Clear limpie sola, en el horario que elijas, sin abrir el programa.

- **Dónde se activa:** en **⚙ Configuración**, en la tarjeta «Limpieza programada». Enciende el interruptor, elige la frecuencia y presiona **Guardar**. Al guardar, el programa crea (o actualiza) la tarea de Windows «PC Master Clear - Limpieza programada». Si la apagas y guardas, la tarea se borra. Para programarla hace falta abrir el programa como administrador.
- **Frecuencia:** Diaria, Semanal (eliges el día de la semana) o Mensual (eliges el día del mes, del 1 al 28). En todos los casos eliges la hora y los minutos.
- **Categorías:** solo aparecen las 18 seguras, para limpiar sin nadie delante: temporales de Windows y de aplicaciones, Prefetch, Papelera, caché de navegadores, logs, miniaturas, caché de sombreadores, Optimización de entrega, informes de errores, caché de Steam, Discord, Spotify, Zoom, Teams, la Tienda, OneDrive, temporales de internet y caché de Office. Nunca se limpian solas las cookies, el archivo de hibernación, las instalaciones antiguas de Windows ni DISM.
- **Qué pasa a la hora programada:** el programa se abre solo, en silencio y sin ventana. Antes de borrar crea un punto de restauración, igual que la limpieza normal; si no puede crearlo, no borra nada. Limpia solo las categorías que marcaste. Si un navegador está abierto, se salta su caché. No muestra ningún diálogo y se cierra al terminar.
- **Historial:** el resultado queda en el Historial como «Limpieza programada», con el espacio liberado, lo borrado y lo saltado, para que lo revises después.
- **Solo con la sesión abierta:** la tarea corre solo cuando tu sesión de Windows está iniciada. Si cierras sesión o la PC está apagada a esa hora, no se limpia.

## Donación
El programa es gratis. Si quieres apoyar el proyecto, puedes invitarme un cafecito: el botón **Donar para el cafecito** está en el menú lateral, siempre visible, y también en **⚙ Configuración**, en la tarjeta «Apoyar el proyecto». Los dos abren https://paypal.me/ErickTavares en tu navegador. La donación es voluntaria.

## Privacidad
En **⚙ Configuración**, en la tarjeta «Privacidad», está el botón **Ver política de privacidad**. Muestra el texto completo de la política (o su resumen en inglés, si el programa está en inglés). La misma política está en el archivo `PRIVACY.md` del repositorio.

## Si la Protección del sistema está apagada
Si la Protección del sistema está apagada en C:, Windows no puede crear el punto de restauración. En ese caso el programa te muestra un aviso claro con dos botones: **Activar la Protección del sistema** (la activa, crea el punto y sigue con la limpieza) o **Cancelar** (no se borra nada). Si prefieres no activarla, hay una opción para limpiar sin punto de restauración. Para usarla tienes que marcar una casilla y presionar "Entiendo los riesgos, limpiar sin punto de restauración". Si el punto falla por otro motivo, el programa lo explica en palabras simples.

## Qué NUNCA toca
Documentos, Escritorio, Imágenes, Videos, Música, Descargas, la carpeta de tu usuario, Archivos de programa ni nada de Windows que esté fuera de las rutas de limpieza. Tampoco limpia el registro de Windows. Además, nunca sigue accesos directos ni enlaces de carpetas.

## Pruebas
En la carpeta `tests\` hay pruebas automáticas que no borran nada real: `test_residuos.py`, `test_apps_windows.py`, `test_limpieza_programas.py` y `test_rendimiento.py`. Se ejecutan con `python tests\<nombre>.py`.

## Para volver a compilar
Ejecuta `build.ps1` (necesita Python con customtkinter y PyInstaller). El código está en `src\`.
