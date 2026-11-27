# PC Master Clear 1.0.0: qué hace y cómo se usa

**Programa:** `dist\PC Master Clear.exe` (un solo archivo, no necesita instalarse).
Funciona 100% sin internet, sin anuncios y sin enviar nada a ningún lado.

Al abrirlo, el programa explica por qué necesita permisos de administrador. Presiona **Continuar** y, cuando Windows pregunte, responde **Sí**. Si eliges "Abrir solo para ver", puedes mirar todo, pero no limpiar.

## Los 7 módulos (menú de la izquierda)

**1. Limpieza (pantalla principal)**
Presiona **Analizar**: verás cada categoría con su tamaño y, arriba, el total que puedes liberar. Marca o desmarca las casillas. Con "Ver lista" ves cada archivo. Al presionar **Limpiar** aparece la lista exacta de lo que se borrará, y solo se borra si confirmas. Antes de borrar, el programa crea un punto de restauración. Mientras limpia verás una barra de progreso y un registro en vivo. Al final aparece un resumen con el espacio que se liberó.
- Vienen marcadas por defecto las categorías seguras: temporales, Papelera, caché de navegadores, restos de Windows Update, registros, volcados, miniaturas, sombreadores, Optimización de entrega e informes de errores.
- Vienen desmarcadas (⚠) las delicadas: Prefetch, cookies, Windows.old y DISM. Si marcas una con ⚠, tienes que confirmar que entiendes lo que hace.
- Si un archivo está en uso, se salta y queda anotado. El programa nunca cierra tus programas.

**2. Disco:** muestra qué carpetas ocupan más espacio y los 100 archivos más grandes. Puedes abrir la ubicación de un archivo o borrarlo de uno en uno. Lo que borras se envía a la Papelera. Los archivos de Windows y de los programas instalados están bloqueados.

**3. Duplicados:** busca archivos idénticos comparando su contenido. Por defecto busca solo en Descargas, y puedes agregar más carpetas. "Marcar copias extra" deja la copia más antigua de cada grupo. El programa no te deja borrar todas las copias de un archivo. Lo borrado va a la Papelera.

**4. Inicio:** muestra los programas que arrancan con Windows, con su impacto y lo que hace cada uno. "Desactivar" funciona igual que en el Administrador de tareas: no borra nada y lo puedes volver a activar.

**5. Apps:** muestra los programas instalados, del más pesado al más liviano, con un buscador. "Desinstalar" abre el desinstalador normal de ese programa.

**6. Restauración:** muestra tus puntos de restauración. Puedes crear uno nuevo o borrar los viejos (el más reciente siempre se conserva). También tiene un botón para abrir "Restaurar sistema" de Windows.

**7. Historial:** muestra cada limpieza con su fecha, el espacio liberado y lo que se borró. El registro detallado de cada archivo se guarda en `C:\ProgramData\PCMasterClear\registros`.

## Qué NUNCA toca
Documentos, Escritorio, Imágenes, Videos, Música, Descargas, la carpeta de tu usuario, Archivos de programa ni nada de Windows que esté fuera de las rutas de limpieza. Tampoco limpia el registro de Windows. Además, nunca sigue accesos directos ni enlaces de carpetas.

## Para volver a compilar
Ejecuta `build.ps1` (necesita Python con customtkinter y PyInstaller). El código está en `src\`.
