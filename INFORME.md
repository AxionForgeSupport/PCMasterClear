# PC Master Clear 1.0.27: qué hace y cómo se usa

**Programa:** `dist\PC Master Clear <versión>.exe`, por ejemplo `PC Master Clear 1.0.27.exe` (un solo archivo, no necesita instalarse).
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

**Residuos tras desinstalar (en Apps):** cuando el desinstalador termina, el programa busca automáticamente lo que esa app dejó: carpetas en Archivos de programa, AppData y ProgramData, carpetas con su nombre en Documentos, y accesos directos huérfanos en el Escritorio y en el menú Inicio. Después te muestra la lista con casillas (todas marcadas) y el total. Puedes desmarcar lo que quieras conservar y presionar "Eliminar seleccionados". Antes de borrar te pide confirmación y crea un punto de restauración. Lo eliminado se envía a la Papelera y queda anotado en el Historial. Con el botón "Buscar residuos" puedes hacer lo mismo con una app que desinstalaste antes. El programa nunca marca carpetas genéricas o compartidas (Microsoft, Windows, Common Files, Google, NVIDIA, etc.) ni carpetas de otros programas que siguen instalados, y no toca el registro de Windows.

**Apps de Windows:** debajo de Apps en el menú. Muestra las apps de la Microsoft Store instaladas para tu usuario, ordenadas por nombre, con buscador, editor, versión y tamaño. Las apps críticas del sistema (Microsoft Store, barra de tareas y menú Inicio, Seguridad de Windows, librerías como VCLibs, UI.Xaml o .NET) no aparecen nunca. Las que son de Windows aparecen marcadas como "Sistema" y piden una confirmación extra. "Desinstalar" pide confirmación y quita la app solo para tu usuario (se puede reinstalar desde la Tienda). Cada app tiene una casilla: marca varias y presiona "Desinstalar seleccionados (n)" para quitarlas todas con una sola confirmación (las de "Sistema" siguen pidiendo la confirmación extra); al final verás un resumen. "Seleccionar todo" y "Quitar selección" ayudan. Esta pantalla no usa el desinstalador de Windows, así que no tiene reintentos ni "Forzar". Luego busca sus residuos, igual que con los programas clásicos. Todo queda en el Historial.

**6. Restauración:** muestra tus puntos de restauración. Puedes crear uno nuevo o borrar los viejos (el más reciente siempre se conserva). También tiene un botón para abrir "Restaurar sistema" de Windows.

**7. Historial:** muestra cada limpieza con su fecha, el espacio liberado y lo que se borró. El registro detallado de cada archivo se guarda en `C:\ProgramData\PCMasterClear\registros`.

## Configuración (idioma y tema)
Abajo del todo en el menú, separado por una línea, está **⚙ Configuración**. Ahí eliges:
- **Idioma:** Español o English. Al cambiarlo, todo el programa cambia de inmediato, incluido el Manual.
- **Tema:** Modo oscuro o Modo claro. Al cambiarlo, todo el programa cambia de inmediato.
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

## Redimensionado más ligero y una sola copia abierta (v1.0.27)

**Redimensionado más suave.** Al arrastrar el borde de la ventana, Windows avisa por cada píxel de cambio. Antes, en cada aviso, cada fila de Limpieza recalculaba el ancho de sus textos, cada barra de botones se volvía a acomodar, cada tabla recalculaba sus columnas (midiendo los títulos) y el menú lateral recalculaba su desplazamiento. Eran decenas de recálculos por cada movimiento del ratón. Ahora esos avisos se agrupan: el trabajo corre como mucho una vez cada 40 ms, con el tamaño de ese momento, y se salta si nada cambió (mismo ancho, mismos elementos). No se crea ni se destruye ningún widget al cambiar el tamaño. El diseño, los textos, los colores y las posiciones son los mismos.

**Una sola copia.** Si el programa ya está abierto y se abre otra vez (desde el menú Inicio, por ejemplo), no se abre una segunda ventana: la que ya estaba vuelve al frente (y se restaura si estaba minimizada). Para saberlo, la app toma un bloqueo sobre `C:\ProgramData\PCMasterClear\instancia.lock`. Windows lo suelta solo cuando el programa se cierra, también si se cierra de golpe, así que nunca queda bloqueado. La actualización no cambia: la app se cierra antes de que corra el instalador y el bloqueo queda libre.

**Decisiones tomadas:**
- **Agrupar en vez de esperar a soltar el borde.** Un recálculo cada 40 ms mantiene los textos y botones acomodados mientras se arrastra. Esperar a soltar el borde dejaría textos cortados durante el arrastre.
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
Documentos, Escritorio, Imágenes, Videos, Música, Descargas, la carpeta de tu usuario, Archivos de programa ni nada de Windows que esté fuera de las rutas de limpieza. Tampoco limpia el registro de Windows. Además, nunca sigue accesos directos ni enlaces de carpetas.

## Pruebas
En la carpeta `tests\` hay pruebas automáticas que no borran nada real: `test_residuos.py`, `test_apps_windows.py`, `test_limpieza_programas.py` y `test_rendimiento.py`. Se ejecutan con `python tests\<nombre>.py` y necesitan Windows con pantalla.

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
Ejecuta `build.ps1` (necesita Python con customtkinter y PyInstaller). El código está en `src\`.
