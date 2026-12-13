# PC Master Clear 1.0.66: qué hace y cómo se usa

**Programa:** se instala con `PC Master Clear Setup <versión>.exe` en `C:\Program Files (x86)\PC Master Clear\` (el programa es `PC Master Clear.exe` más la carpeta `_internal`). Desde la v1.0.31 ya no es un solo archivo: al compilar queda la carpeta `dist\PC Master Clear <versión>\`, que también se puede abrir sin instalar si se copia completa.
Funciona 100% en local, sin anuncios y sin telemetría. Lo único que usa internet es la búsqueda de actualizaciones en GitHub (ver «Actualizaciones»), que no envía ningún dato personal.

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

**5. Apps:** muestra los programas instalados, del más pesado al más liviano, con un buscador. Cada fila tiene una **casilla**: marca uno o varios programas y presiona **Desinstalar seleccionados (n)** (el número cuenta cuántos llevas marcados). **Seleccionar todo** y **Quitar selección** ayudan. Ctrl+clic y Mayús+clic también sirven para elegir varios: las casillas se marcan igual. El programa muestra la lista completa y pide confirmación, luego abre el desinstalador de cada uno, en orden y de uno en uno (la barra de estado dice, por ejemplo, "Desinstalando 2 de 5: ..."). Si uno se cancela o falla, sigue con los demás; al final muestra un resumen de cuáles se desinstalaron y cuáles quedaron, con el motivo de cada uno, y busca los residuos solo de los que sí se desinstalaron.

**Desinstalación robusta (v1.0.22):**
- Antes de abrir el desinstalador, comprueba que su archivo exista. Si el programa está abierto, pregunta si lo cierra: «Sí, cerrarlo» lo cierra con cuidado (primero pide el cierre normal y, si no se cierra en unos segundos, lo cierra a la fuerza) y «No, seguir igual» sigue sin cerrarlo.
- Después de que el desinstalador termina, el programa espera hasta **3 minutos** a que el programa salga del registro de Windows (algunos desinstaladores lo quitan con retraso). Si sigue registrado, muestra el **motivo real**: «no existe el archivo…», «el desinstalador terminó, pero el programa sigue registrado…» o «no se pudo abrir el desinstalador».
- Diálogo con **Reintentar** (hasta 3 intentos en total) y **Cancelar**.
- Después de 2 fallos aparece **Forzar desinstalación**, con una advertencia y una confirmación. Solo borra la entrada exacta de ese programa en el registro, su carpeta de instalación (va a la Papelera) y sus accesos directos a esa carpeta. No ejecuta el desinstalador del programa, así que sus archivos sueltos pueden quedar. Solo se ofrece si la carpeta pasa el chequeo de seguridad: nunca Windows, la carpeta del perfil ni sus padres, Documentos, Escritorio o Descargas, la raíz de Archivos de programa, ProgramData o AppData, ni carpetas de otros usuarios. Cada forzado queda en el Historial como «Desinstalación forzada».

**Residuos tras desinstalar (en Apps):** cuando el desinstalador termina, el programa busca automáticamente lo que esa app dejó: carpetas en Archivos de programa, AppData y ProgramData, carpetas con su nombre en Documentos, y accesos directos huérfanos en el Escritorio y en el menú Inicio. Después te muestra la lista con casillas (todas marcadas) y el total. Puedes desmarcar lo que quieras conservar y presionar "Eliminar seleccionados". Antes de borrar te pide confirmación y crea un punto de restauración. Lo eliminado se envía a la Papelera y queda anotado en el Historial. Con el botón "Buscar residuos" puedes hacer lo mismo con una app que desinstalaste antes. El programa nunca marca carpetas genéricas o compartidas (Microsoft, Windows, Common Files, Google, NVIDIA, etc.) ni carpetas de otros programas que siguen instalados. Desde la v1.0.57 también busca claves huérfanas en el registro de Windows (ver «Residuos también en el registro de Windows»); fuera de eso, el programa no toca el registro.

**Apps de Windows:** debajo de Apps en el menú. Muestra las apps de la Microsoft Store instaladas para tu usuario, ordenadas por nombre, con buscador, editor, versión y tamaño. Las apps críticas del sistema (Microsoft Store, barra de tareas y menú Inicio, Seguridad de Windows, librerías como VCLibs, UI.Xaml o .NET) no aparecen nunca. Las que son de Windows aparecen marcadas como "Sistema" y piden una confirmación extra. "Desinstalar" pide confirmación y quita la app solo para tu usuario (se puede reinstalar desde la Tienda). Cada app tiene una casilla: marca varias y presiona "Desinstalar seleccionados (n)" para quitarlas todas con una sola confirmación (las de "Sistema" siguen pidiendo la confirmación extra); al final verás un resumen. "Seleccionar todo" y "Quitar selección" ayudan. Esta pantalla no usa el desinstalador de Windows, así que no tiene reintentos ni "Forzar". Luego busca sus residuos, igual que con los programas clásicos. Todo queda en el Historial.

**6. Restauración:** muestra tus puntos de restauración. Puedes crear uno nuevo o borrar los viejos (el más reciente siempre se conserva). También tiene un botón para abrir "Restaurar sistema" de Windows.

**7. Historial:** muestra cada limpieza con su fecha, el espacio liberado y lo que se borró. El registro detallado de cada archivo se guarda en `C:\ProgramData\PCMasterClear\registros`.

## Configuración (idioma y tema)
En el menú (en el tema Oscuro, abajo del todo y separado por una línea) está **⚙ Configuración**. Ahí eliges:
- **Idioma:** Español o English. Al cambiarlo, todo el programa cambia de inmediato, incluido el Manual.
- **Tema:** Modo oscuro, Modo claro, Glass, Medianoche o Atardecer. Cada tema tiene sus colores y su propio menú (ver «Cinco temas, cada uno con su navegación»). Al cambiarlo, todo el programa cambia de inmediato.
- **Actualizaciones:** botón **Buscar actualizaciones** (ver la sección «Actualizaciones»).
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

## Actualizaciones (v1.0.25)
Ya no hace falta entrar a GitHub para actualizar: el programa avisa solo y se actualiza con un botón.

- **Al abrir:** un segundo y medio después de que aparece la ventana, el programa pregunta en segundo plano a GitHub cuál es la última versión publicada (`https://api.github.com/repos/AxionForgeSupport/PCMasterClear/releases/latest`, con un máximo de 10 segundos de espera). Compara el número de la release (`v1.0.25`, sin la «v») con la versión instalada, número por número (1.0.25 es mayor que 1.0.24, y 1.0.10 es mayor que 1.0.9). La ventana nunca espera por esto. Si no hay internet, si GitHub no responde o si la respuesta viene mal, no pasa nada y no sale ningún aviso.
- **Aviso en el menú lateral:** si hay una versión más nueva, debajo de «versión X» aparece el botón verde **Actualizar a la X.Y.Z**. Si ya estás en la última, no aparece nada.
- **En Configuración:** la tarjeta «Actualizaciones» tiene el botón **Buscar actualizaciones**, que hace la misma revisión a mano. Debajo dice «Estás en la última versión.», «Hay una nueva versión X.Y.Z disponible.» o, si falló, «No se pudo comprobar si hay actualizaciones. Revisa tu conexión.». Cuando hay una versión nueva, al lado aparece también el botón **Actualizar a la X.Y.Z**.
- **Al pulsar «Actualizar a la X.Y.Z»** (en el menú o en Configuración): descarga el instalador de esa release (`PC.Master.Clear.Setup.<versión>.exe`) a la carpeta temporal de Windows (`%TEMP%`). Mientras descarga, los dos botones quedan deshabilitados y dicen «Descargando… 45%». Al terminar, comprueba que el archivo pese exactamente lo que dice GitHub. Si no coincide, o si se cortó la descarga, borra el archivo y muestra «La descarga falló, inténtalo de nuevo.». Si coincide, abre el instalador y cierra el programa, para que el instalador pueda reemplazar sus archivos.

**Decisiones tomadas (el pedido llegó cortado en «La instalación en…»):**
- **El instalador se abre normal, con su asistente visible.** No se instala en silencio. Así ves lo que pasa, Windows pide su permiso de administrador como siempre (el instalador lo necesita) y puedes cancelar. Al final, el asistente ofrece abrir PC Master Clear otra vez.
- **Si respondes «No» al aviso de Windows,** el instalador no se abre, el programa **no** se cierra y muestra «El instalador se descargó, pero no se abrió (¿se rechazó el permiso de Windows?). Inténtalo de nuevo.».
- **No se actualiza en medio de una limpieza o un análisis:** pide esperar a que termine, para no cortar un borrado a la mitad.
- **No pide una confirmación extra** antes de descargar: pulsar «Actualizar a la X.Y.Z» ya es la decisión, y el asistente del instalador se puede cancelar.
- **Qué instalador se elige:** el asset con el nombre exacto `PC.Master.Clear.Setup.<versión>.exe`. Si no está, el único `.exe` con «Setup» en el nombre. Si no hay uno claro, se trata como un error (en silencio al abrir, con el mensaje de conexión en la revisión manual) y no se descarga nada.
- **Solo se descarga desde GitHub y por https** (`github.com` y sus servidores de descarga `release-assets.githubusercontent.com` y `objects.githubusercontent.com`), también después de las redirecciones. El nombre del archivo se limpia para que no pueda salir de la carpeta temporal.
- **Verificación:** solo se compara el tamaño, como se pidió. El instalador no está firmado, así que no hay firma que comprobar; si algún día se firma, convendría verificarla también.
- **La revisión al abrir no se puede apagar** desde Configuración (no se pidió). Para las pruebas automáticas existe la variable de entorno `PCMC_NO_UPDATE_CHECK=1`, que la desactiva.
- **«Sin internet» ya no era cierto,** así que se corrigieron esos textos: el pie del menú lateral ahora dice «100% local · sin anuncios / sin telemetría», y se actualizaron la política de privacidad (en el programa y en `PRIVACY.md`, con un punto nuevo, «Búsqueda de actualizaciones», y fecha del 3 de diciembre de 2026), el Manual, el README y este informe. La revisión no envía ningún dato personal ni información del equipo; GitHub, como cualquier sitio web, recibe la dirección IP.
- **Inglés:** todos los textos nuevos tienen traducción. De paso se tradujeron los textos de la tarjeta «Limpieza programada» (y los días de la semana), que desde la 1.0.16 salían en español con el programa en inglés.

**Probado aquí (en la Pi, sin pantalla):** `test_actualizaciones.py` (con respuestas simuladas) y una consulta real a GitHub: la API devolvió `v1.0.24` con el asset `PC.Master.Clear.Setup.1.0.24.exe`, la descarga redirigió a `release-assets.githubusercontent.com` y bajó completa (36.515.269 bytes, igual al tamaño anunciado).

**Pendiente de probar en Windows:** el botón del menú lateral y la tarjeta con pantalla real, la apertura del instalador con el aviso de Windows, el cierre del programa y que el instalador reemplace los archivos. La primera prueba completa se podrá hacer cuando exista una release más nueva que la versión instalada (por ejemplo, instalar la 1.0.24 y publicar la 1.0.25 en GitHub).

## Donación
El programa es gratis. Si quieres apoyar el proyecto, puedes invitarme un cafecito: el botón **Donar para el cafecito** está en el menú lateral, siempre visible, y también en **⚙ Configuración**, en la tarjeta «Apoyar el proyecto». Los dos abren https://paypal.me/ErickTavares en tu navegador. La donación es voluntaria.

## Privacidad
En **⚙ Configuración**, en la tarjeta «Privacidad», está el botón **Ver política de privacidad**. Muestra el texto completo de la política (o su resumen en inglés, si el programa está en inglés). La misma política está en el archivo `PRIVACY.md` del repositorio.

## Si la Protección del sistema está apagada
Si la Protección del sistema está apagada en C:, Windows no puede crear el punto de restauración. En ese caso el programa te muestra un aviso claro con dos botones: **Activar la Protección del sistema** (la activa, crea el punto y sigue con la limpieza) o **Cancelar** (no se borra nada). Si prefieres no activarla, hay una opción para limpiar sin punto de restauración. Para usarla tienes que marcar una casilla y presionar "Entiendo los riesgos, limpiar sin punto de restauración". Si el punto falla por otro motivo, el programa lo explica en palabras simples.

## Repintado tras cambiar de pantalla (v1.0.65)

- Con el Glass, al pasar la ventana a otra pantalla la app vuelve a armar el contenido y repinta toda la ventana (el vidrio no cambia). Así no queda la ventana sin contenido aunque el vidrio se vea.

## Glass con HDR y con dos pantallas (v1.0.64)

- **Acento acrílico en las dos pantallas.** Mica quedó fuera: sobre el vidrio de la llave de color da un relleno plano, sin desenfoque. Con HDR el acrílico se pone directo, sin la verificación temprana que lo descartaba por error. Si Windows no lo acepta, queda el vidrio dibujado por la app.
- **Sin HDR también con llave de color.** Sin la llave, el desenfoque casi no se notaba en la pantalla sin HDR. Con la llave se ve igual que con HDR.
- **Fundido suave** de 0,3 s al abrir y al pasar la ventana a otra pantalla, para que no se vea el momento oscuro mientras Windows prepara el material. Al abrir, el vidrio se repasa a los 0,6 y 1,5 s.
- **Vigilante:** la llave de color hacía que el vigilante creyera que otra ventana tapaba la nuestra y no midiera las ventanas vacías. Ahora mira las ventanas que quedan encima, no los puntos de la pantalla.

## Idioma y tema más claros en Configuración (v1.0.62)

En la pestaña **Apariencia** de Configuración, el idioma y el tema ya no son botones sueltos con mucho espacio vacío.
- **Idioma:** Español y English van en una sola barra, uno al lado del otro. La opción activa se marca con el color de acento del tema.
- **Tema:** los cinco temas son tarjetitas en cuadrícula, con una muestra del color del tema arriba y el nombre abajo. La tarjeta activa lleva borde del color de acento. Al tocar una tarjeta el tema cambia igual que antes.
- **Desenfoque de Windows:** el interruptor del Glass va en su propia fila al final de Tema, bajo una línea fina, con una línea que explica qué hace. Funciona igual que antes.

## Menú plegado parejo (v1.0.61)

Con el menú plegado (solo iconos), la píldora de **Glass** quedaba estirada de arriba abajo y los iconos se veían apretados y de tamaños distintos.
- **Glass:** la píldora plegada mide 64 px de ancho y lo que mide su contenido (ya no se estira hasta abajo en ventanas altas; en ventanas bajas no pasa del alto disponible y las pantallas se desplazan). El logo, la flecha, Buscar, las pantallas, los avisos, el corazón y Configuración van en **una sola columna centrada**, en casillas iguales de 40 × 40 con iconos de 20 px y el mismo espacio entre ellas. El logo queda en la misma columna plegado y expandido, así que no salta al cambiar.
- **Oscuro y Claro:** la flecha de expandir ya no asoma por el borde: va debajo del logo (en Claro, arriba dentro del óvalo), en la misma columna que los iconos.
- El arreglo del Glass con HDR (v1.0.59–1.0.60) no cambia.

## Glass con HDR: si no se puede comprobar, cuenta como «no se ve» (v1.0.60)

En la PC de Erick (DISPLAY2 con HDR) la v1.0.59 dejaba la ventana vacía: la comprobación del Mica quedaba **inconclusa** (`vidrio_se_ve: null`, `huecos: 0.0`) y un inconcluso se daba por bueno, así que el Mica se quedaba puesto.
- **Por qué los huecos daban 0:** para saber dónde tiene que verse el material, la app busca el negro puro (la llave de color) en lo que ella misma pinta (PrintWindow). Pero con `PW_RENDERFULLCONTENT` Windows devuelve la ventana ya compuesta, y con Mica el negro de la llave sale **gris (32,32,32)**, el color de respaldo del material: no quedaba ni un píxel negro puro y nunca se podía juzgar. Comprobado en esta PC con una ventana de prueba: con la llave y Mica, `PW_RENDERFULLCONTENT` da 0 % de negro puro y `PrintWindow` sin esa opción da el 77 % que de verdad pinta la app. **Arreglo:** la medida usa `PrintWindow` sin `PW_RENDERFULLCONTENT` (`vigilante.PW_SOLO_LA_APP`).
- **Un inconcluso ya no se da por bueno:** si la medida no puede juzgar, se vuelve a medir (cada ~0,9 s). Tras **3 mediciones inconclusas seguidas** del mismo camino (`liquid.INCONCLUSOS_MAX`) cuenta como «no se ve»: se descarta y se prueba el siguiente (Mica → acrílico del sistema → acento acrílico → **vidrio dibujado**). Un «no se ve» sigue cambiando de inmediato. La cuenta vuelve a 0 al cambiar de camino, de monitor o al reintentar. Cada camino se descarta una vez por ciclo y el vidrio dibujado nunca se descarta: no hay bucles, y con HDR la ventana termina en el vidrio dibujado, nunca vacía ni plana en silencio.
- **Otra ventana encima (un juego):** la captura de pantalla mediría esa otra ventana. Ahora, si otra ventana tapa la de la app (`vigilante.ventana_tapada`), ni la comprobación ni el vigilante miden ni cuentan: se vuelve a mirar en 5 s. En la 1.0.59, a las 01:01 del 13 de diciembre, un juego encima se tomó por «ventana vacía» y terminó apagando el vidrio.
- **Sin cambios:** sin HDR (DISPLAY1) sigue el acrílico de siempre; el vigilante y sus recuperaciones siguen; `PCMC_NO_VERIFICAR_VIDRIO` se respeta; el interruptor manual de Vidrio sigue mandando.
- **Diagnóstico en `ventana.log`:** cada `vidrio_camino` lleva `inconclusos` (la cuenta), `inconclusos_max` y `motivo` (por qué no se pudo juzgar); con otra ventana encima, `tapada: true` (una vez por camino). `vidrio_cambio_de_camino` lleva `motivo` («no se ve», o «no se puede juzgar (3 mediciones inconclusas seguidas: …)») e `inconclusos_antes`. `estado.json` tiene `vidrio_modo` (el camino final), `vidrio_se_ve` y `vidrio_inconclusos`.
- **Cómo verificarlo en vivo:** con la app abierta en el monitor con HDR y sin nada encima, en `C:\ProgramData\PCMasterClear\registros\ventana.log` debe verse: `vidrio_camino` de `mica` con una medida que ya tiene `huecos` mayor que 0 y `se_ve` en true o false; si sale null, la cuenta `inconclusos` 1, 2, 3 y luego `vidrio_cambio_de_camino` con su motivo. Al final, un camino con `se_ve: true` o el camino `dibujado`, y `estado.json` con ese mismo `vidrio_modo`. La ventana tiene que verse con el Glass y el contenido, nunca vacía. Si el registro dice `mica` con `se_ve: true` pero la ventana se ve vacía, la captura de pantalla no es confiable con HDR en esta PC (ver «Límite conocido»).
- **Límite conocido:** la comprobación compara con una captura de pantalla clásica, que con HDR pasa por el camino viejo de Windows (en la 1.0.59 «veía» el contenido con la ventana vacía). Si en esta PC esa captura muestra el Mica aunque en el monitor no se vea, el Mica se quedaría puesto. En ese caso el siguiente paso sería no usar materiales de Windows con HDR e ir directo al vidrio dibujado.
- **Pruebas:** `tests/test_glass_hdr.py` (`TestInconclusos`: inconcluso ×3 cambia de camino; inconcluso, inconcluso, se ve → se queda; «no se ve» cambia de inmediato; si nunca se puede juzgar termina en el dibujado sin bucles; con otra ventana encima no se cuenta; la cuenta vuelve a 0 al cambiar de monitor y al reintentar; `PCMC_NO_VERIFICAR_VIDRIO`; más una prueba con ventana real de que `PW_SOLO_LA_APP` sí ve los huecos con Mica) y `tests/test_vigilante.py` (otra ventana encima no cuenta como vacía).

## Glass con el HDR encendido: ahora se ve (v1.0.59)

Con el HDR encendido (en esta PC, el monitor principal DISPLAY2) el Glass quedaba vacío o negro aunque Windows dijera que el Mica estaba puesto. **La causa:** el programa (Tk) dibuja con GDI, que deja el canal alfa de cada píxel en 0. Sin HDR, Windows suma esos píxeles al vidrio y el contenido se ve; con HDR los compone de otra forma y quedan transparentes: solo se ve el material (o negro). Además, la captura de pantalla que usa el vigilante pasa por el camino viejo y sí «veía» el contenido, por eso la app creía que todo estaba bien.
- **El arreglo:** con HDR la ventana usa una **llave de color** (`-transparentcolor` de Tk): el negro puro del fondo queda transparente (ahí se ve el material) y todo lo demás (texto, tarjetas, botones) queda opaco, así que el contenido se ve siempre.
- **Caminos, en orden:** Mica → acrílico del sistema → acento acrílico → **vidrio dibujado** por la app (los tintes del Glass sobre un azul noche). Cada camino se comprueba ~1 s después de ponerlo (lo que pinta la app frente a lo que hay en pantalla en los huecos): si no se ve, se pasa al siguiente. Nunca queda plano en silencio.
- **Sin trabas:** lo que se descartó se vuelve a probar al cambiar de monitor y cada 10 minutos. Solo si no se puede poner ni el vidrio dibujado queda el Glass plano mientras haya HDR.
- **Sin cambios:** sin HDR (DISPLAY1) sigue el acento acrílico de siempre, sin llave. El vigilante y sus recuperaciones siguen (con HDR, si ve la ventana vacía, pasa al siguiente camino). El interruptor manual de Vidrio sigue mandando: el automático nunca enciende lo que el usuario apagó.
- **Límite conocido:** con la llave de color, un clic justo en un hueco del fondo (negro puro) pasa a la ventana de atrás. Solo con HDR y solo en los huecos.
- **Diagnóstico en `ventana.log`:** `vidrio_camino` (camino, si se ve, la medida y los códigos de retorno de DwmSetWindowAttribute, DwmExtendFrameIntoClientArea, SetWindowCompositionAttribute y SetWindowPos), `vidrio_cambio_de_camino`, `hdr_reintento`, y `vidrio_hdr` dentro de cada evento `hdr`.
- **Pruebas:** `tests/test_glass_hdr.py` (orden de los caminos, llave de color, códigos de retorno, descartes y reintentos, medida «se ve / no se ve» con imágenes sintéticas, ventana real con HDR simulado) y `tests/test_hdr.py`.

## Interruptores animados en Configuración (v1.0.58)

Los 3 interruptores de Configuración (desenfoque del Glass, aviso de administrador y limpieza programada) ahora se animan al cambiar: la bolita se desliza de un extremo al otro y la pista se funde de gris al color de acento (y al revés), en unos 200 ms con ease-out (un paso cada ~14 ms). Código: `InterruptorAnimado` en `src/pcmc/ui_common.py`; `src/pcmc/ui_settings.py` solo cambió `ctk.CTkSwitch` por `InterruptorAnimado`.
- **Lo que no cambió:** el tamaño (46×24), los colores de cada tema, el texto al lado y lo que hace cada interruptor. La variable y la acción (guardar el ajuste, cambiar el texto) se aplican al instante, como antes; solo lo visual se anima.
- **Cómo está hecho:** es un `CTkSwitch` que dibuja la bolita en una posición intermedia (0 a 1) sobre su mismo lienzo y con el mismo motor de dibujo de customtkinter, así que se ve igual que antes en reposo. Mientras anima, los clicks extra se ignoran. Si el programa regresa la variable (por ejemplo, el desenfoque cuando hay una limpieza en curso), la bolita también vuelve deslizándose. Si el interruptor no se ve (otra pestaña), salta directo al final.
- **Teclado:** se llega con Tab y se cambia con Espacio o Enter.
- **Pruebas:** `tests/test_interruptor_animado.py` (estado inicial, click que cambia la variable y llama la acción una sola vez, clicks extra ignorados, la animación termina en el extremo correcto con el color correcto, el color se funde a mitad de camino, Espacio y Enter, cambio desde el código y los 3 interruptores de Configuración).

## Residuos también en el registro de Windows (v1.0.57)

Después de desinstalar una app (o con «Buscar residuos»), además de carpetas, archivos y accesos directos, el programa busca **claves huérfanas en el registro** y las elimina. Código: `src/pcmc/leftovers_registry.py`; la lista y los avisos están en `src/pcmc/ui_leftovers.py`.
- **Dónde busca:** `HKEY_CURRENT_USER\Software` (la clave con el nombre de la app, `Software\<App>`, y la de la app dentro de la del editor, `Software\<Editor>\<App>`) y lo mismo en `HKEY_LOCAL_MACHINE\Software`, incluido `WOW6432Node`, **solo si el programa corre como administrador** (si no, se salta sin error). Además, la entrada de desinstalación (`...\CurrentVersion\Uninstall`) de esa misma app, solo cuando ya no tiene con qué desinstalar. No se mira nada más: ni `Classes`, ni `Policies`, ni servicios.
- **Qué es residuo:** la misma coincidencia de nombres de las carpetas (`norm()` y `name_matches()`) con el nombre de la app, nunca la clave del editor entera (la comparten sus otros programas). La clave del editor solo sirve para entrar a buscar la de la app. Solo de apps ya desinstaladas (el flujo ya lo comprueba: no busca si la app sigue instalada).
- **Lo que nunca se toca:** claves genéricas o del sistema (Microsoft, Windows, Classes, Policies, Wow6432Node, Google, etc.); la clave de un programa que sigue instalado (por nombre o editor); una clave que tenga un valor apuntando a un archivo (.exe, .dll...) que todavía existe (el programa sigue ahí); claves con más de 2000 subclaves; la entrada de desinstalación de otra app, la que todavía tiene su desinstalador, y las de Windows Installer (`MsiExec`). Justo antes de borrar se vuelve a revisar todo (`safe_to_delete`): ruta dentro de Software o de Uninstall, profundidad permitida, mismo nombre y que siga existiendo.
- **Respaldo obligatorio:** antes de borrar CADA clave se exporta a un `.reg` (`reg export`) en `C:\ProgramData\PCMasterClear\respaldos_registro\` (`<fecha>_<HKCU|HKLM>_<nombre>.reg`). Si el respaldo falla, esa clave NO se borra. Además se usa el punto de restauración que ya se crea antes de eliminar residuos.
- **Borrado:** primero las subclaves y luego la clave (`winreg` no borra recursivo). Si una clave no se deja borrar, se salta, se anota en el registro de la sesión («NO SE PUDO») y no rompe el resto.
- **En la ventana:** las claves van en su propia sección al final de la lista («Registro de Windows (sin Papelera, con respaldo .reg)»), con el tipo «clave del registro» y el tamaño «—». Arriba hay un aviso en amarillo y la confirmación lo repite: **el registro NO va a la Papelera**, solo se recupera con el `.reg` o con el punto de restauración. El historial y el aviso final cuentan cuántas claves se borraron y dónde quedó el respaldo; el registro de la sesión anota la ruta de cada `.reg`.
- **Pruebas:** `tests/test_leftovers_registry.py` (coincidencia de nombres, exclusiones genéricas y del sistema, HKLM solo con permisos, nunca una app instalada ni una clave que apunta a algo vivo, el respaldo antes de borrar, sin respaldo no se borra, y una prueba con una clave real de HKCU). `tests/test_residuos.py` (de punta a punta) sigue pasando.
- **Lo que no se pudo probar:** HKLM con permisos de administrador contra una app real: esas rutas se probaron con un registro simulado. Con HKCU se probó con el registro real.

## Glass con HDR: fondo oficial de Windows 11 (v1.0.56)

Con el HDR encendido el acento acrílico (`SetWindowCompositionAttribute`) dejaba la ventana vacía y desde la 1.0.48 se apagaba el desenfoque (vidrio plano). Ahora, con HDR en el monitor de la ventana, el Glass sigue siendo vidrio: usa el fondo oficial de Windows 11.
- **Qué se pone:** `DwmSetWindowAttribute(DWMWA_SYSTEMBACKDROP_TYPE = 38)` con **Mica** (`DWMSBT_MAINWINDOW = 2`); si Windows no lo acepta se prueba el acrílico del sistema (`DWMSBT_TRANSIENTWINDOW = 3`). Se apaga antes el acento acrílico, se activa el modo oscuro del marco y se extiende el marco a toda la ventana (`DwmExtendFrameIntoClientArea` con -1), que es lo que deja ver el material donde la ventana pinta negro puro. La paleta es la del Glass líquido (ya no la plana).
- **El gris sólido de la 1.0.33, resuelto.** Medido en esta PC con una ventana de prueba sobre un fondo de colores: con foco, el material se ve (Mica y acrílico del sistema); sin foco, los dos se vuelven un gris sólido (es el material «de ventana inactiva» de Windows). Extender el marco, el modo oscuro y el fondo no cambian eso. Lo que lo arregla es que la ventana conteste «activa» a `WM_NCACTIVATE` (la 1.0.56 lo hace con un gancho del procedimiento de la ventana, `liquid._mantener_activa`): con eso, con y sin foco las capturas son idénticas. El gancho solo actúa mientras el vidrio del sistema está puesto; con cualquier otro tema, o sin HDR, la barra de título se comporta normal.
- **Sin HDR no cambia nada:** el acento acrílico sigue igual. La revisión del HDR sigue cada 2 s y por monitor: al cambiar el HDR o al pasar la ventana a otro monitor, la ventana cambia de camino (quita el anterior y pone el que toca) sin rearmarse.
- **Interruptor manual de Configuración:** manda. Con el desenfoque apagado a mano nada se activa ni con ni sin HDR, y el automático nunca enciende lo que el usuario apagó.
- **Si el fondo del sistema falla** (Windows anterior a la compilación 22621, Windows no lo acepta, o el vigilante ve la ventana vacía): vuelve el vidrio plano solo mientras haya HDR (`liquid.HDR["sistema_fallo"]`); al quitar el HDR o pasar a otro monitor, vuelve el acento acrílico. El vigilante no pasa por sus 4 pasos de recuperación en este caso: va directo al vidrio plano y lo anota (`hdr_fondo_sistema_vacio` en ventana.log). El evento `hdr` ahora trae también `camino` y `sistema_fallo`.
- **Lo que no se pudo probar:** esta PC de desarrollo no tiene HDR, así que el HDR se simuló (la app eligió Mica y la ventana se vio completa, con y sin foco). Que Mica se vea bien con el HDR REAL encendido lo tiene que confirmar Erick; si la ventana saliera vacía, el vigilante la devuelve sola al vidrio plano.
- Pruebas: `tests/test_glass_hdr.py` (selección del camino, interruptor manual, fallos, gancho de WM_NCACTIVATE con una ventana real, y la ventana principal con HDR simulado). Las de `tests/test_hdr.py` (1.0.48) ahora simulan que el fondo del sistema no está disponible.

## Temas apilados y chicos (v1.0.55)

En la tarjeta Tema de Apariencia, los 5 temas iban en rejilla (3 arriba y 2 abajo). Ahora van como los botones de Idioma: cada tema en su propia tarjetita chica, del tamaño de su texto y pegada a la izquierda, una encima de la otra (Modo oscuro, Modo claro, Glass, Medianoche y Atardecer). El interruptor del Glass sigue aparte debajo, con su rayita, y la tarjeta termina justo después de él. Es la misma rejilla de botones en modo compacto, con una sola columna (se usa igual que antes: `set`, `get` y la acción al tocar; el tema elegido lleva el color de selección). No cambió ninguna opción, texto ni comportamiento; las tarjetas apiladas, los botones de idioma y la fluidez no se tocaron. Pruebas: `tests/test_apariencia.py`.

## Idioma: botones pequeños (v1.0.54)

En la 1.0.53 los botones Español y English quedaron a lo ancho de toda la tarjeta. Ahora son pequeños, del tamaño de su texto y alineados a la izquierda, uno arriba (Español) y otro debajo (English), cada uno su propia tarjetita; la tarjeta de Idioma termina justo después de English. Es la misma rejilla de botones con la opción compacta (el ancho de cada botón sale de medir su texto). No cambió ninguna opción, texto ni comportamiento; las tarjetas apiladas, la rejilla de temas, el interruptor del Glass y la fluidez no se tocaron. Pruebas: `tests/test_apariencia.py`.

## Idioma: Español arriba y English debajo (v1.0.53)

En la tarjeta Idioma de la pestaña Apariencia, los botones Español y English iban lado a lado. Ahora van uno encima del otro (Español arriba, English debajo), cada uno a lo ancho de la tarjeta, y la tarjeta termina justo después del botón English. Usa la misma rejilla de botones de los temas, con una sola columna (se usa igual: `set`, `get` y la acción al tocar; el elegido lleva el color de selección). No cambió ninguna opción, texto ni comportamiento; las tarjetas apiladas, la rejilla de temas, el interruptor del Glass y la fluidez no se tocaron. Pruebas: `tests/test_apariencia.py`.

## Configuración: tarjetas apiladas, cada una del alto de su contenido (v1.0.52)

En la 1.0.51 Idioma y Tema quedaron lado a lado y la tarjeta de Idioma se estiraba a la altura de la de Tema, con un hueco vacío bajo los botones Español y English. Se corrigió para las 5 pestañas:
- **Apariencia:** Idioma arriba y Tema debajo, a todo el ancho. La tarjeta de Idioma termina justo después de los botones Español y English. Se mantienen la rejilla de temas (3 arriba y 2 abajo) y el interruptor del Glass aparte, bajo su rayita.
- **Todas las pestañas** (Limpieza automática, Actualizaciones, Privacidad y datos, Apoyo): tarjetas apiladas, a todo el ancho, cada una del alto de su contenido (el espacio vacío al pie de cada una mide 16 a 18 px, el mismo margen), con el mismo espacio entre tarjetas. En Privacidad y datos, el texto de la ruta de los ajustes se alinea con el texto de las tarjetas.
- Se quitó el acomodo en dos columnas de la 1.0.51 (y su umbral de 900 px). No cambió ninguna opción, texto ni comportamiento; la fluidez de la 1.0.49 sigue igual.
- Pruebas: `tests/test_apariencia.py` y `tests/test_pestanas.py` (tarjetas apiladas sin hueco vacío en las 5 pestañas; Idioma más baja que Tema).

## Pestaña Apariencia más ordenada (v1.0.51)

Solo la pestaña Apariencia de Configuración; las demás pestañas no cambiaron.
- **Idioma y Tema lado a lado:** Idioma a la izquierda y Tema a la derecha, en dos columnas iguales, con la misma altura y el borde de arriba alineado. Si la fila mide menos de 900 px, se apilan una debajo de otra, como antes (se acomoda al cambiar el ancho, no en cada evento).
- **Los 5 temas en rejilla:** tres arriba (Modo oscuro, Modo claro, Glass) y dos abajo (Medianoche, Atardecer), con botones del mismo tamaño. El tema elegido se marca con el mismo color de selección de siempre; se usa igual que el selector anterior (`set`, `get` y la acción al tocar).
- **Interruptor del Glass aparte:** sigue dentro de la tarjeta de Tema, pero separado de los temas por una rayita divisoria y con su propia línea (la rayita es la línea clara de los bordes de luz en Glass).
- **Márgenes iguales:** las dos tarjetas usan el mismo borde interior (20 px) y el mismo espacio entre tarjetas.
- No cambió ninguna opción, texto ni comportamiento. La fluidez de la 1.0.49 sigue igual: Idioma y Tema se arman al abrir y el resto de las pestañas por trozos.
- Pruebas: `tests/test_apariencia.py`.

## Configuración con pestañas (v1.0.50)

Configuración era una lista larga; ahora tiene 5 pestañas arriba y solo se ven las opciones de la pestaña elegida:
- **Apariencia:** idioma, tema y el interruptor del desenfoque de Glass.
- **Limpieza automática:** la limpieza programada con sus categorías.
- **Actualizaciones:** buscar y actualizar.
- **Privacidad y datos:** la ruta donde se guardan los ajustes, la política de privacidad y el aviso de permisos de administrador.
- **Apoyo:** la donación.

No se quitó ni cambió ninguna opción, texto ni comportamiento: solo se reparten en paneles. Las pestañas usan los mismos colores del tema (la activa va marcada con el color de selección de la app, también en Glass).
- **La pestaña activa se recuerda** al salir de Configuración y volver, y también cuando la ventana se rearma por un cambio de tema o de idioma (mientras el programa está abierto; no se guarda en disco).
- **Fluidez de la 1.0.49 intacta:** la pestaña Apariencia se arma al abrir; el resto se arma por trozos (`construir_por_trozos`), empezando por la pestaña que estaba abierta, y el precalentado en segundo plano sigue funcionando.
- Pruebas: `tests/test_pestanas.py`.

## Fluidez: Manual y Configuración al instante (v1.0.49)

Medido en esta PC de desarrollo (Python 3.14, ventana de 1300x800, temas Oscuro y Glass), antes y después. Solo rendimiento: ninguna función, texto ni diseño cambió.

| Qué | Antes (1.0.48) | Después (1.0.49) |
|---|---|---|
| Abrir el Manual (ventana congelada) | 0,29 s | aparece en 0,006 s; se completa sola en ~0,27 s en trozos de como mucho ~90 ms |
| Abrir Configuración (ventana congelada) | 0,27 s | aparece en 0,002 s; el resto en trozos de como mucho ~90 ms |
| Manual ya adelantado (lo normal: 1,5 s después de abrir) | 0,29 s | 0,09 s |
| Configuración ya adelantada | 0,27 s | 0,06 s |
| Arranque (crear la ventana y la pantalla de Limpieza) | 0,8 a 1,0 s | sin cambio (0,8 a 1,0 s) |
| Análisis completo | sin congelar (se hace en un hilo aparte) | sin cambio |
| Otras pantallas (Disco, Duplicados, Inicio, Restauración, Historial, Apps) | 0,03 a 0,07 s | sin cambio |

**Lo que se encontró:** el análisis, el disco, los duplicados y las demás pantallas ya trabajan fuera del hilo de la interfaz; la ventana no se congela al analizar (la prueba de rendimiento solo registraba un congelamiento: abrir el Manual). El Manual y Configuración eran lentos por pura construcción de widgets: cientos de etiquetas, tarjetas y casillas de customtkinter creados de golpe en el hilo de la interfaz. En esta PC son 0,3 s; Erick mide unos 3 s y 1 s en la suya, que tiene el Glass, un monitor con HDR y otro más, donde cada widget cuesta bastante más. La corrección escala igual: el costo ya no se paga de golpe.

**Qué se hizo:**
- `construir_por_trozos` (ui_common.py): arma una pantalla pesada por partes, devolviéndole el control a Tk entre una y otra. La pantalla aparece al instante y el resto se completa a la vista; si se destruye a la mitad, se detiene sin errores y un trozo que falla no impide los demás.
- **Manual:** una tarjeta se arma en un paso para el marco y el título, más uno por párrafo; luego «Tu seguridad» y el consejo.
- **Configuración:** idioma, tema y aviso de permisos salen de inmediato; la limpieza programada, la ruta de los ajustes, las actualizaciones, el apoyo y la privacidad se arman en pasos siguientes. `refresh_update` espera a que exista su tarjeta.
- **Adelantado en segundo plano:** 1,5 s después de abrir (y de cada cambio de tema o idioma), con la ventana ya a la vista, la app arma el Manual y Configuración por trozos sin que nadie lo note. Cuando se abren ya están listos.
- `PCMC_SIN_TROZOS=1` arma todo de golpe (lo usan las pruebas que miran esas pantallas ya completas).

**Pruebas:** `tests/test_fluidez.py` (el armado por trozos y sus casos límite; el Manual y Configuración aparecen vacíos y se completan sin que ningún trozo pase de 0,3 s; el adelantado deja ambas listas y abrirlas tarda menos de 0,2 s; el análisis corre fuera del hilo de Tk y la ventana no se congela mientras analiza).

**Lo que no cambió (a propósito):** el arranque (0,8 a 1,0 s: la pantalla de Limpieza con sus 25 tarjetas, que se necesita a la vista) y las pantallas que ya eran rápidas.

## Glass vacío con el HDR encendido (v1.0.48)

Erick encontró la causa del Glass vacío: ocurre cuando el monitor donde está la ventana tiene el **HDR encendido** (monitor principal Dell G2724D con HDR; en el Dell U2417H, sin HDR, y con el HDR apagado se ve bien). Con HDR, el desenfoque acrílico de Windows deja la ventana sin contenido. Ahora la app lee el HDR real y apaga solo el desenfoque en ese caso.
- **Cómo lee el HDR:** `src/pcmc/hdr.py` usa la API DisplayConfig de Windows (`QueryDisplayConfig` y `DisplayConfigGetDeviceInfo` con `DISPLAYCONFIG_DEVICE_INFO_GET_ADVANCED_COLOR_INFO`), une cada monitor activo con el de la ventana por su nombre (`\.\DISPLAYn`) y devuelve si el HDR está encendido (bit `advancedColorEnabled` sin `wideColorEnforced`). No supone nada: si no puede leerlo, no cambia nada.
- **Qué hace:** con HDR en el monitor de la ventana, el tema Glass usa el vidrio plano (tema sólido, el de la 1.0.32) y se ve entero. Al apagar el HDR, o al pasar la ventana a un monitor sin HDR, vuelve solo al Glass con desenfoque. Solo afecta al Glass: los otros cuatro temas no cambian.
- **Cuándo se revisa:** al abrir (antes de elegir los colores), al cambiar la ventana de monitor, al cambiar de tema y cada 2 segundos (el HDR se enciende y se apaga con el programa abierto).
- **Interruptor manual:** el de Configuración (1.0.42) manda: si apagaste el desenfoque a mano, el HDR no cambia nada y nunca lo vuelve a encender. El automático solo apaga.
- **Registro:** `ventana.log` tiene un evento `hdr` cada vez que cambia (motivo, monitor, HDR sí/no, tema, vidrio antes y después) y `estado.json` trae `hdr`, `hdr_monitor` y `vidrio_auto_apagado`, junto a lo que ya anota el vigilante. `tools/estado_ventana.py` los muestra.
- **Pruebas:** `tests/test_hdr.py` simula el HDR encendido y apagado, el cambio de monitor, el interruptor manual y el registro. Las demás pruebas dejan la lectura real apagada (`PCMC_NO_HDR=1`).
- **Lo que no se pudo probar:** esta PC de desarrollo ahora mismo solo tiene un monitor sin HDR, así que la lectura real se probó (devuelve el estado de ese monitor), pero el caso con HDR encendido de verdad lo tiene que confirmar Erick en su PC.

## «Ordenar por» ahora reordena las tarjetas (v1.0.47)

En la 1.0.46 el desplegable y el botón ▲/▼ solo cambiaban el orden dentro de «Ver lista»; las tarjetas de la vista principal seguían en su orden fijo. Ahora también las reordenan, al instante y sin volver a analizar:
- **Tamaño:** el `size` ya medido de cada categoría (mayor primero con ▼). **Nombre:** el nombre visible, sin distinguir mayúsculas. **Fecha de modificación:** la fecha más reciente entre los archivos de la categoría; las que no tienen ninguna van siempre al final. Las fechas se leen del disco en segundo plano (la primera vez que se elige Fecha tras analizar) para no congelar la ventana, y se descartan al analizar de nuevo.
- **Al terminar el análisis** se aplica el orden elegido (por defecto Tamaño ▼), no solo al tocar el menú. Antes de analizar, y después de limpiar (cuando todo vuelve a «—»), las tarjetas quedan en su orden de siempre.
- **Solo visual:** se vuelven a dibujar las mismas tarjetas en otro orden. Las casillas marcadas, `cat.items`, los tamaños y `self.rows` no se tocan.
- Si una ventana «Ver lista» está abierta no se puede cambiar el orden (es modal y bloquea la ventana principal); la que se abra después usa el orden vigente.
- Pruebas: `tests/test_orden.py` (tarjetas con Papelera de 322,9 MB y Temporales de Windows de 106,6 MB).

## «Ordenar por» en la fila de Categorías (v1.0.46)

En la 1.0.45 **no existía** ninguna opción «Ordenar por» (se buscó en el código, en la historia de git y en las ramas de la Pi y de GitHub): las listas de «Ver lista» siempre salían con lo más grande primero. Por eso en la 1.0.46 se **agrega** en el lugar pedido, no se mueve.
- **Dónde:** en la fila del encabezado de «Categorías», a la derecha de «Recomendadas» y «Ninguna»: la etiqueta «Ordenar por», un desplegable (Nombre, Tamaño, Fecha de modificación) y un botón ▲ (ascendente) / ▼ (descendente).
- **Qué ordena:** los archivos dentro de cada categoría, en las ventanas de «Ver lista» y en la de confirmación de «Limpiar». Nombre: sin distinguir mayúsculas. Tamaño: bytes reales. Fecha: la fecha real de modificación leída del disco (lo que no es archivo ni carpeta, como la papelera, cuenta como «sin fecha»). Los empates se desempatan por nombre.
- **Por defecto** queda Tamaño ▼ (más grande primero), igual que antes, así que nada cambia hasta que se toque el control.
- **No se pierde la selección:** ordenar solo cambia el orden en que se muestran las filas. Qué categorías están marcadas para limpiar y qué archivos tiene cada una (`cat.items`) no se tocan. En esta versión se marcan categorías enteras, no archivos sueltos, así que no hay selección por archivo que perder.
- La elección vale para todas las listas y se mantiene mientras el programa está abierto (no se guarda en disco).
- Pruebas: `tests/test_orden.py`.

## Menú del tema Claro como el video (v1.0.45)

El tema Claro tiene ahora el menú del video «Dashboard Modo Claro» (`A:\Sync\Dashboard Modo Claro.mp4`, «Dashboard Animation UI»). Es el mismo riel del tema Oscuro, con la paleta y la forma del video:
- **Un óvalo blanco flotante** (`#fbfaf8`, con un borde fino gris cálido) que lleva solo iconos. Dentro van las 9 pantallas y, abajo, Donar y Configuración, como los ajustes y la ayuda del video.
- **El activo es un círculo negro con el icono blanco**, sin halo y sin puntito. Al elegir otra pantalla se **desliza** hasta ella, igual que en el Oscuro: 14 cuadros en unos 0,2 s, frenando al final.
- **El logo va arriba, fuera del óvalo,** en verde oscuro, y **los avisos abajo, también fuera** (como el cierre de sesión y el avatar del video): «Solo ver», si no hay permisos, y «100% local».
- **Insignia roja con número** en el icono de actualizar cuando hay una versión nueva (como la del icono de la llave del video).
- **Al pasar el mouse**, el icono se oscurece, aparece un disco gris claro detrás y sale el nombre en una pastilla negra. Además tiene la **flecha** de la 1.0.40: expande el riel con los nombres (un poco más ancho que el del Oscuro, 228 px) y lo vuelve a plegar con la misma animación suave.

**Animaciones del video que tiene el menú del tema Claro:**
- **Entrada (~1 s):** al abrir el programa (y al elegir el tema Claro) el logo aparece, el **óvalo crece** desde el logo, los **íconos aparecen uno tras otro** con un fundido (solo cuando el óvalo ya llega hasta ellos), el **círculo negro aparece con un pequeño rebote** en la pantalla activa y, al final, aparecen la flecha y los avisos de abajo. No se repite al cambiar de idioma ni de pantalla. Si se cambia el tamaño de la ventana mientras corre, termina y todo queda en su sitio.
- **El círculo negro que se desliza** al elegir otra pantalla (la de siempre en estos menús).
- **El nombre y el disco gris al pasar el mouse**, y **el riel que se expande y se pliega** con la flecha.
- **Va a la par del reloj:** el tiempo de la entrada avanza como mucho 40 ms por cuadro. La primera vez, cuando hay que generar las imágenes de cada paso, la animación se alarga un poco (medido: 1,0 s en frío) en vez de saltarse pasos.

**Lo que no se copió del video:** el fondo verde oscuro con el destello del logo y el círculo blanco que se abre y descubre la aplicación (es una animación de pantalla completa, y en Tk no se puede hacer fluida sin tapar la ventana con una captura de sí misma, lo que además confundiría al vigilante de la ventana vacía); la animación de las tarjetas y de las barras del gráfico de la página (el programa no tiene esas tarjetas); y el logo giratorio.

**Cómo está hecho:** `DarkRail` ahora acepta una paleta y una forma. `LightRail` solo cambia la paleta (`RAIL_CLARO`), pone `CON_PILDORA` (el óvalo no ocupa todo el alto: los iconos de las pantallas, Donar y Configuración van dentro y los avisos fuera), quita el brillo, agrega la insignia y activa `ENTRADA`. El tema Oscuro quedó exactamente igual. `PCMC_SIN_ENTRADA=1` apaga la entrada (las pruebas la apagan salvo la suya).

**Decisiones tomadas:**
- **Solo cambió el menú.** Las pantallas de Claro conservan sus colores (fondo gris claro y botones morados). El video tiene además una página con fondo crema y tarjetas, y una barra superior con buscador. Si las quieres, se cambian los colores del tema.
- **La insignia roja** del video muestra un número de avisos. Aquí el único aviso real es una versión nueva, así que la insignia dice «1» y solo aparece cuando la hay.
- **Sin animación de entrada:** el video empieza con un destello verde que se abre en el fondo. El menú aparece al abrir la ventana, como en los demás temas.
- La barra superior que tenía Claro hasta la 1.0.44 (`build_bar`) ya no la usa ningún tema. Su código sigue en `ui_nav.py`.

**Pruebas:** `test_temas.py`: Claro ahora es el riel (iconos sin texto con su nombre al pasar el mouse). Una prueba revisa la entrada (los íconos aparecen y no desaparecen, el óvalo crece en varios cuadros, dura menos de 2 s, termina con todo en su sitio, no se repite al cambiar de idioma y sí al volver a elegir el tema). Otra prueba revisa el óvalo (que no ocupa todo el alto y que los iconos están dentro y los avisos fuera), el círculo negro que se desliza en varios cuadros, los colores del icono activo y del resto, la insignia (aparece y desaparece con el botón de actualizar) y expandir y plegar con la flecha con todas las pantallas funcionando. Las demás pruebas (nada se corta en 1100 × 680, pie siempre visible, botón de actualizar) siguen pasando.

## Telemetría y vigilante de la ventana vacía (v1.0.44)

Con la 1.0.43 instalada, el Glass volvió a quedar vacío en uso real y `errores.log` no tuvo ninguna entrada nueva. Esta versión investiga por qué y agrega lo que faltaba para ver qué pasa.

**Qué se encontró:**
1. **El silencio del registro no probaba nada.** La recuperación de la 1.0.43 solo escribía en `errores.log` si algo *fallaba*. Que la ventana cambiara de monitor, que la recuperación corriera y que no arreglara nada no dejaba ni una línea. No se puede saber ahora si se disparó o no. Por eso esta versión registra **todo**, no solo los errores.
2. **No se pudo inspeccionar la ventana vacía.** Al llegar el pedido, el proceso 10428 ya no existía. Windows no registró ningún cuelgue ni cierre inesperado de PC Master Clear (`Application Hang` ni `Application Error`), y el registro es escribible por el usuario, así que tampoco es un problema de permisos.
3. **Descartado: el cambio de escala de customtkinter.** Al pasar la ventana entre los dos monitores, los dos dan 96 dpi, factor de escala 100 %, la escala de customtkinter se queda en 1.0 y la opacidad nunca baja de 1.0. El cambio de monitor sí se detecta (los identificadores de monitor cambian: `0x20001` arriba y `0x10087` el principal).
4. **La configuración de pantallas de esta PC cambia mientras el programa está abierto.** En una sonda de esta noche el monitor principal medía 2560 × 1440. Ahora mide 1920 × 1080, y hay un proceso `parsecd` en marcha (Parsec puede agregar o cambiar pantallas virtuales). Un cambio de resolución con la ventana abierta no estaba vigilado por ninguna versión anterior. Es una causa posible, pero **no se confirmó** que sea la del Glass vacío.

**Qué se agregó** (`src/pcmc/vigilante.py`, `tools/estado_ventana.py`):
- **`ventana.log`** (en `C:\ProgramData\PCMasterClear\registros\`, o en `%LOCALAPPDATA%\PCMasterClear\registros` si no se puede escribir ahí): una línea JSON por evento. Eventos: `arranque` (con la lista de monitores, su tamaño y su escala), `monitor` (cada cambio de monitor, con el identificador anterior y el nuevo), `mover` (cada vez que la ventana se queda quieta), `pantallas_cambiaron` (la configuración de pantallas cambió), `tema`, `recuperar_ventana`, `vacia`, `recuperacion`, `recuperacion_hecha` y `recuperada`. Cada línea lleva el estado de la ventana: tamaño, si está mapeada y armada, pantalla actual, cuántos widgets tiene, tamaño del contenido, monitor, opacidad, dpi, si el vidrio está puesto, versión y proceso. Se rota a 400 KB.
- **`estado.json`:** un hilo propio lo reescribe cada segundo con el estado de la ventana y **dos latidos**: `latido_hilo` (el proceso vive) y `latido_tk` (el bucle de la interfaz vive). Si el segundo envejece y el primero no, la interfaz está colgada.
- **Detección de ventana vacía:** con el vidrio puesto, cada 2 segundos el hilo captura la ventana de la pantalla y mide su detalle de bordes (sin la barra de título). En esta PC una ventana sana de Glass mide 14 a 16, y una vacía (solo el fondo desenfocado) 0,3 a 3,6; el umbral es 6. Con dos muestras seguidas vacías, recupera por pasos, y **cada paso queda en `ventana.log` con el detalle medido antes y lo que la propia ventana pinta (`PrintWindow`)**, para saber si el fallo es de la app o del vidrio. Pasos: (1) acomodar de nuevo y redibujar, (2) rearmar la ventana, (3) quitar y volver a poner el vidrio, (4) apagar el vidrio en esa sesión (Glass plano). Espera 3 segundos entre pasos. Si la ventana vuelve a tener contenido, lo anota (`recuperada`) y reinicia.
- **Cambios de configuración de pantallas:** cada segundo se compara la lista de monitores. Si cambió, se anota y se recupera la ventana.
- **Comprobador desde fuera:** `python tools\estado_ventana.py` (también `--json`, `--guardar` para dejar la captura y `--eventos 20`). No toca el programa. Lee `estado.json`, comprueba que el proceso vive y que los latidos son frescos, captura la ventana y mide el detalle. Dice ARMADA, VACÍA, COLGADA, MINIMIZADA o NO ESTÁ ABIERTA, con el código de salida 0, 1, 2, 4 o 3. Es lo que hay que correr la próxima vez que la ventana esté vacía.

**Decisiones tomadas:**
- La captura y la medida corren en un hilo aparte (no frenan la interfaz) y solo con el vidrio puesto. El resto de los temas solo escribe `estado.json` y `ventana.log`. `PCMC_NO_VIGILANTE=1` lo apaga (las pruebas lo usan).
- Se ajustó el umbral de 2,5 a 6 después de medirlo con el escritorio detrás: una ventana vacía a propósito dio 2,65 (casi en el límite), y una sana, 16,3.
- **No hay arreglo de la causa**, porque todavía no se conoce. El vigilante hace de red de seguridad: si la ventana queda vacía, la recupera sola en unos 4 a 12 segundos, y lo deja anotado.

**Pruebas nuevas** (`test_vigilante.py`, 17): la medida de detalle, el veredicto (armada, vacía, colgada, no abierta, minimizada), el registro (una línea JSON, rotación, carpeta de respaldo), la lógica del vigilante (dos muestras, un paso por vez, enfriamiento, y que no muestrea si no hay vidrio o está minimizada o colgada), cada cambio de monitor y de configuración de pantallas en el registro, el `estado.json` y, **de punta a punta con el vidrio de Windows real**, una ventana que se deja vacía a propósito: se detecta (detalle 2,65), el paso 1 no la arregla, el paso 2 (rearmar) sí, y vuelve a medir 16,29.

**Lo que sigue sin saberse:** qué deja el Glass vacío en uso real. Con esta versión instalada, la próxima vez que pase, `python tools\estado_ventana.py --eventos 30` y `ventana.log` dirán qué monitor era, qué cambió justo antes, si la app pintaba o no, y qué paso lo arregló.

## Error del manejador de tamaño y Glass vacío al cambiar de monitor (v1.0.43)

**Qué era el `TypeError`.** El mensaje `<lambda>() missing 2 required positional arguments: 'w' and 'h'` venía del lambda de `ui_common._eventos_de_tamano_ligeros`, que se registra en cada widget como comando de Tcl y debe recibir el ancho y el alto del evento `<Configure>`. Se reprodujo a propósito, con un script de Tk puro. La causa:
- tkinter nombra cada comando de Tcl `<id del objeto><nombre de la función>`, y **todos los lambdas se llaman `<lambda>`**.
- Al destruirse un widget, tkinter borra sus comandos, pero un `after` que el widget dejó pendiente **sigue en la cola de Tcl** con ese nombre. En `rebuild`, `apply_theme` o al plegar y expandir un menú se destruyen muchos widgets, y varios tienen un `after(…, lambda: …)` pendiente.
- Python reutiliza los `id`. El nombre viejo pasa a ser el de **otro** lambda, por ejemplo el de tamaño de un widget nuevo. Cuando vence el `after` viejo, Tcl lo llama **sin argumentos**, y de ahí el error.

**Arreglos:**
1. **Nombres de comando únicos** (`ui_common._nombres_de_tcl_unicos`): los comandos de Tcl se numeran con un contador que nunca repite. Un `after` viejo ahora solo da «invalid command name», que no hace nada, y ya no puede llamar a un comando ajeno. Con esto ya no hay llamadas cruzadas de ningún tipo, no solo en este lambda.
2. **El lambda de tamaño es robusto:** acepta que lo llamen sin argumentos (usa el tamaño de ese momento), con `%w %h`, con `%w %h` vacíos o con un objeto evento.
3. **Si un manejador de tamaño falla**, el error se anota en `errores.log` (los primeros 5) y la ventana se recupera sola, cuando se queda quieta (200 ms):
   - acomoda de nuevo todo lo pendiente (`flush_resize`), y restaura la opacidad si customtkinter la dejó baja al cambiar de escala de monitor;
   - con el Glass líquido, vuelve a poner el vidrio de Windows y redibuja la ventana entera;
   - si la ventana no quedó armada (sin menú, o sin su pantalla), la **vuelve a armar** con el mismo tema.
   Se hace como máximo una vez por segundo.
4. **Al pasar la ventana a otro monitor** se hace la misma recuperación. Se detecta con `MonitorFromWindow` y no se activa dentro del mismo monitor.

**Lo que no se pudo demostrar.** El `TypeError` es real, pero **no se pudo probar que sea lo que deja el Glass vacío.** Un `after` viejo que llama a un lambda de tamaño con argumentos de menos solo falla ese `after`; no rompe el manejador de tamaño de los widgets. Por eso el tema de fondo sigue sin cerrar:
- La línea de `errores.log` de las 23:43:17 del 4 de diciembre coincide con la hora en que se corría la suite de pruebas en esta PC (versión 1.0.42, tema Glass). No se puede asegurar que haya venido del uso normal.
- Aquí no se logró dejar la ventana vacía: se probó pasarla entre los dos monitores (2560 × 1440 principal y 1920 × 1080 arriba) con SetWindowPos, arrastrándola con el ratón, minimizándola y maximizándola en cada monitor, con la ventana casi a pantalla completa en el de 2560. Siempre se vio con contenido.
- Si el Glass vuelve a quedar vacío con la 1.0.43, la recuperación debería arreglarlo en menos de un segundo, y si no, `errores.log` dirá qué falló. El interruptor de la 1.0.42 sigue disponible para apagar el desenfoque.

**Pruebas nuevas** en `test_liquid_glass.py`: (1) los nombres de Tcl no se repiten y los `after` viejos no pueden llamar a un lambda ajeno (se reproduce el escenario de la colisión); (2) el lambda de tamaño acepta llamadas sin argumentos, con argumentos y con vacíos, en varios widgets reales; (3) si el manejador de tamaño de un widget falla, la ventana se recupera, queda armada y visible, y el error queda en el registro; (4) si la ventana no quedó armada, se vuelve a armar; (5) al cambiar de monitor se acomoda de nuevo, se vuelve a poner el vidrio y la ventana queda armada y visible, y dentro del mismo monitor no se hace nada.

## Glass en la otra pantalla e interruptor del desenfoque (v1.0.42)

Con la 1.0.41, Erick vio que el Glass vacío pasa al llevar la ventana a su otra pantalla, y que encima de otra app sí se ve. Esta PC tiene dos monitores: el principal de 2560 × 1440 y otro de 1920 × 1080 arriba, los dos al 100 %. Aquí se probó mover la ventana entre los dos (también arrastrándola con el ratón) y dejarla sola sobre el escritorio en cada uno, y siempre se vio bien. La causa exacta todavía no se conoce, así que esta versión agrega dos cosas:

1. **Redibujar al mover, al volver a la vista y al recibir el foco:** con el Glass líquido, cuando la ventana termina de moverse (por ejemplo, al pasarla a otra pantalla), cuando vuelve a mostrarse o cuando recibe el foco, se le pide a Windows que la redibuje entera. Al mover se hace una sola vez, cuando la ventana se queda quieta. El filtro de «solo eventos de la propia ventana» se hace en Tcl, igual que el arreglo del redimensionado de la 1.0.28, para no frenar el arrastre.
2. **Interruptor en Configuración → Tema:** «Glass: desenfoque de Windows encendido / apagado (vidrio plano)». Apagado, Glass usa el vidrio plano de la 1.0.32, que no depende de Windows y no falla. Se guarda en la configuración (`"vidrio"`) y se nota al instante. Viene encendido.

**Pruebas nuevas** en `test_liquid_glass.py`: el interruptor apaga y vuelve a encender el desenfoque y se guarda; al mover la ventana se redibuja una vez, no en cada paso.

## Glass que se quedaba vacío (v1.0.41)

Con la 1.0.40 instalada, al abrir el programa y cambiar al tema Glass la ventana se quedó solo con el fondo desenfocado, sin nada encima. Eso es lo que se ve cuando la ventana no se llegó a dibujar: con el vidrio de Windows, una ventana sin dibujar se ve transparente en vez de en blanco.

**No se pudo reproducir aquí.** Se probó lo mismo desde el código: abrir y cambiar a Glass desde los cuatro temas, también con la revisión de actualizaciones activa y con un clic real en el selector. También se abrió el `.exe` compilado con Glass, y se minimizó, restauró y maximizó la ventana. Todo se vio bien. La causa exacta todavía no se conoce. Por eso esta versión hace tres cosas:

1. **Redibujado forzado:** al poner el vidrio, y otra vez medio segundo después de cambiar de tema, se le pide a Windows que vuelva a dibujar la ventana entera (`RedrawWindow`).
2. **Nunca se queda vacía:** si algo falla a la mitad del cambio de tema, se vuelve al tema anterior, sin el vidrio de Windows durante esa sesión. Medio segundo después de cada cambio se comprueba que el menú y la pantalla estén armados; si no lo están, se vuelve a armar con el tema Oscuro.
3. **Registro de errores:** el programa compilado no tiene consola, así que un error dentro de la ventana no quedaba en ningún lado. Ahora todo error se anota en `C:\ProgramData\PCMasterClear\registros\errores.log`, con fecha, versión y tema. Esto incluye los errores al pulsar botones, los que no se atrapan y los fallos al cambiar de tema. Si vuelve a pasar, ese archivo dirá qué falló.

**Pruebas nuevas** en `test_liquid_glass.py`: un fallo simulado a mitad del cambio de tema deja la ventana armada con el tema anterior y queda anotado en el registro. Al poner el vidrio se pide el redibujado.

## Flecha para expandir el menú de Oscuro (v1.0.40)

El riel negro del tema Oscuro tiene ahora una flecha: un circulito con «›» en el borde derecho, a la altura del logo. Al pulsarla, el riel se ensancha y muestra el nombre de cada pantalla junto a su icono, y la flecha pasa a «‹» para plegarlo otra vez.

- **Animación suave:** la forma ancha del riel se dibuja una vez, suavizada, y cada cuadro se arma cortándola por el medio, como en Medianoche. Son 14 cuadros en unos 0,3 segundos, con frenado suave al final. Durante la animación solo cambia el dibujo del riel, así que la ventana se acomoda una sola vez.
- **Expandido:** el logo con «PC Master Clear», los nombres al lado de los iconos y, en el activo, una pastilla coral con brillo en lugar del círculo. Sigue deslizándose suave al cambiar de pantalla. Al pasar el mouse, el ítem se resalta en toda su fila.
- **Los avisos** se muestran cortos («Solo ver», «100% local»), porque el texto completo no cabe en el riel. Al pasar el mouse sale entero.
- **Plegado:** igual que en la 1.0.39 (solo iconos, con el nombre al pasar el mouse). El riel empieza plegado, como en el video. Si lo expandes, se queda así mientras el programa está abierto, también al cambiar de pantalla o de idioma.

No cambió nada más. La prueba nueva de `test_temas.py` expande y pliega el riel, revisa los nombres y comprueba que todas las pantallas se abren en los dos estados.

## Menú del tema Oscuro como el video (v1.0.39)

El tema Oscuro tiene ahora el menú del video «Dasboard Modo Oscuro» (`A:\Sync\Dasboard Modo Oscuro.mp4`, un «Dashboard V29»), con sus efectos:
- **Riel negro flotante,** delgado y redondeado, solo con iconos, separado del borde de la ventana. Arriba está el logo en coral (con el nombre y la versión al pasar el mouse).
- **El activo es un círculo coral con brillo alrededor y un puntito al costado.** Al elegir otra pantalla, los dos **se deslizan** hasta ella: 14 cuadros en unos 0,2 segundos, arrancando rápido y frenando suave al final.
- **Al pasar el mouse** el icono se ilumina, aparece un disco gris detrás y sale el nombre de la pantalla en una pastilla oscura al lado (como «Messages» en el video).
- **Abajo** (como buscar, sol y salir del video): el aviso de administrador si falta el permiso (icono amarillo), «100% local · sin anuncios · sin telemetría» (escudo), Donar y Configuración, cada uno con su nombre al pasar el mouse.
- **Actualizar:** cuando hay una versión nueva, aparece un icono verde debajo del Manual, con «Actualizar a la X.Y.Z» al pasar el mouse.
- Si la ventana es bajita, los iconos se acercan entre sí para que todos quepan sin encimarse. Al cambiar el alto, el riel se vuelve a dibujar una sola vez, cuando la ventana se queda quieta.

**Por qué es tan suave:** todo el riel es un solo lienzo con dibujos suavizados (PIL). Deslizar el círculo es mover un dibujo: no se reacomoda nada de la ventana, así que cada cuadro tarda muy poco.

**Decisiones tomadas:**
- **Solo cambió el menú.** Las pantallas de Oscuro conservan sus colores (fondo casi negro y botones morados). El círculo activo es coral, como en el video, porque es parte del efecto del menú.
- **El puntito del costado es coral y no negro:** en el video es negro sobre un fondo claro, y aquí el fondo es oscuro, así que negro no se vería.
- **Sin animación de entrada:** en el video el riel aparece creciendo desde un punto al cargar la página. Aquí el menú aparece al abrir la ventana, como en los demás temas.
- **La barra lateral con texto de antes** (la del tema Oscuro hasta la 1.0.38) ya no la usa ningún tema. Su código sigue en `ui_nav.py`.

**Pruebas:** `test_temas.py` revisa el riel: que el círculo se desliza en varios cuadros, siempre hacia el mismo lado, y termina justo en la pantalla elegida; el nombre al pasar el mouse; que el pie y los avisos quedan dentro de la ventana; y el icono de actualizar. `test_responsivo.py` comprueba que en todos los tamaños caben todos los iconos sin encimarse. `test_boton_actualizar.py` ahora prueba el botón «Actualizar a la X.Y.Z» en el menú Glass expandido, que es la barra lateral con texto donde ese botón sigue igual que antes.

## Transición más suave en Medianoche (v1.0.38)

La animación de plegar y expandir la barra curva de Medianoche se veía un poco pixeleada. Tenía dos causas:
- **Cuadros en baja calidad:** para que fuera rápida, cada cuadro se dibujaba sin suavizado, así que los costados curvos salían con escalones.
- **La ventana entera se reacomodaba en cada cuadro:** al cambiar el ancho de la barra cuadro a cuadro, todas las pantallas se volvían a acomodar. Cada cuadro tardaba unos 38 ms y la animación iba a tirones.

**Ahora:**
- La barra ancha se dibuja una vez con suavizado completo (unos 23 ms). Cada cuadro se arma cortándola por el medio y juntando la mitad izquierda y la derecha al ancho de ese momento, así que los costados curvos y las esquinas siempre salen suaves.
- Durante la animación, el lienzo mantiene el ancho mayor y solo cambia el dibujo. El resto de la ventana se acomoda una sola vez: al empezar si se expande, al terminar si se pliega.
- Hay más cuadros (14 en vez de 8) y una curva de velocidad que arranca rápido y frena suave al final. Toda la animación dura unos 0,4 segundos.

Solo cambió la animación de Medianoche. Los demás temas y el resto del programa no cambiaron.

## Menú de Medianoche como el video (v1.0.37)

El tema Medianoche tiene ahora el menú del video «Menu curva» (`A:\Sync\Menu curva.mp4`, un «Curved Sidebar»), con sus efectos:
- **Vidrio con los costados curvos hacia adentro:** el fondo de la barra se dibuja con PIL, suavizado: la forma curva, un degradado de vidrio (más claro arriba), un borde tenue alrededor, el borde con luz arriba y a la izquierda y un reflejo blanco arriba. Se vuelve a dibujar cuando cambia el alto de la ventana, una sola vez cuando se queda quieta (como el resto del redimensionado).
- **Arriba:** el logo en un cuadrito de vidrio, «P C  M A S T E R  C L E A R» en versalitas y el botón «« / »» para plegar.
- **Perfil** (como «Nova PRO» del video): un círculo con las iniciales del nombre del equipo y un punto verde (administrador) o amarillo (solo ver), el nombre del equipo, una insignia **ADMIN** o **SOLO VER** (con el aviso de administrador al pasar el mouse) y «100% local · sin anuncios · sin telemetría».
- **Menú:** iconos en cuadritos de vidrio. **Programas** es un submenú (como «Bookings»): se abre y se cierra con su flecha y muestra Inicio, Apps y Apps de Windows con una línea de árbol.
- **El ítem activo** es una pastilla de vidrio con borde brillante. **Al pasar el mouse** sobre un ítem le sale un borde de luz.
- **Tarjeta tipo «NOTICE»:** crema a la izquierda con «AVISO» y el espacio usado del disco C:, y azul noche a la derecha con el cristal (el logo).
- **Abajo:** Configuración y Donar.
- **Plegar y expandir con animación:** la barra se encoge o se ensancha en unos 0,3 segundos y frena al final. Plegada quedan los iconos en sus cuadritos (con el nombre al pasar el mouse), el círculo del perfil, el cristal, Configuración y Donar.

**Qué no se pudo, con honestidad:**
- **No hay refracción ni transparencia real:** en el video, el vidrio deja ver el fondo detrás y lo deforma. Aquí el vidrio es un dibujo encima del fondo de la ventana (Medianoche no usa el desenfoque de Windows, que es solo del tema Glass). Por dentro, detrás de los botones, el vidrio es de un solo color, porque cada botón pinta su propio fondo.
- **El borde de luz del mouse no sigue al cursor píxel a píxel** como en el video: se enciende al entrar en el ítem y se apaga al salir.
- **No hay foto de perfil:** se usan las iniciales del nombre del equipo, que solo se muestran en la app.

**Decisiones tomadas:** solo cambió el menú, y las pantallas de Medianoche conservan sus colores. Los otros temas no cambiaron. El submenú es «Programas» porque es el único grupo natural de pantallas, y empieza abierto. La barra empieza expandida, como cuando se abre en el video.

**Pruebas:** en `test_temas.py`, Medianoche ahora es la barra curva. La prueba nueva revisa la forma curva, la insignia, la pastilla del activo, el submenú, la tarjeta y que, al plegar y expandir con animación, siguen estando todas las pantallas. Se mantiene la prueba de que nada se corta en 1100 × 680.

## Menú de Atardecer como el video (v1.0.36)

El tema Atardecer ya no tiene la barra de abajo: ahora su menú es como el del video «Menu atardecer» (`A:\Sync\Menu atardecer.mp4`, un «Skeuomorphism Dashboard V2»). Es una barra lateral flotante color cuero, separada del borde y con esquinas redondeadas, con:
- **Arriba:** el logo en una moneda dorada, «PC Master Clear» en letra con serifa (Georgia) y la versión en versalitas.
- **Secciones en versalitas:** PRINCIPAL (Limpieza, Disco, Duplicados), PROGRAMAS (Inicio, Apps, Apps de Windows), SISTEMA (Restauración, Historial), AYUDA (Manual de usuario) y AJUSTES (Configuración, Donar). Textos e iconos en crema.
- **El ítem activo** como una pastilla crema con el texto y el icono en café oscuro.
- **Burbuja roja con número** en Configuración cuando hay una versión nueva (con el menú plegado es un puntito).
- **Abajo:** los avisos («100% local…» y, sin permisos, «Sin administrador…»), una tarjeta crema con el espacio usado del disco C: (texto y barra dorada) y «‹ Plegar menú».
- **Plegada:** solo iconos (el nombre sale al pasar el mouse), la moneda arriba y «›» para expandirla. Empieza expandida, como en el video.

**Decisiones tomadas:**
- **Solo cambió el menú.** Las pantallas de Atardecer conservan sus colores (fondo café oscuro, acento naranja), porque se pidió el menú del video en el tema Atardecer. El video tiene además el fondo color crema y tarjetas tipo nota adhesiva. Si quieres también eso, sería cambiar los colores de todo el tema. Los otros cuatro temas no cambiaron.
- **La tarjeta de abajo muestra el disco C:.** En el video es la «cuota» de ventas con su barra de progreso. Aquí el equivalente útil es cuánto está usado el disco C:. Solo se lee el espacio, no cambia nada.
- **Sin sombras de relieve ni texturas de cuero.** customtkinter no tiene sombras. El relieve se sugiere con colores: cuero oscuro, borde un poco más claro y la pastilla crema del ítem activo.

**Pruebas:** en `test_temas.py`, Atardecer ahora es una barra flotante a la izquierda. Una prueba nueva revisa las secciones, la pastilla crema, la burbuja, la tarjeta y que al plegar y expandir siguen estando todas las pantallas. Se mantiene la prueba de que nada se corta en 1100 × 680.

## Tuerca de Configuración en la píldora plegada (v1.0.35)

En el tema Glass, con la píldora plegada, el botón redondo de Configuración (abajo del todo) mostraba la tuerca recortada y no se entendía para qué servía. El botón tenía un radio de esquina tan grande (21) que customtkinter lo hacía más ancho que la píldora, y los dientes de la tuerca quedaban cortados a los lados. Ahora tiene radio 16: cabe en la píldora y la tuerca se ve completa. No cambió nada más. La prueba nueva de `test_liquid_glass.py` comprueba que ese botón no es más ancho que la píldora.

## Arreglos del Liquid Glass (v1.0.34)

Con la 1.0.33 instalada se vieron cuatro problemas en el tema Glass. Los cuatro quedaron arreglados. Solo cambió el tema Glass.

1. **Se veía gris y plano con la ventana inactiva.** El fondo de sistema de Windows 11 que usaba la 1.0.33 se vuelve gris sólido en cuanto la ventana pierde el foco. Ahora se usa el acento acrílico de Windows (`SetWindowCompositionAttribute`) con un tinte azul noche al 50 %, que mantiene el desenfoque también con la ventana inactiva. Se probó en esta PC con la ventana activa y sin el foco: se ve igual.
2. **Cuadritos en las esquinas de la píldora del menú.** El borde de luz eran dos marcos uno dentro del otro, y las esquinas del de adentro asomaban fuera de la curva. Ahora es un solo marco con su borde redondeado (borde de 2 px), más una línea brillante en el lado izquierdo y el reflejo blanco arriba (este último solo con la píldora expandida, porque plegada el tramo recto de arriba mide casi nada).
3. **Un rectángulo gris detrás de las tarjetas.** Las zonas «transparentes» (el área que se desplaza, las esquinas redondeadas) tomaban el color del fondo cuando se creaban, y en la 1.0.33 la ventana se pintaba de negro (= vidrio) recién después. Ahora el fondo negro se pone antes de armar la ventana, así que todo eso deja ver el vidrio. El corte recto de arriba que queda al desplazar es el borde normal de la zona que se desplaza.
4. **Botones grises que no se distinguían de la tarjeta.** Los botones grises («Buscar actualizaciones», «Ver política de privacidad», «Ver lista», etc.) tienen ahora un tinte más claro y un borde de luz de 1 px. El texto sigue con buen contraste (lo comprueba la prueba de contraste).

**Decisión tomada:** el acento acrílico tiene una pega conocida en algunas versiones de Windows: al arrastrar o redimensionar la ventana, el movimiento puede ir un poco detrás del ratón. No se pudo comprobar desde aquí (no se puede sentir el arrastre en una prueba automática). Si pasa, se puede volver al fondo de sistema solo mientras la ventana está activa.

**Pruebas nuevas** en `test_liquid_glass.py`: que se usa el acento acrílico y no el fondo de sistema de Windows 11; que el área que se desplaza no pinta un color propio; que la píldora es un solo marco con borde; que los botones grises llevan borde. La que simula un error de Windows ahora lo simula en el acento acrílico.

## Tema Glass con efecto Liquid Glass (v1.0.33)

El Glass de la 1.0.32 se veía plano porque eran colores sólidos. Ahora usa el **desenfoque acrílico real de Windows** detrás de la ventana: se ve, borroso, lo que hay detrás (el escritorio u otras ventanas), y los paneles son vidrio translúcido encima. Solo cambió el tema Glass, y solo cómo se ve: la píldora plegable con su buscador funciona igual.

**Qué se logró:**
- **Desenfoque real**, no pintado. En Windows 11 (compilación 22621 o más nueva, como esta PC) se usa el fondo acrílico de Windows (`DwmSetWindowAttribute`, tipo «transient window») con el vidrio extendido a toda la ventana (`DwmExtendFrameIntoClientArea`). En Windows más viejos se intenta el desenfoque con `SetWindowCompositionAttribute`. La ventana **no** usa `-alpha`: el texto y los botones no se transparentan.
- **Paneles translúcidos:** las tarjetas, la píldora y las listas dejan ver el fondo desenfocado con un tinte azulado (el exterior, la píldora, casi transparente; el interior, las tarjetas, con más tinte).
- **Bordes con luz:** cada tarjeta tiene un borde fino claro, una línea de reflejo blanco arriba y otra a la izquierda. La píldora es la que más brilla: borde brillante de 2 px arriba y a la izquierda, más tenue abajo y a la derecha, y un reflejo blanco fino por dentro, arriba.
- **Ítem activo** con fondo escarchado y texto blanco.
- **Si Windows no lo permite** (versión vieja, la llamada falla o devuelve error), la app abre igual con el Glass plano de la 1.0.32, sin mostrar errores. El efecto se quita al cambiar a otro tema y se vuelve a poner al volver a Glass.

**Qué no se pudo, con honestidad:**
- **El Glass líquido es oscuro, con texto blanco.** No es un capricho de diseño, es cómo funciona el vidrio de Windows con este tipo de ventana: Windows **suma** cada color que pinta la app al fondo desenfocado. Un color claro se ve sólido y un color oscuro casi desaparece. En la primera prueba, el texto oscuro del Glass plano no se veía. Por eso todo lo que va encima (texto, iconos y texto de los botones) es claro, y los fondos son tintes oscuros. Los botones de color también se ven más claros de lo que están pintados. El Glass plano (claro) sigue saliendo solo cuando no hay efecto.
- **No hay sombra de verdad:** por esa misma suma no se puede pintar nada más oscuro que el fondo. La sensación de luz sale de los bordes: brillantes arriba y a la izquierda, tenues abajo y a la derecha.
- **No hay refracción** (el vidrio de Apple deforma lo que hay detrás) **ni brillo que se mueva.** Windows solo ofrece desenfoque y tinte, y customtkinter no puede desenfocar ni deformar por panel. Es el acrílico de Windows con bordes de luz, parecido al Liquid Glass, pero no igual.
- **La lectura depende un poco del fondo:** si detrás de la ventana hay algo muy brillante, el vidrio se aclara. El acrílico oscuro de Windows lo atenúa bastante. Las pruebas comprueban el contraste del texto sobre cada panel, tanto pintado tal cual como sumado a un fondo gris medio. En esta PC, con un fondo de escritorio muy colorido detrás, se leía bien.
- **Los diálogos** (listas, resúmenes, avisos) son ventanas aparte. No llevan desenfoque y usan los mismos colores oscuros con texto blanco.

**Probado aquí:** con la ventana real en esta PC (Windows 11, compilación 26300) el desenfoque quedó puesto y se revisó con capturas en Limpieza, Apps y Configuración, con la píldora plegada y expandida. `test_liquid_glass.py` comprueba:
- que todo lo que va encima es claro y que el texto contrasta sobre cada fondo;
- que la app abre con Glass y el efecto, y que cae al Glass plano si Windows falla o devuelve error;
- que el efecto se quita al cambiar de tema;
- que nada se corta en 1100 × 680;
- que los colores de Oscuro, Claro, Medianoche y Atardecer son exactamente los de la 1.0.32 (por huella).

`PCMC_NO_LIQUID=1` apaga el efecto, y `test_temas.py` lo usa para seguir probando el Glass plano.

**Push:** el remoto de la Pi en esta PC se llama `pi`, rama `main`.

## Cinco temas, cada uno con su navegación (v1.0.32)

En **Configuración → Tema** hay cinco opciones. Cada una cambia los colores **y** el menú, al instante y sin reiniciar. Al abrir, el programa carga el tema guardado con su menú. En todos los menús están las 10 pantallas (con el Manual de usuario), Configuración, Donar, los avisos («100% local · sin anuncios · sin telemetría» y, sin permisos, «Sin administrador: solo puedes ver») y, cuando hay una versión nueva, el botón para actualizar.

| Tema | Colores | Navegación |
|---|---|---|
| **Modo oscuro** | Los de siempre: fondo casi negro y morado | Riel negro con círculo coral que se desliza, como el video «Dasboard Modo Oscuro» (ver la sección de la v1.0.39). Hasta la 1.0.38 era la barra lateral con iconos y texto. |
| **Modo claro** | Los de siempre: fondo gris claro y morado | Óvalo blanco flotante con círculo negro que se desliza, como el video «Dashboard Modo Claro» (ver la sección de la v1.0.45). Hasta la 1.0.44 era una barra superior con pestañas. |
| **Glass** | Fondo azul pálido (`#e4ecf6`), tarjetas casi blancas (`#fbfdff`), bordes suaves (`#cdd9e8`), acento azul (`#2f7cf6`) | Píldora flotante de cristal, separada del borde, como el video «Glassy SideBar V5». Plegada muestra solo iconos: logo, flecha «>», buscador, una pantalla por icono (el nombre sale al pasar el mouse), avisos, Donar y Configuración abajo como «avatar», con un puntito rojo si hay una versión nueva. Con «>» se expande a un panel con logo, nombre y versión, el buscador «Buscar pantallas» (filtra mientras escribes), las pantallas por sección (PRINCIPAL, PROGRAMAS, SISTEMA, AYUDA) y abajo los avisos, Donar y Configuración. El ítem activo queda con un fondo blanco «escarchado» y el texto en azul. Con «<» se pliega. |
| **Medianoche** | Azul noche profundo: fondo `#0b1224`, tarjetas `#14213d`, acento azul `#4c8dff` | Barra de vidrio curva, como el video «Menu curva» (ver la sección de la v1.0.37). Hasta la 1.0.36 era un riel fijo de solo iconos. |
| **Atardecer** | Cálidos: fondo marrón oscuro `#1f1612`, tarjetas `#2f221b`, acento naranja `#e8803f`, verde suave | Barra lateral de cuero flotante, como el video «Menu atardecer» (ver la sección de la v1.0.36). Hasta la 1.0.35 era una barra inferior con pestañas. |

**Cómo funciona:** los colores de la app están en `src/pcmc/ui_common.py`. Ahora son pares que se pueden cambiar en el sitio, y `apply_palette(tema)` carga los de cada tema, también los de los iconos. Glass y Claro van sobre el modo claro de customtkinter; Oscuro, Medianoche y Atardecer sobre el oscuro. Al cambiar de tema se rearma la ventana entera, igual que al cambiar de idioma, así que todas las pantallas, el menú, el Manual y los diálogos toman los colores nuevos. Se pasaron a la paleta los colores que estaban escritos a mano en algunas pantallas: la línea del pie, el interruptor de Configuración, los botones deshabilitados y el borde de las casillas. Las navegaciones están en `src/pcmc/ui_nav.py`.

**Decisiones tomadas:**
- **Sin transparencia real ni desenfoque de Windows.** El cristal de Glass se logra solo con colores: píldora casi blanca sobre el fondo azul pálido, borde suave y bordes muy redondeados.
- **Al cambiar de tema se vuelve a la pantalla de Configuración** y se pierde lo que mostraban las otras pantallas (por ejemplo, el resultado de «Analizar»), igual que al cambiar de idioma. Mientras hay una limpieza o un análisis en curso, el tema no se puede cambiar (como el idioma).
- **Puntitos rojos de Glass:** el programa no tiene contadores como los del video («12», «3»). El único aviso real es una versión nueva, así que el puntito rojo sale en Configuración cuando la hay.
- **Botón de actualizar:** en Oscuro y en Glass expandido es el botón verde con texto de siempre, debajo del Manual. En Medianoche, en Glass plegado y en las barras de Claro y Atardecer es un icono verde con el texto al pasar el mouse, para no quitarle sitio a las pestañas.
- **El menú Glass empieza plegado,** como el video. Lo que elijas (plegado o expandido) se mantiene mientras el programa está abierto, también al cambiar de pantalla o de idioma, pero no se guarda para la próxima vez.
- **La parte del redimensionado de la 1.0.28 no cambió:** los menús con desplazamiento y las barras de pestañas usan el mismo ajuste que corre cuando la ventana se queda quieta.
- **Push:** el remoto de la Pi en esta PC se llama `pi`, rama `main`. La 1.0.31 ya estaba en `main` al empezar.

**Pruebas:** `test_temas.py` comprueba que `load_settings()` acepta los cinco temas y vuelve a «dark» con un valor inválido, y que cada tema carga su paleta. Comprueba que en las cinco navegaciones están las 10 pantallas, Donar y los avisos, y que cada botón abre su pantalla. También que cada navegación es la de su tema, que Glass se pliega y se expande y que su buscador filtra. Que elegir un tema en Configuración lo guarda y cambia el menú, también muchas veces seguidas. Que el botón de actualizar funciona en cada menú, que nada se corta en 1100 × 680 con ningún menú y que no faltan traducciones en inglés.

## La app se instala como carpeta (v1.0.31)

El aviso «Failed to load Python DLL '…\Temp\_MEIxxxxx\python314.dll'» salió dos veces, en dos PC, al abrir una versión nueva por primera vez. La causa era el empaque de un solo archivo (`--onefile`): cada vez que se abría, el programa se descomprimía entero en `%TEMP%\_MEIxxxxx` y cargaba Python desde ahí, y a veces Windows no lo dejaba terminar.

**Ahora** `build.ps1` compila con `--onedir`: queda una carpeta con `PC Master Clear <versión>.exe` y `_internal` (75 MB, unos 1.070 archivos). El instalador copia esa carpeta a `C:\Program Files (x86)\PC Master Clear\`. El programa sigue siendo `C:\Program Files (x86)\PC Master Clear\PC Master Clear.exe`, así que los accesos directos, la limpieza programada, el actualizador y el bloqueo de una sola copia siguen sirviendo. Al abrir no se descomprime nada. De paso, el instalador bajó de 34,9 MB a 24,5 MB. `build.ps1` también genera el archivo `.sha256` con el nombre con puntos, como se hacía a mano.

**Qué más cambió (solo lo que suponía un solo archivo):**
- **El ayudante del actualizador copia la carpeta completa.** Antes copiaba solo el `.exe`, y un `.exe` sin su `_internal` no arranca. La copia va a `%LOCALAPPDATA%\PCMasterClear\ayudante\app` (tarda menos de 1 segundo) y se reemplaza en cada actualización.
- **El ayudante ya no espera a un proceso «cargador».** El programa de un solo archivo usaba dos procesos y el ayudante esperaba a los dos (el segundo era el padre). Como carpeta hay un solo proceso: si siguiera esperando al padre, esperaría al Explorador de Windows y nunca instalaría. Ahora mira cómo está compilado el programa y espera al padre solo si es de un solo archivo.
- **Instalador:** antes de copiar borra la carpeta `_internal` vieja, para que no queden librerías de otra versión mezcladas. Al desinstalar borra `_internal` completa (también lo que el programa haya creado dentro) y los archivos que instaló.

**Decisiones tomadas:**
- **La copia del ayudante ya no va a `%TEMP%`,** sino a `%LOCALAPPDATA%\PCMasterClear\ayudante`. Así se evita la carpeta temporal, que es justo donde fallaba la carga de la DLL.
- **El desinstalador no borra la carpeta de instalación entera a la fuerza.** Si alguien eligió instalar en una carpeta con otras cosas, se perderían. Borra sus archivos y `_internal`, y la carpeta queda eliminada si queda vacía, que es el caso normal.
- **Actualizar desde la 1.0.30 o anteriores** usa el ayudante viejo, que copia solo el `.exe`. Para esa actualización basta, porque el programa viejo es de un solo archivo. El instalador nuevo reemplaza el `.exe` y agrega `_internal`.
- **Probado aquí:** se compiló una vez con el `build.ps1` nuevo. La app abrió desde la carpeta: se reabrió como administrador y mostró su ventana, y no se creó ninguna carpeta `_MEI` en Temp. La copia real del ayudante también arranca (devuelve el código esperado). Esa ventana de prueba quedó abierta como administrador y desde aquí no se pudo cerrar. El instalador no se ejecutó aquí: la primera instalación real se hará en la PC.
- **Push:** el remoto de la Pi en esta PC se llama `pi`, rama `main`.

## Pruebas que no se rompen entre sí (v1.0.30)

Solo cambiaron las pruebas: el programa es el mismo que la 1.0.29. Antes, `python -m unittest discover -s tests` daba 1 fallo y 7 errores al correr todo junto, aunque cada archivo pasaba solo. Ahora pasa completa.

**Qué se arregló:**
- **Importar ya no hace nada.** Cinco archivos eran scripts que actuaban apenas se importaban: `test_aviso_admin.py` cambiaba `ProgramData` y `LOCALAPPDATA` para todas las demás pruebas (eso rompía la prueba del ayudante) y leía los argumentos de la línea de comandos; `test_rendimiento.py`, `test_residuos.py` y `test_apps_windows.py` abrían la ventana y corrían todo su recorrido; `test_limpieza_programas.py` cambiaba `APPDATA` y `LOCALAPPDATA` y creaba carpetas. Ahora son clases de `unittest`: lo que preparan va en `setUp` y se deshace al terminar (las variables con `mock.patch.dict`, los reemplazos de funciones con `mock.patch`, y las carpetas y la clave del registro de prueba se borran). Antes solo imprimían el resultado; ahora lo comprueban con `assert`, así un fallo se ve como fallo. `test_aviso_admin.py` se sigue pudiendo correr como script (`python tests	est_aviso_admin.py es dark rechaza no`), pero solo bajo `if __name__ == "__main__":`. Las otras pruebas que cambiaban variables al importarse (`test_resize_e_instancia.py`, `test_responsivo.py`, `test_boton_actualizar.py`, `test_actualizador_seguro.py` y `comun.py`) también lo hacen ahora solo mientras corren.
- **Sin pantalla, se saltan.** Las pruebas que abren ventanas la crean con `testsentana.py`. Si no hay pantalla (por ejemplo, por SSH), la clase se salta con el motivo «sin pantalla» en vez de dar error. Si hay pantalla y la ventana falla, el error sí se muestra.
- **Iconos de una ventana anterior.** Esta causa no estaba en el pedido y salió al correr todo junto: los iconos quedaban ligados a la primera ventana que se creaba en el proceso, así que la segunda prueba que abría una ventana fallaba con «image "pyimage…" doesn't exist». `ventana.py` vacía la caché de iconos antes de crear cada ventana. El programa nunca abre dos ventanas principales en el mismo proceso, así que esto solo afectaba a las pruebas.

**Prueba nueva:** `test_importar_sin_efectos.py` importa cada archivo de `tests\` en un proceso aparte, sin argumentos, y comprueba que no cambia variables de entorno, no crea ventanas, no escribe en `ProgramData` ni en `LOCALAPPDATA` y no deja archivos en `tests\`. También importa `test_aviso_admin` y comprueba que `ProgramData` y `LOCALAPPDATA` quedan iguales. Se comprobó que detecta el `test_aviso_admin.py` de la 1.0.29.

**Decisiones tomadas:**
- **El programa no se tocó.** Al importar `pcmc.history`, el programa crea su carpeta de datos (`ProgramData\PCMasterClear
egistros`). Eso es comportamiento del programa, no de las pruebas, así que la prueba nueva lo deja pasar: lo importa antes de medir.
- **Las pruebas que antes eran scripts ahora corren en la suite** y comprueban lo mismo que imprimían. `test_rendimiento.py` falla solo si la ventana se congela más de 3 segundos (lo normal son pausas de 0,2 s) o si la ruedita no llega al final de las listas. `test_apps_windows.py` busca «xbox» también en el nombre interno de cada app (por ejemplo, «Game Bar» es `Microsoft.XboxGamingOverlay`). Si la PC no tiene la app de prueba WorldNationalParks, la parte de desinstalación simulada se salta con su motivo.
- **`test_residuos.py` sigue usando una clave real de HKCU** (solo la de la app falsa «Zebrafoo Tester») y carpetas reales de AppData y ProgramData creadas por la prueba, como antes. Todo se borra al terminar, también si la prueba falla.
- **Versión de ejemplo en las pruebas del actualizador:** `test_actualizaciones.py` y `test_actualizador_seguro.py` usaban `v1.0.30` como «versión más nueva». Con la app ya en 1.0.30 esas pruebas fallaban, así que ahora usan `v9.0.0`, que siempre es más nueva.
- **Push:** el remoto de la Pi en esta PC se llama `pi`, rama `main`.

## Actualizador más seguro (v1.0.29)

Al actualizar a la 1.0.27 con el botón, la app nueva no abrió («Failed to load Python DLL … python314.dll»). La instalación estaba bien: el problema era el orden. La app abría el instalador y **después** se cerraba, así que el instalador podía correr mientras el programa viejo seguía vivo. Ahora el botón hace esto:

1. **Descarga y verifica.** Además del tamaño, si la release trae el archivo `<instalador>.sha256`, la app lo descarga, calcula el SHA-256 del instalador y lo compara. Si no coincide, borra la descarga, muestra «El instalador descargado no coincide con el publicado (falló la verificación SHA-256). Se borró y no se instaló nada.» y no instala nada. Las releases viejas sin `.sha256` siguen verificándose solo por tamaño.
2. **Se cierra antes de instalar.** La app copia su propio `.exe` a `%TEMP%\PCMasterClear-actualizar\PCMasterClear-ayudante.exe`, lo abre en modo ayudante y se cierra. El ayudante espera a que los procesos de la app terminen (el `.exe` de un solo archivo usa dos procesos y espera a los dos), deja 2 segundos más de margen y recién entonces corre el instalador. Si la app no termina de cerrarse en 60 segundos, no instala y lo explica.
3. **Comprueba que la versión nueva abre.** Cuando el instalador termina, el ayudante abre el programa instalado (la ruta sale del registro de Windows) y espera a que aparezca su ventana y siga abierta unos segundos. Si se cierra enseguida, o no aparece ninguna ventana en 30 segundos (como pasó con el error de la DLL, que deja el proceso esperando), muestra: «La actualización se instaló, pero PC Master Clear no pudo abrirse. Vuelve a instalarlo como administrador: haz clic derecho en el instalador y elige «Ejecutar como administrador».», con la ruta del instalador.

**Decisiones tomadas:**
- **El ayudante es una copia temporal del mismo programa** (`--ayudante-actualizacion`), no un script aparte. Así no hay dependencias nuevas, la lógica está en Python y se prueba (`src/pcmc/ayudante.py`). Es una copia, y no el `.exe` instalado, para que el instalador pueda reemplazar ese archivo. La copia queda en `%TEMP%` y se sobrescribe en la próxima actualización.
- **El instalador corre en modo `/SILENT`** (con su barra de progreso y el botón Cancelar, pero sin las páginas del asistente). Antes se abría el asistente completo. El cambio evita que el asistente abra la app al final al mismo tiempo que el ayudante, que es quien la abre para comprobar que funciona. La actualización sigue empezando solo cuando pulsas el botón: nunca instala sola.
- **Si el instalador no corre** (se cancela, se responde «No» al permiso de Windows o falla), el ayudante vuelve a abrir la versión que ya tenías y avisa que no se instaló. Antes, en ese caso la app no se cerraba. Ahora ya está cerrada cuando el instalador pide el permiso, así que el ayudante la vuelve a abrir.
- **Si el `.sha256` está en la release pero no se puede leer** (sin internet, archivo vacío o sin un hash válido), no se instala: se trata como una descarga fallida. Se acepta el formato `<hash>` solo o `<hash>  <nombre>`, sin distinguir mayúsculas. El archivo tiene que llamarse exactamente como el instalador más `.sha256` (por ejemplo `PC.Master.Clear.Setup.1.0.29.exe.sha256`) y venir de GitHub.
- **«Sigue abierta»** quiere decir que apareció una ventana de PC Master Clear y que, 4 segundos después, el proceso sigue vivo o la ventana sigue visible. Esto cubre también el caso sin permisos: la app muestra el aviso de administrador y se vuelve a abrir como otro proceso.
- **La primera actualización con el ayudante será de la 1.0.29 a una versión posterior.** Actualizar desde la 1.0.28 o anteriores todavía usa el orden viejo, porque ese código es el de la app instalada.
- **Push:** el repositorio central de la Pi se llama `pi` en esta PC (no `origin`), así que se subió a `pi`, rama `main`.

**Probado aquí:** `test_actualizador_seguro.py` (22 pruebas con simulaciones y reloj falso: verificación por hash, orden, comprobación después de instalar, mensajes en español e inglés y entrada por `main.py`). En Windows real también se comprobaron las piezas del ayudante sin instalar nada: detecta si un proceso está vivo, corre un «instalador» de prueba y lee su código de salida, encuentra la ruta instalada en el registro y detecta la ventana de la app.

**Pendiente de probar en tu PC:** una actualización completa con el botón, cuando la 1.0.29 esté instalada y haya una release más nueva con su `.sha256`.

## Aviso de versión anterior y redimensionado suave de verdad (v1.0.28)

**Aviso al instalar una versión anterior.** Si ya tienes instalada una versión más nueva y corres el instalador de una más vieja, ahora el instalador pregunta antes de empezar: «Tienes instalada la versión X.Y.Z, que es más reciente que la versión A.B.C que vas a instalar. ¿Seguro que quieres instalar una versión anterior?», con **Sí** y **No**. «No» cancela la instalación. «Sí» instala la versión anterior, por ejemplo para volver a una que funcionaba si la nueva salió con un fallo. Es solo un aviso, nunca un bloqueo. Sin versión instalada, o con una igual o más vieja que la del instalador, se instala normal sin preguntar nada.
- **Cómo lo sabe:** el código va en la sección `[Code]` de `PC Master Clear.iss`. Lee la versión instalada (`DisplayVersion`) de la clave de desinstalación que Inno Setup creó al instalar: `HKLM\Software\Microsoft\Windows\CurrentVersion\Uninstall\{51AE9A5D-…}_is1`. Busca en la vista de 32 bits, luego en la de 64 bits y luego en la del usuario. Compara las versiones número por número (1.0.10 es mayor que 1.0.9; 1.0 es igual a 1.0.0), igual que el aviso de actualizaciones de la app.
- **Decisiones tomadas:**
  - Si se instala en silencio con `/SUPPRESSMSGBOXES`, se toma «Sí», para que una instalación automática nunca quede bloqueada.
  - El mensaje sale en el idioma elegido en el instalador (español o inglés).
  - Los acentos del mensaje van escritos como códigos de carácter (`#243` para «ó», etc.). Así el `.iss` sigue siendo solo ASCII y el texto se ve bien aunque Inno Setup lea el archivo como ANSI o como UTF-8.
  - Una versión que no se puede leer (texto raro en el registro) cuenta como 0: en ese caso no se avisa y se instala normal.
- **Sin probar en Windows:** en la Pi no hay Inno Setup ni compilador de Pascal. La sintaxis del `[Code]` se comprueba al compilar con `build.ps1` en la PC, y el aviso real hay que verlo una vez: instalar la 1.0.28 y luego correr el instalador de la 1.0.27.

**Redimensionado suave de verdad.** Se midió en la Pi, con la ventana real en una pantalla virtual (Xvfb), simulando que se arrastra la esquina en pasos de 4 px. La agrupación cada 40 ms de la 1.0.27 no resolvía el problema por tres causas reales:
1. **La barra de desplazamiento de customtkinter forzaba redibujos completos.** `CTkScrollbar` termina cada dibujo con `update_idletasks()`. Cada vez que una lista con barra (Limpieza, Configuración, las tablas, el menú) cambiaba de tamaño, la barra obligaba a acomodar y redibujar **toda la ventana** en ese instante, y en cadena. Era cerca del 70 % del tiempo de cada paso. Ahora la barra se dibuja igual, pero sin forzar nada: Tk la muestra en su redibujo normal. Además, varios movimientos en el mismo ciclo dan un solo dibujo.
2. **Los ajustes propios seguían corriendo durante el arrastre.** 25 veces por segundo se volvían a partir los textos de unas 40 filas de Limpieza (unos 20 cambios por paso). Eso cambiaba alturas y obligaba a reacomodar y redibujar toda la lista. Ahora, **mientras la ventana cambia de tamaño no corre ningún ajuste propio** (textos, barras de botones, columnas, menú): pack/grid y sus pesos acomodan solos. Cuando el tamaño deja de cambiar durante 150 ms, todo lo pendiente corre una sola vez con el tamaño final. Los botones de la derecha de las barras ahora se miden desde el borde derecho, así que lo siguen solos durante el arrastre.
3. **customtkinter redibujaba lo que no se ve y llamaba a Python de más.**
   - En cada paso volvía a dibujar el fondo de cada marco y etiqueta que cambiaba de tamaño, incluso los **transparentes**, cuyo dibujo es invisible porque es del mismo color que su fondo. Esos ya no se redibujan.
   - Dibujaba las filas que quedan **más abajo del borde** de la ventana. Esas se dibujan al soltar o en cuanto entran a la vista.
   - El manejador de tamaño de la ventana principal se llamaba desde Python por **cada** widget que cambiaba de tamaño. Ahora Tk lo filtra y solo lo llama con los eventos de la propia ventana.
   - El de cada widget recibía los 19 datos del evento, cuando solo usa el ancho y el alto. Ahora recibe solo esos dos.

| Por paso del arrastre (Pi + Xvfb) | Limpieza | Configuración | Apps |
|---|---|---|---|
| Antes (1.0.27) | 82 ms (máx. 111) | 44 ms | 26 ms |
| Ahora (1.0.28) | 39 ms (máx. 49) | 24 ms | 14 ms |

En Limpieza, los redibujos de customtkinter por paso bajaron de 48 a 18, los cambios de ancho de texto de 20 a 0 y las llamadas de eventos a Python de unas 280 a unas 30. La Pi es varias veces más lenta que una PC, así que en Windows cada paso debería quedar bastante por debajo de los 16 ms que caben en un cuadro de 60 Hz. Lo que queda es trabajo de Tk mismo (acomodar y pintar en C) y el dibujo de las tarjetas visibles, que es necesario para que su fondo redondeado se estire.

**Decisiones tomadas:**
- **Esperar a que la ventana se quede quieta, en vez de agrupar cada 40 ms** (cambia la decisión de la 1.0.27). Mientras se arrastra, los textos conservan el corte de línea anterior. Al agrandar no se nota. Al achicar mucho sin parar (por ejemplo, de 1700 a 1100 px de ancho), los textos largos de las filas de Limpieza se ven cortados a la derecha hasta que la ventana se queda quieta 150 ms (no hace falta soltar el botón del ratón). Entonces se parten bien. Volver a partirlos durante el arrastre es justo el trabajo pesado que lo hacía entrecortado, así que se eligió la fluidez. Al terminar, todo queda igual que antes.
- **Los arreglos a customtkinter se aplican desde `ui_common.py`, sin modificar la librería.** Cada uno revisa que la pieza exista antes de tocarla; con otra versión de customtkinter, lo que no encaje se deja como estaba. Se midió con customtkinter 5.2.2, que es la versión actual.
- **No se activó el doble búfer de Windows (`WS_EX_COMPOSITED`).** La medición muestra que el tirón venía del trabajo por evento, no de cómo Windows pinta la ventana. Ese modo de Windows no se puede probar desde la Pi y a veces trae efectos raros (ventanas que no se repintan, más uso de CPU). Si en la PC todavía se ve parpadeo en los bordes al arrastrar, ese sería el siguiente paso.
- **Push:** desde la Pi, el repositorio central es el remoto `origin` (`Proyectos/Repositorios/PC Master Clear.git`). En la PC ese mismo repositorio se llama `pi`. Se subió a `origin`, rama `main`, sin tocar GitHub.

**Pruebas nuevas:**
- **`test_aviso_version_anterior.py`.** Prueba la comparación del instalador con casos: instalada más nueva, igual o más vieja, 1.0.10 contra 1.0.9, partes que faltan, texto raro. Comprueba que ordena igual que el aviso de actualizaciones de la app. También fija el texto exacto de las funciones Pascal que copia, lee del `.iss` el mensaje real con sus acentos en los dos idiomas y revisa que solo «No» cancele.
- **`test_resize_e_instancia.py`, ampliada.**
  - Con reloj falso: mientras la ventana cambia de tamaño, los ajustes no corren, y al quedarse quieta corren una vez, con un solo temporizador para toda la ventana.
  - Con la ventana real: arrastra la esquina en Limpieza, Apps y Configuración (agrandando y achicando) y comprueba que durante el arrastre no corre ningún ajuste propio ni se parte ningún texto. Después espera el tiempo real de calma, sin atajos, y comprueba que el resultado final es correcto: textos partidos al ancho real, fondos dibujados al tamaño real y botones dentro de su barra.
  - También comprueba que lo transparente y lo que está fuera de la ventana no se redibuja al arrastrar, que la barra no fuerza redibujos, que varios `set()` dan un solo dibujo y que los filtros de eventos están puestos.
  - Ahora también corre en Linux con Xvfb, simulando `winreg`, igual que `test_responsivo.py`.
  - Se comprobó que detecta roturas: se desactivó a propósito el dibujo aplazado, la ejecución al soltar y el temporizador durante el arrastre, y en cada caso fallaron las pruebas que corresponden.

**Resultado de la suite en la Pi (Linux + Xvfb):**
- Pasan `test_actualizaciones`, `test_aviso_version_anterior`, `test_desinstalacion` y `test_resize_e_instancia` (las 4 omitidas son del bloqueo de instancia, que usa `msvcrt` y solo existe en Windows).
- `test_boton_actualizar` también pasa si se corre con las simulaciones de Windows.
- En `test_responsivo` pasan 17 de 18. La que falla (`test_dialogo_de_residuos_en_su_minimo`: dos botones del diálogo de residuos piden 42 px de alto y tienen 37 a 1100 × 680) **ya fallaba igual en la 1.0.27** con la fuente de Linux; se comprobó corriendo esa versión. No se tocó porque arreglarla cambia el diseño de ese diálogo.
- Las demás (`test_apps_windows`, `test_aviso_admin`, `test_rendimiento`, `test_residuos`, `test_limpieza_programas`, `test_liberado`) necesitan Windows (`winreg`, rutas y comandos de Windows) y hay que correrlas en la PC.

## Redimensionado más ligero y una sola copia abierta (v1.0.27)

**Redimensionado más suave.** Al arrastrar el borde de la ventana, Windows avisa por cada píxel de cambio. Antes, en cada aviso, cada fila de Limpieza recalculaba el ancho de sus textos, cada barra de botones se volvía a acomodar, cada tabla recalculaba sus columnas (midiendo los títulos) y el menú lateral recalculaba su desplazamiento. Eran decenas de recálculos por cada movimiento del ratón. Ahora esos avisos se agrupan: el trabajo corre como mucho una vez cada 40 ms, con el tamaño de ese momento, y se salta si nada cambió (mismo ancho, mismos elementos). No se crea ni se destruye ningún widget al cambiar el tamaño. El diseño, los textos, los colores y las posiciones son los mismos.

**Una sola copia.** Si el programa ya está abierto y se abre otra vez (desde el menú Inicio, por ejemplo), no se abre una segunda ventana: la que ya estaba vuelve al frente (y se restaura si estaba minimizada). Para saberlo, la app toma un bloqueo sobre `C:\ProgramData\PCMasterClear\instancia.lock`. Windows lo suelta solo cuando el programa se cierra, también si se cierra de golpe, así que nunca queda bloqueado. La actualización no cambia: la app se cierra antes de que corra el instalador y el bloqueo queda libre.

**Decisiones tomadas:**
- **Agrupar en vez de esperar a soltar el borde.** Un recálculo cada 40 ms mantiene los textos y botones acomodados mientras se arrastra. Esperar a soltar el borde dejaría textos cortados durante el arrastre. *(En la 1.0.28 esta decisión cambió: ese recálculo durante el arrastre era parte del tirón. Ver la sección de la 1.0.28.)*
- **Permisos de administrador.** La copia sin permisos suelta el bloqueo antes de mostrar el aviso de permisos, porque la copia que se reabre como administrador tiene que poder tomarlo. Si no se dan los permisos y la app se abre en modo «solo ver», vuelve a tomar el bloqueo. Consecuencia: mientras el aviso de permisos está en pantalla, abrir otra vez el programa muestra otro aviso (no hay ventana principal que traer). Las dos copias se resuelven al dar los permisos: la segunda trae al frente a la primera.
- **Si el archivo de bloqueo no se puede usar** (por ejemplo, la carpeta no se puede crear), la app se abre normal, como antes. Así el bloqueo nunca impide abrir el programa. Si la copia de administrador creó el archivo y otra copia no puede escribirlo, lo abre solo para leer: el bloqueo funciona igual.
- **La limpieza programada** (`--limpieza-programada`) no usa el bloqueo, porque no abre ventana y corre aunque la app esté abierta, igual que antes.
- **Ventana a traer al frente:** primero se busca por su título exacto (`FindWindowW`). Si no aparece (por ejemplo, con el aviso «sin permisos de administrador» en el título, que cambia con el idioma), se busca cualquier ventana «PC Master Clear» seguida de una versión.
- **No se probó a mano** el caso de una copia sin permisos que intenta traer al frente a una copia de administrador (Windows puede limitarlo). En el peor caso la ventana no sube, pero tampoco se abre una segunda copia.
- **Push:** en esta PC el repositorio central de la Pi se llama `pi` (no `origin`), así que se subió a `pi`, rama `main`.

**Pruebas:** `test_resize_e_instancia.py` (se ejecuta con `python -m unittest discover -s tests -p "test_resize_e_instancia.py"`). Comprueba que una ráfaga de eventos de tamaño produce un solo recálculo por fila, por barra de botones y en el menú, que cambiar el tamaño no crea ni destruye widgets, que el bloqueo detecta una segunda copia (también desde otro proceso), que un cierre brusco lo deja libre, que con otra copia abierta `main()` no crea ventana y que con el bloqueo libre arranca normal y lo suelta al cerrar. `test_responsivo.py` ejecuta el trabajo de redimensionado pendiente antes de revisar cada tamaño. Toda la suite pasa. En `test_rendimiento.py`, la pausa más larga al abrir pantallas bajó de 1,36 s (v1.0.26, «abrir manual») a 0,20 s. Ese script imprime flechas «→» y en una consola cp1252 se cae al imprimirlas: se corrió con `PYTHONIOENCODING=utf-8`. `test_aviso_admin.py` necesita argumentos (`es dark rechaza no`, etc.).

## Botón de actualización debajo de Manual de usuario (v1.0.26)

Cuando hay una versión más nueva, el botón verde **«Actualizar a la X.Y.Z»** ahora es el último elemento del menú lateral, justo debajo de **Manual de usuario**. Antes salía arriba, debajo de «versión …». Como está dentro del menú, se desplaza junto con él si la ventana es bajita. Todo lo demás es igual: solo aparece si hay una versión más nueva, al pulsarlo descarga el instalador y cierra la app, y al cambiar de idioma vuelve a su sitio.

**Decisiones tomadas:** el botón ocupa todo el ancho del menú, como los demás ítems, y tiene un poco más de espacio arriba para separarse de «Manual de usuario». En esta PC el repositorio central de la Pi se llama `pi` (no `origin`), así que el push se hizo a `pi`, rama `main`.

## Liberado real (v1.0.24)

**Por qué el número anterior podía verse más grande que el espacio real:** el programa sumaba el tamaño de cada archivo borrado. Eso no es lo que el disco libera: un mismo archivo puede aparecer en varias rutas (enlaces duros, muy comunes en Windows.old y WinSxS) y se contaba varias veces; los archivos comprimidos por NTFS ocupan menos de lo que pesan; y Windows vuelve a crear temporales y cachés al momento.

**Ahora:**
- El total principal es **«Liberado real (medido en el disco)»**: espacio libre en C: después menos antes, nunca negativo. Es lo que se ve al terminar, en el registro y en el Historial.
- **«Suma de tamaños de archivos borrados»** queda como dato informativo, y la columna por categoría se llama «Tamaño borrado».
- Si durante la limpieza quedó menos espacio libre que al empezar, el total es 0 y una nota lo explica.
- El total de «Analizar» se llama **«Tamaño total encontrado (estimación)»**.

**Decisiones tomadas:**
- **Windows.old no se podía borrar:** un error de programación hacía fallar esa limpieza antes de borrar nada. Se corrigió, porque sin eso no hay nada que medir. A la vez se **quitó `icacls /T`**: se comprobó que sigue los enlaces de carpetas y cambia permisos de archivos que están fuera (Windows.old tiene enlaces hacia carpetas vivas). Sin ese paso, los archivos protegidos se saltan, así que el borrado puede quedar parcial. Lo que se elige borrar no cambió.
- **Windows Update:** el mismo error impedía volver a arrancar los servicios (`wuauserv` y `bits`) después de limpiar y perdía el resultado de esa categoría. Corregido.
- **El espacio «antes» se mide después de crear el punto de restauración**, para que lo que ocupa el punto no se reste de lo liberado.
- **La limpieza programada** usa la misma medición, para que el Historial no mezcle dos criterios. Las entradas anteriores a la 1.0.24 conservan su número viejo (suma), también dentro de «Total liberado».
- **El caso parcial de Windows.old no se tocó**, como se pidió. Su cifra por categoría sigue siendo tamaño escaneado menos lo que quedó; solo el mensaje usa lo medido. El total general sí es medido.
- **Aviso cortado en la lista de lo que se borra:** `test_responsivo.py` ya fallaba en Windows con la 1.0.23 (con la ventana chica, la tabla aplastaba el aviso). Se corrigió acomodando la tabla al final, porque toda la suite debía pasar.
- **Límite:** solo se mide C:. Lo que se vacíe de la Papelera en otras unidades aparece en la suma, pero no en el liberado.
- **Push:** en esta PC el repositorio central de la Pi se llama `pi` (no hay `origin`), así que se subió a `pi`, rama `main`.
- `pytest` no está instalado en esta PC: las pruebas se corrieron con `unittest`, que es compatible.

## Diseño responsivo (v1.0.23)

La ventana se adapta al tamaño: al achicarla o agrandarla nada se distorsiona, se encima ni se corta. El tamaño mínimo sigue siendo **1100 × 680**. A 1000 × 640 el botón «Analizar» de la pantalla Limpieza ya no cabe, y bajar más exigiría rediseñar esa cabecera.

Solo cambió **cómo se acomoda** el diseño. Colores, textos y funciones son los mismos. En 1280 × 800 casi todo se ve igual que antes. Hay dos excepciones, y son arreglos: en la 1.0.22 ya se cortaban a ese tamaño los botones «Desinstalar seleccionados» y «Buscar residuos» (Apps) y «Seleccionar todo» (Apps de Windows); ahora pasan a una segunda línea. Y las columnas de Inicio se ajustan un poco para no pasarse del borde.

- **Menú lateral:** la cabecera y el pie (Configuración, Donar, «100% local · sin anuncios · sin telemetría» y el aviso «Sin administrador») quedan fijos y siempre visibles. El menú del medio se desplaza con la ruedita; su barra solo aparece si el menú no cabe (con 680 px de alto sí aparece).
- **Barras de botones** (Disco, Duplicados, Inicio, Apps, Apps de Windows, Restauración, Historial, y la fila de días y horas de Configuración): si todo cabe, quedan en una línea como antes; si no, los botones pasan a la línea de abajo.
- **Tablas** (Disco, Duplicados, Inicio, Apps, Apps de Windows, Restauración, Historial, residuos y resumen de la limpieza): las columnas se achican juntas sin bajar de lo que mide su título. La tabla no se corta ni se desplaza hacia un lado sin querer.
- **Textos:** los subtítulos de cada pantalla, los avisos, las descripciones del Manual y de Configuración, y los mensajes de los diálogos se parten en más líneas al achicar la ventana. En ventanas grandes el ancho máximo es el de siempre.
- **Resumen de la limpieza:** los botones de abajo se acomodan primero, así no se aplastan. El diálogo tiene como mínimo su tamaño de diseño (720 × 560), para que la tabla no desaparezca.
- **Diálogos con tamaño fijo** (lista de lo que se borra, resumen, residuos, avisos, privacidad): conservan su tamaño. Solo se ajustaron los textos que podían cortarse al cambiarlo.

No se añadió ningún texto visible, así que `i18n_en.py` no cambió. No se tocó el código de privacidad de la 1.0.21 ni el flujo de desinstalación de la 1.0.22. Las cadenas sin traducir de `programada.py` y `ui_settings.py` se dejaron como estaban; en `ui_settings.py` solo cambió la distribución de la pantalla.

## Qué NUNCA toca
Documentos, Escritorio, Imágenes, Videos, Música, Descargas, la carpeta de tu usuario, Archivos de programa ni nada de Windows que esté fuera de las rutas de limpieza. El registro de Windows solo se toca en Residuos, y solo claves huérfanas de una app ya desinstalada, con respaldo .reg (v1.0.57). Además, nunca sigue accesos directos ni enlaces de carpetas.

## Pruebas
Toda la suite se corre junta con `python -m unittest discover -s tests` (desde la carpeta del proyecto). Ninguna prueba borra nada real. Desde la v1.0.30, `test_residuos.py`, `test_apps_windows.py`, `test_limpieza_programas.py`, `test_rendimiento.py` y `test_aviso_admin.py` también son pruebas de `unittest` (antes eran scripts). Las que necesitan pantalla se saltan si no la hay.

`test_responsivo.py` (v1.0.23) comprueba el diseño al cambiar el tamaño. Se ejecuta con `python -m unittest tests/test_responsivo.py` (desde la carpeta del proyecto). Tiene dos partes:
- **Lógica pura (siempre se ejecuta, sin pantalla):** reparto de anchos de columnas, líneas de la barra de botones, ancho de los textos y versión.
- **Ventana real (necesita pantalla):** recorre las 10 pantallas a 4 tamaños (1100 × 680, 1280 × 800, 1600 × 900 y 1920 × 1080), cambia el tamaño en caliente, revisa el pie del menú y los diálogos, y busca widgets que se salen de su contenedor, textos que piden más sitio del que tienen y columnas que suman más que la tabla. En Windows corre directo. En Linux necesita `DISPLAY` (por ejemplo, con Xvfb) y simula `winreg` y `ctypes.windll`. Sin pantalla, esa parte se omite.


`test_actualizaciones.py` (v1.0.25) no se conecta a internet: simula las respuestas de GitHub. Se ejecuta con `python -m unittest tests/test_actualizaciones.py`. Cubre la comparación de versiones por números, la lectura de la release, la elección del instalador, los errores (sin internet, respuesta mal formada, release sin instalador), la descarga con verificación del tamaño (y el borrado si no coincide) y que solo se descargue desde GitHub por https. Las pruebas de interfaz ponen `PCMC_NO_UPDATE_CHECK=1` para no consultar GitHub.

`test_desinstalacion.py` (v1.0.22) usa solo **mocks**: no abre ventanas, no toca el registro real ni borra nada. Se ejecuta con `python -m unittest discover -s tests -p "test_desinstalacion.py"` (desde la carpeta del proyecto). Cubre los reintentos, cuándo se ofrece «Forzar», el chequeo de seguridad (qué rutas prohíbe), la espera de 3 minutos con reloj falso, el forzado con un registro simulado (que solo borra la clave exacta), los textos en inglés y la versión.

**Sin probar en Windows real (pendiente de revisar en una PC con pantalla):**
- Las casillas, el botón con el contador, «Seleccionar todo» y «Quitar selección», y el diálogo de «Forzar»: solo se revisó que compilen y que las reglas de decisión sean correctas. Falta ver el tamaño y la posición de la casilla en la fila y que un clic en la casilla no cambie el resto de la selección.
- El cierre de programas abiertos (`taskkill` y `psutil`) no se ejecutó con programas reales.
- El forzado no se ejecutó contra una entrada real del registro ni contra carpetas reales de Roblox u otro programa.
- No se confirmó la causa exacta por la que Roblox sigue registrado después de su desinstalador. El cambio hace que el programa espere 3 minutos y reintente, pero no corrige el desinstalador de Roblox si este falla por sí mismo.
- Los demás `tests\*.py` (interfaz real) no se pudieron ejecutar fuera de Windows.
- **Diseño responsivo (v1.0.23), revisión visual pendiente:** Erick debe verlo en su PC. Lo que no se pudo probar aquí:
  - Con la fuente real de Windows (Segoe UI). Aquí no existe; se usó Liberation Sans, que tiene medidas parecidas a Arial. Con DejaVu Sans, más ancha, el botón «Donar para el cafecito» del menú se corta un poco.
  - Escalado de pantalla de Windows (125 % o 150 %).
  - Tablas con datos reales. Aquí estaban vacías, porque los escaneos de Windows no existen en Linux. Un texto muy largo dentro de una celda se corta dentro de su columna, igual que antes.
  - Diálogos con datos reales y el aviso de UAC.
  - Cómo se siente la barra del menú cuando aparece (a 680 px de alto).

`test_liberado.py` (v1.0.24) comprueba el liberado medido con enlaces duros reales en una carpeta temporal y el espacio en disco simulado. Se ejecuta con `python -m unittest discover -s tests -p "test_liberado.py"`. No se probó con un Windows.old real.

## Para volver a compilar
Ejecuta `build.ps1` (necesita Python con customtkinter y PyInstaller, e Inno Setup para el instalador). Deja la carpeta `dist\PC Master Clear <versión>\`, el instalador `dist\installer\<versión>\PC Master Clear Setup <versión>.exe` y su archivo `PC.Master.Clear.Setup.<versión>.exe.sha256` (cada versión en su propia carpeta, junto a las anteriores). El código está en `src\`.
