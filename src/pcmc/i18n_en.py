"""English translations. Key = original Spanish text."""

EN = {
    # --- Arranque / ventana
    "Continuar": "Continue",
    "Se necesitan permisos de administrador": "Administrator permission is needed",
    "Varias limpiezas tocan carpetas de Windows (temporales del sistema, restos de Windows Update, registros, Prefetch) y antes de limpiar se crea un punto de restauración. Para todo eso Windows pide permiso de administrador.\n\nAl presionar «Continuar», Windows te mostrará un aviso: elige «Sí».\nNada se borra sin que tú veas la lista y presiones «Limpiar».":
        "Several cleanups work in Windows folders (system temp files, Windows Update leftovers, logs, Prefetch), and a restore point is created before cleaning. Windows asks for administrator permission for all of that.\n\nWhen you press \"Continue\", Windows will show a prompt: choose \"Yes\".\nNothing is deleted until you see the list and press \"Clean\".",
    "No se dieron los permisos. Puedes intentarlo otra vez o abrir el programa solo para ver (sin limpiar).":
        "Permission was not granted. You can try again or open the program in view-only mode (no cleaning).",
    "Abrir solo para ver": "Open in view-only mode",
    "(sin permisos de administrador)": "(without administrator permission)",
    "versión {v}": "version {v}",
    "100% local · sin anuncios\nsin telemetría": "100% local · no ads\nno telemetry",
    "Sin administrador:\nsolo puedes ver, no limpiar": "No administrator:\nyou can look, but not clean",

    # --- Menú
    "Limpieza": "Cleanup",
    "Disco": "Disk",
    "Duplicados": "Duplicates",
    "Inicio": "Startup",
    "Apps": "Apps",
    "Restauración": "Restore",
    "Historial": "History",
    "Manual de usuario": "User manual",
    "Configuración": "Settings",

    # --- Motivos y mensajes de limpieza
    "en uso por otro programa": "in use by another program",
    "acceso denegado (en uso o protegido)": "access denied (in use or protected)",
    "ya no existe": "no longer exists",
    "ya no existía": "was already gone",
    "El tamaño se mide al terminar": "The size is measured when it finishes",
    "Abiertos: {apps}. Ciérralos para limpiar más.": "Open: {apps}. Close them to clean more.",
    "Abiertos: {apps}. Ciérralos antes.": "Open: {apps}. Close them first.",
    "Deteniendo el servicio Windows Update (wuauserv)...": "Stopping the Windows Update service (wuauserv)...",
    "Arrancando de nuevo el servicio Windows Update...": "Starting the Windows Update service again...",
    "Pidiendo a Windows que borre la caché de Optimización de entrega...": "Asking Windows to clear the Delivery Optimization cache...",
    "Ejecutando DISM (puede tardar varios minutos, no cierres el programa)...": "Running DISM (this can take several minutes, don't close the program)...",
    "No se pudo leer la Papelera: {e}": "Couldn't read the Recycle Bin: {e}",
    "Servicio Windows Update en marcha otra vez.": "Windows Update service is running again.",
    "Aviso: no se pudo confirmar que Windows Update arrancó (código {code}). Windows lo inicia solo cuando lo necesita.":
        "Note: couldn't confirm that Windows Update started (code {code}). Windows starts it on its own when needed.",
    "Tomando permisos de {p} (puede tardar)...": "Taking ownership of {p} (this can take a while)...",
    "Borrando {p}...": "Deleting {p}...",
    "Acción: DISM /Online /Cleanup-Image /StartComponentCleanup (el tamaño se mide al terminar)":
        "Action: DISM /Online /Cleanup-Image /StartComponentCleanup (size is measured when it finishes)",
    "DISM terminó bien.": "DISM finished successfully.",
    "DISM terminó con código {code}: {out}": "DISM finished with code {code}: {out}",
    "Borrado de la Papelera: {p}": "Deleted from the Recycle Bin: {p}",
    "Borrada la carpeta {p}": "Deleted the folder {p}",
    "Borrada en parte: {p} (quedan archivos protegidos). Liberado medido: {freed} bytes":
        "Partly deleted: {p} (protected files remain). Measured space freed: {freed} bytes",
    "DISM devolvió el código {code}": "DISM returned code {code}",
    "Cancelado por el usuario": "Cancelled by the user",
    "Borrado: {p}": "Deleted: {p}",
    "Saltado ({why}): {p}": "Skipped ({why}): {p}",
    "(carpeta completa: {n} archivos)": "(whole folder: {n} files)",
    "ruta no permitida": "path not allowed",
    "fuera de las rutas permitidas (protegido)": "outside the allowed paths (protected)",
    "es un enlace, no se toca": "it's a link, left untouched",
    "(parcial)": "(partial)",
    "Solo se pueden borrar archivos, de uno en uno.": "Only files can be deleted, one at a time.",
    "Este archivo es parte de Windows o de un programa instalado. No se puede borrar desde aquí.":
        "This file belongs to Windows or an installed program. It can't be deleted from here.",
    "Es un enlace; no se toca.": "It's a link; it's left untouched.",
    "Debe quedar al menos una copia de cada archivo.": "At least one copy of each file must remain.",
    "Comparando contenido... {n}/{total}": "Comparing contents... {n}/{total}",
    "carpeta del sistema": "system folder",
    "Revisando archivos... {n}": "Checking files... {n}",

    # --- Punto de restauración
    "Windows no pudo activar la Protección del sistema en C:. Puedes activarla a mano en Panel de control > Sistema > Protección del sistema.":
        "Windows couldn't turn on System Protection for C:. You can turn it on yourself in Control Panel > System > System Protection.",
    "Windows no pudo crear el punto de restauración por un problema interno. Inténtalo de nuevo más tarde.":
        "Windows couldn't create the restore point because of an internal problem. Please try again later.",
    "Una directiva de este equipo (por ejemplo, de tu empresa o escuela) no permite activar la Protección del sistema.":
        "A policy on this computer (for example, from your work or school) doesn't allow turning on System Protection.",
    "La Protección del sistema quedó activada en C:.": "System Protection is now turned on for C:.",
    "La Protección del sistema está apagada en tu disco C:.": "System Protection is turned off on your C: drive.",
    "Windows no dio permiso para crear el punto de restauración. Abre el programa como administrador.":
        "Windows didn't allow creating the restore point. Open the program as administrator.",
    "El servicio de copias de seguridad de Windows (Instantáneas de volumen) no respondió. Reinicia la PC e inténtalo de nuevo.":
        "The Windows backup service (Volume Shadow Copy) didn't respond. Restart your PC and try again.",
    "No hay espacio suficiente en C: para guardar el punto de restauración.": "There isn't enough space on C: to save the restore point.",
    "Crear el punto de restauración tardó demasiado. Inténtalo de nuevo en unos minutos.":
        "Creating the restore point took too long. Try again in a few minutes.",
    "Punto de restauración creado": "Restore point created",

    # --- Inicio (descripciones)
    "Programa de {comp}.": "Program by {comp}.",
    "Programa que se abre solo al iniciar Windows.": "A program that opens by itself when Windows starts.",

    # --- Pantalla Limpieza
    "0 MB, nada que limpiar": "0 MB, nothing to clean",
    "Libre ahora en C: {size}": "Free on C: right now: {size}",
    "Ver lista": "View list",
    "Tamaño": "Size",
    "Qué se borra": "What gets deleted",
    "Lista guardada": "List saved",
    "Detener": "Stop",
    "Ver registros guardados": "View saved logs",
    "Bienvenido. Presiona «Analizar» para ver cuánto espacio puedes liberar.": "Welcome. Press \"Analyze\" to see how much space you can free up.",
    "Nada se borra hasta que revises la lista y presiones «Limpiar».": "Nothing is deleted until you review the list and press \"Clean\".",
    "Análisis terminado.": "Analysis finished.",
    "Esto es exactamente lo que se va a borrar": "This is exactly what will be deleted",
    "Libre antes {a}, después {b}": "Free before {a}, after {b}",
    "Error: {e}": "Error: {e}",
    "=== Limpieza terminada: {size} liberados ===": "=== Cleanup finished: {size} freed ===",
    "No se creó el punto de restauración. NO se borró nada.": "The restore point wasn't created. NOTHING was deleted.",
    "Limpiar sin punto de restauración...": "Clean without a restore point...",
    "Resumen de la limpieza": "Cleanup summary",
    "Guardar lista en archivo": "Save list to a file",
    "Presiona «Analizar»": "Press \"Analyze\"",
    "Limpiar": "Clean",
    "Analizar": "Analyze",
    "Listo": "Done",
    "Deteniendo...": "Stopping...",
    "{name}: se medirá al limpiar": "{name}: will be measured when cleaning",
    "Primero analiza": "Analyze first",
    "Presiona «Analizar» para ver qué hay en esta categoría.": "Press \"Analyze\" to see what's in this category.",
    "Se necesita administrador": "Administrator needed",
    "Para limpiar, PC Master Clear necesita permisos de administrador (para crear el punto de restauración y limpiar carpetas de Windows). Cierra y vuelve a abrir el programa aceptando el aviso.":
        "To clean, PC Master Clear needs administrator permission (to create the restore point and clean Windows folders). Close the program, open it again and accept the prompt.",
    "Presiona «Analizar» antes de limpiar.": "Press \"Analyze\" before cleaning.",
    "Nada que limpiar": "Nothing to clean",
    "Las categorías elegidas no tienen nada que limpiar.": "The selected categories have nothing to clean.",
    "Limpieza cancelada. No se borró nada.": "Cleanup cancelled. Nothing was deleted.",
    "Ninguno: el usuario confirmó limpiar sin punto de restauración": "None: the user confirmed cleaning without a restore point",
    "Punto de restauración: {p}": "Restore point: {p}",
    "Espacio libre antes: {size}": "Free space before: {size}",
    "Total liberado: {size} · {d} borrados · {s} saltados": "Total freed: {size} · {d} deleted · {s} skipped",
    "¡Listo! Liberaste {size}": "Done! You freed {size}",
    "No se limpió nada: falta el punto de restauración.": "Nothing was cleaned: the restore point is missing.",
    "Protección del sistema apagada": "System Protection is off",
    "La Protección del sistema está apagada en tu disco C: y una directiva de este equipo (por ejemplo, de tu empresa o escuela) no permite activarla.":
        "System Protection is turned off on your C: drive, and a policy on this computer (for example, from your work or school) doesn't allow turning it on.",
    "No se pudo crear el punto de restauración": "Couldn't create the restore point",
    "Categoría": "Category",
    "Liberado": "Freed",
    "Borrados": "Deleted",
    "Saltados (en uso)": "Skipped (in use)",
    "Se mide al limpiar": "Measured when cleaning",
    "cargando...": "loading...",
    "lista_a_borrar": "list_to_delete",
    "Cancelar": "Cancel",
    "Cerrar": "Close",
    "Ninguna": "None",
    "Ordenar por": "Sort by",
    "Nombre": "Name",
    "Fecha de modificación": "Date modified",
    "Recomendadas": "Recommended",
    "Analizando": "Analyzing",
    "Analizando: {name}...": "Analyzing: {name}...",
    "Análisis terminado. Revisa las categorías y presiona «Limpiar».": "Analysis finished. Review the categories and press \"Clean\".",
    "Limpiar ahora": "Clean now",
    "Aviso: limpiando SIN punto de restauración (confirmado por el usuario).": "Note: cleaning WITHOUT a restore point (confirmed by the user).",
    "Creando punto de restauración...": "Creating restore point...",
    "Creando punto de restauración del sistema (puede tardar 1-2 minutos)...": "Creating a system restore point (this can take 1-2 minutes)...",
    "Punto de restauración creado: {p}": "Restore point created: {p}",
    "Limpiando: {name}...": "Cleaning: {name}...",
    "Espacio libre después: {size}": "Free space after: {size}",
    "Detenida por el usuario": "Stopped by the user",
    "Si la activas, Windows guardará los puntos de restauración usando hasta el 5% del disco, y la limpieza continuará.":
        "If you turn it on, Windows will store restore points using up to 5% of the drive, and the cleanup will continue.",
    "Detalle técnico guardado en el registro de errores.": "Technical details were saved to the error log.",
    "Por seguridad no se borró nada.": "For your safety, nothing was deleted.",
    "Ver registro detallado": "View detailed log",
    "(haz doble clic en una categoría para ver cada archivo)": "(double-click a category to see each file)",
    "{n} elementos": "{n} items",
    "Entiendo lo anterior y quiero continuar": "I understand the above and want to continue",
    "Texto": "Text",
    "Espacio que puedes liberar": "Space you can free up",
    "Categorías": "Categories",
    "Registro en vivo": "Live log",
    "Activando la Protección del sistema...": "Turning on System Protection...",
    "Activando la Protección del sistema en C:...": "Turning on System Protection for C:...",
    "La Protección del sistema está apagada en tu disco C:, por eso Windows no puede crear el punto de restauración.":
        "System Protection is turned off on your C: drive, so Windows can't create the restore point.",
    "Activar la Protección del sistema": "Turn on System Protection",
    "Aceptar": "OK",
    "Espacio liberado: {size}": "Space freed: {size}",
    "Espacio libre en C:  antes {a}  →  ahora {b}": "Free space on C:  before {a}  →  now {b}",
    "Punto de restauración creado antes de limpiar: {p}": "Restore point created before cleaning: {p}",
    "Los archivos que estaban en uso se saltaron sin cerrar ningún programa. Todo quedó anotado en el registro.":
        "Files that were in use were skipped without closing any program. Everything was recorded in the log.",
    "Error al analizar: {e}": "Error while analyzing: {e}",
    "Error en {name}: {e}": "Error in {name}: {e}",
    "BORRADO": "DELETED",
    "SALTADO": "SKIPPED",
    "Limpieza terminada": "Cleanup finished",
    "Entiendo los riesgos, limpiar sin punto de restauración": "I understand the risks, clean without a restore point",
    "Sí": "Yes",
    "Limpiar sin punto de restauración": "Clean without a restore point",
    "Sin un punto de restauración, si algo sale mal después de la limpieza NO podrás regresar la PC a como estaba con «Restaurar sistema».\n\nLa limpieza sigue las mismas reglas de siempre: solo borra lo que viste en la lista y nunca toca tus archivos personales.":
        "Without a restore point, if something goes wrong after the cleanup you will NOT be able to bring your PC back to how it was with \"System Restore\".\n\nThe cleanup follows the same rules as always: it only deletes what you saw in the list and never touches your personal files.",
    "Sé que no habrá punto de restauración": "I know there will be no restore point",

    # --- Manual
    "Qué hace cada parte de PC Master Clear y cómo usarla.": "What each part of PC Master Clear does and how to use it.",
    "Tu seguridad": "Your safety",
    "Consejo: si una opción tiene el símbolo ⚠, lee bien el aviso antes de marcarla.":
        "Tip: if an option has the ⚠ symbol, read the warning carefully before checking it.",
    "Es la pantalla principal. Encuentra y borra archivos que no sirven y ocupan espacio:":
        "This is the main screen. It finds and deletes useless files that take up space:",
    "• Archivos temporales de Windows y de las aplicaciones\n• Prefetch (datos de arranque rápido de programas)\n• Papelera de reciclaje\n• Caché de navegadores (Chrome, Edge y Firefox)\n• Restos de Windows Update\n• Archivos de registro (logs) de Windows\n• Volcados de memoria y minidumps (los que deja una pantalla azul)\n• Caché de miniaturas e iconos\n• Caché de sombreadores DirectX (gráficos de juegos)\n• Optimización de entrega (archivos de actualizaciones compartidas)\n• Informes de errores y bloqueos de programas":
        "• Windows and app temporary files\n• Prefetch (quick-start data for programs)\n• Recycle Bin\n• Browser cache (Chrome, Edge and Firefox)\n• Windows Update leftovers\n• Windows log files\n• Memory dumps and minidumps (left by a blue screen)\n• Thumbnail and icon cache\n• DirectX shader cache (game graphics)\n• Delivery Optimization (shared update files)\n• Program error and crash reports",
    "Cómo se usa:": "How to use it:",
    "1. Presiona «Analizar». Verás cuánto ocupa cada categoría y, arriba, el tamaño total encontrado (es una estimación).\n2. Marca o desmarca las casillas. Con «Ver lista» ves cada archivo de una categoría.\n3. Presiona «Limpiar». Aparece la lista EXACTA de lo que se va a borrar.\n4. Si estás de acuerdo, confirma con «Limpiar ahora».":
        "1. Press \"Analyze\". You'll see how much space each category takes and, at the top, the total size found (an estimate).\n2. Check or uncheck the boxes. \"View list\" shows every file in a category.\n3. Press \"Clean\". The EXACT list of what will be deleted appears.\n4. If you agree, confirm with \"Clean now\".",
    "Nada se borra sin que veas antes la lista. Antes de limpiar se crea un punto de restauración, por si quieres regresar la PC a como estaba. Al terminar verás un resumen con el espacio liberado.":
        "Nothing is deleted before you see the list. A restore point is created before cleaning, in case you want to bring your PC back to how it was. When it's done you'll see a summary with the space freed.",
    "Muestra qué carpetas y archivos ocupan más espacio en tu disco, de mayor a menor, y los 100 archivos más grandes. Así sabes dónde se te está yendo el espacio.":
        "Shows which folders and files take up the most space on your drive, from largest to smallest, plus the 100 largest files. That way you know where your space is going.",
    "Puedes abrir la ubicación de un archivo o borrarlo, de uno en uno. Lo que borras se envía a la Papelera. Los archivos de Windows y de los programas instalados están bloqueados.":
        "You can open a file's location or delete it, one at a time. What you delete goes to the Recycle Bin. Windows files and installed programs are locked.",
    "Busca archivos repetidos comparando su contenido (con un código llamado hash), no solo el nombre. Dos fotos con distinto nombre pero idénticas se detectan como duplicadas.":
        "Finds repeated files by comparing their contents (using a code called a hash), not just the name. Two identical photos with different names are detected as duplicates.",
    "Tú eliges cuáles borrar. El programa NUNCA borra todas las copias: siempre deja al menos una. «Marcar copias extra» deja la copia más antigua de cada grupo. Lo borrado va a la Papelera.":
        "You choose which ones to delete. The program NEVER deletes every copy: it always keeps at least one. \"Mark extra copies\" keeps the oldest copy in each group. Deleted files go to the Recycle Bin.",
    "Lista los programas que se abren solos al encender la PC, con su impacto en el arranque (alto, medio o bajo) y una línea que explica qué hace cada uno.":
        "Lists the programs that open by themselves when the PC starts, with their startup impact (high, medium or low) and one line explaining what each one does.",
    "Desactivar los que no usas hace que Windows arranque más rápido. No se borra nada: puedes volver a activarlos cuando quieras.":
        "Disabling the ones you don't use makes Windows start faster. Nothing is deleted: you can enable them again whenever you want.",
    "Muestra las aplicaciones instaladas, de la que más ocupa a la que menos, con un buscador.":
        "Shows your installed apps, from the largest to the smallest, with a search box.",
    "«Desinstalar» abre el desinstalador normal de Windows para ese programa. Solo tienes que seguir sus pasos.":
        "\"Uninstall\" opens the program's normal Windows uninstaller. Just follow its steps.",
    "Muestra los puntos de restauración del sistema. Con un punto puedes regresar la PC a como estaba ese día. Puedes crear uno nuevo o borrar los viejos (el más reciente siempre se conserva).":
        "Shows the system restore points. With a restore point you can bring your PC back to how it was that day. You can create a new one or delete old ones (the most recent one is always kept).",
    "Antes de cada limpieza el programa crea uno automáticamente. Si la «Protección del sistema» está apagada, te ofrece activarla con un clic.":
        "The program creates one automatically before every cleanup. If \"System Protection\" is turned off, it offers to turn it on with one click.",
    "Registro de cada limpieza: la fecha, lo que se borró y cuánto espacio se liberó.":
        "A record of every cleanup: the date, what was deleted and how much space was freed.",
    "Con «Ver registro» abres la lista detallada de cada archivo borrado o saltado.":
        "\"View log\" opens the detailed list of every file that was deleted or skipped.",
    "Nunca borra nada sin mostrarte antes la lista exacta y sin que tú lo confirmes.":
        "It never deletes anything without first showing you the exact list and getting your confirmation.",
    "Nunca toca Documentos, Escritorio, Imágenes (fotos), Videos, Música ni Descargas.":
        "It never touches Documents, Desktop, Pictures (photos), Videos, Music or Downloads.",
    "No toca el registro de Windows, salvo claves huérfanas de apps ya desinstaladas (con respaldo .reg).":
        "It doesn't touch the Windows registry, except orphaned keys of already uninstalled apps (with a .reg backup).",
    "Los residuos también pueden incluir claves del registro de Windows de esa app (en su propia sección de la lista). Esas NO van a la Papelera: antes de borrar cada clave se guarda un respaldo .reg, y también cuenta el punto de restauración. Si ejecutas el programa sin permisos de administrador, solo se buscan las claves de tu usuario.":
        "Leftovers can also include that app's Windows registry keys (in their own section of the list). Those do NOT go to the Recycle Bin: before each key is deleted a .reg backup is saved, and the restore point also counts. If you run the program without administrator permissions, only your user's keys are searched.",
    "Si un archivo está en uso, lo salta y lo anota. Nunca cierra tus programas.":
        "If a file is in use, it skips it and notes it down. It never closes your programs.",
    "Las opciones delicadas (DISM, Windows.old y cookies) vienen desmarcadas y piden confirmación.":
        "Sensitive options (DISM, Windows.old and cookies) are unchecked by default and ask for confirmation.",
    "Antes de limpiar crea un punto de restauración. Solo limpia sin él si tú lo confirmas expresamente.":
        "It creates a restore point before cleaning. It only cleans without one if you explicitly confirm it.",
    "Funciona 100% en local. Solo se conecta a internet para buscar actualizaciones en GitHub, sin enviar datos personales.":
        "It works 100% locally. It only goes online to check GitHub for updates, without sending any personal data.",

    # --- Disco
    "Carpetas más grandes": "Largest folders",
    "100 archivos más grandes": "100 largest files",
    "Listo: {n} archivos, {size}": "Done: {n} files, {size}",
    "Analizar disco": "Analyze disk",
    "% del total": "% of total",
    "Archivos": "Files",
    "Carpeta": "Folder",
    "Archivo": "File",
    "Carpeta no válida": "Invalid folder",
    "Escribe o elige una carpeta que exista.": "Type or choose a folder that exists.",
    "({n} carpetas sin acceso)": "({n} folders without access)",
    "Elige un archivo": "Choose a file",
    "Para borrar, ve a «100 archivos más grandes» y elige UN archivo.": "To delete, go to \"100 largest files\" and choose ONE file.",
    "Selecciona un solo archivo de la lista.": "Select a single file from the list.",
    "No se puede borrar": "Can't delete",
    "¿Borrar este archivo?": "Delete this file?",
    "Archivo borrado": "File deleted",
    "No se pudo borrar": "Couldn't delete",
    "Mira qué carpetas y archivos ocupan más espacio. Puedes abrir su ubicación o borrar un archivo que tú elijas (se envía a la Papelera).":
        "See which folders and files take up the most space. You can open their location or delete a file you choose (it goes to the Recycle Bin).",
    "Elegir...": "Browse...",
    "Se enviará a la Papelera de reciclaje (podrás recuperarlo mientras no la vacíes). Si es demasiado grande para la Papelera, se borrará directamente.":
        "It will be sent to the Recycle Bin (you can recover it until you empty it). If it's too large for the Recycle Bin, it will be deleted directly.",
    "Borrar": "Delete",
    "Se envió a la Papelera:": "Sent to the Recycle Bin:",
    "{why} (puede estar en uso).": "{why} (it may be in use).",
    "Analizando... {n} archivos": "Analyzing... {n} files",
    "Tamaño: {size}": "Size: {size}",
    "Abrir ubicación": "Open location",
    "Borrar archivo seleccionado": "Delete selected file",
    "Los archivos de Windows y de programas instalados no se pueden borrar desde aquí.": "Windows files and installed programs can't be deleted from here.",

    # --- Duplicados
    "Se enviaron a la Papelera {n} archivos ({size}).": "{n} files were sent to the Recycle Bin ({size}).",
    "Buscar duplicados": "Find duplicates",
    "Modificado": "Modified",
    "Grupo / archivo   (clic en ☐ para marcar)": "Group / file   (click ☐ to mark)",
    "(ninguna: agrega una carpeta)": "(none: add a folder)",
    "Agrega una carpeta": "Add a folder",
    "Elige al menos una carpeta donde buscar.": "Choose at least one folder to search.",
    "Nada marcado": "Nothing marked",
    "Marca con ☐ las copias que quieras borrar.": "Mark with ☐ the copies you want to delete.",
    "¿Borrar {n} archivos duplicados?": "Delete {n} duplicate files?",
    "{n} no se pudieron borrar (en uso).": "{n} couldn't be deleted (in use).",
    "Busca archivos idénticos por su contenido (no solo por el nombre). Tú eliges cuáles borrar; siempre queda al menos una copia.":
        "Finds identical files by their contents (not just their name). You choose which ones to delete; at least one copy always remains.",
    "Quitar todas": "Remove all",
    "Marcar copias extra": "Mark extra copies",
    "Desmarcar todo": "Unmark all",
    "{n} grupos de duplicados · podrías liberar {size}": "{n} duplicate groups · you could free {size}",
    "No se encontraron duplicados.": "No duplicates found.",
    "Grupo {g}: {n} copias de {name}": "Group {g}: {n} copies of {name}",
    "{n} marcados · {size}": "{n} marked · {size}",
    "... y {n} más": "... and {n} more",
    "Se enviarán a la Papelera (podrás recuperarlos). En cada grupo queda al menos una copia.":
        "They will be sent to the Recycle Bin (you can recover them). At least one copy remains in each group.",
    "Carpetas donde buscar:": "Folders to search:",
    "Agregar carpeta": "Add folder",
    "Por seguridad se saltan Windows, Archivos de programa, AppData, Documentos e Imágenes, salvo que agregues tú mismo esas carpetas. Se ignoran archivos de menos de 1 KB.":
        "For safety, Windows, Program Files, AppData, Documents and Pictures are skipped unless you add those folders yourself. Files under 1 KB are ignored.",
    "Borrar marcados": "Delete marked",
    "Debe quedar una copia": "One copy must remain",
    "No puedes marcar todas las copias: siempre queda al menos una.": "You can't mark every copy: at least one always remains.",

    # --- Inicio
    "Estado": "Status",
    "Programa": "Program",
    "Impacto": "Impact",
    "Qué hace": "What it does",
    "Origen": "Source",
    "Elige un programa": "Choose a program",
    "Selecciona un programa de la lista.": "Select a program from the list.",
    "Algunos no se cambiaron": "Some weren't changed",
    "Programas que se abren solos al encender la PC. Desactivar los que no usas hace que Windows arranque más rápido. No se borra nada: puedes volver a activarlos.":
        "Programs that open by themselves when the PC starts. Disabling the ones you don't use makes Windows start faster. Nothing is deleted: you can enable them again.",
    "Activar": "Enable",
    "Desactivar": "Disable",
    "Actualizar": "Refresh",
    "Impacto: estimación según el programa y su tamaño.": "Impact: estimated from the program and its size.",
    "¿Desactivar Seguridad de Windows?": "Disable Windows Security?",
    "Es el icono del antivirus de Windows. Se recomienda dejarlo activo. ¿Desactivarlo igual?":
        "It's the Windows antivirus icon. Keeping it enabled is recommended. Disable it anyway?",
    "Activo": "Enabled",
    "Desactivado": "Disabled",
    "se necesita administrador": "administrator needed",
    "Alto": "High",
    "Medio": "Medium",
    "Bajo": "Low",
    "Registro (solo tu usuario)": "Registry (your user only)",
    "Registro (todos los usuarios)": "Registry (all users)",
    "Registro (todos, 32 bits)": "Registry (all users, 32-bit)",
    "Carpeta Inicio (tu usuario)": "Startup folder (your user)",
    "Carpeta Inicio (todos)": "Startup folder (all users)",
    "Sincroniza tus archivos con la nube de Microsoft OneDrive.": "Syncs your files with Microsoft's OneDrive cloud.",
    "Abre Microsoft Teams (chat y videollamadas) al encender.": "Opens Microsoft Teams (chat and video calls) at startup.",
    "Abre Discord (chat de voz) al encender.": "Opens Discord (voice chat) at startup.",
    "Abre Steam (tienda de juegos) al encender.": "Opens Steam (game store) at startup.",
    "Abre Epic Games Launcher al encender.": "Opens the Epic Games Launcher at startup.",
    "Abre Spotify (música) al encender.": "Opens Spotify (music) at startup.",
    "Abre Skype al encender.": "Opens Skype at startup.",
    "Abre Zoom al encender.": "Opens Zoom at startup.",
    "Herramientas de Adobe que buscan actualizaciones.": "Adobe tools that check for updates.",
    "Adobe Creative Cloud: actualiza apps de Adobe.": "Adobe Creative Cloud: updates Adobe apps.",
    "Icono de Seguridad de Windows. Recomendado dejarlo activo.": "Windows Security icon. Keeping it enabled is recommended.",
    "Panel de audio Realtek. Puede controlar el sonido.": "Realtek audio panel. It may control your sound.",
    "Herramienta de la tarjeta gráfica NVIDIA.": "NVIDIA graphics card tool.",
    "Herramienta de la tarjeta gráfica AMD.": "AMD graphics card tool.",
    "Software AMD Radeon de la tarjeta gráfica.": "AMD Radeon graphics card software.",
    "Precarga Microsoft Edge para que abra más rápido.": "Preloads Microsoft Edge so it opens faster.",
    "Sincroniza archivos con Google Drive.": "Syncs files with Google Drive.",
    "Sincroniza archivos con Dropbox.": "Syncs files with Dropbox.",
    "Abre WhatsApp al encender.": "Opens WhatsApp at startup.",
    "Abre Telegram al encender.": "Opens Telegram at startup.",
    "Abre Battle.net (juegos de Blizzard).": "Opens Battle.net (Blizzard games).",
    "Abre la app de EA (juegos).": "Opens the EA app (games).",
    "Abre Ubisoft Connect (juegos).": "Opens Ubisoft Connect (games).",
    "Abre el cliente de Riot Games.": "Opens the Riot Games client.",
    "Software de mouse/teclado Logitech.": "Logitech mouse/keyboard software.",
    "Software de periféricos Razer.": "Razer peripherals software.",
    "Software de periféricos Corsair (iCUE).": "Corsair peripherals software (iCUE).",
    "Ayudante de iTunes para iPhone.": "iTunes helper for iPhone.",
    "Busca actualizaciones de Java.": "Checks for Java updates.",
    "Monitor de CCleaner.": "CCleaner monitor.",
    "Precarga el navegador Opera.": "Preloads the Opera browser.",
    "Precarga Google Chrome.": "Preloads Google Chrome.",
    "Precarga el navegador Brave.": "Preloads the Brave browser.",

    # --- Apps
    "{n} programas": "{n} programs",
    "Buscar programa...": "Search program...",
    "Editor": "Publisher",
    "Versión": "Version",
    "Cargando...": "Loading...",
    "Selecciona un solo programa de la lista.": "Select a single program from the list.",
    "¿Desinstalar?": "Uninstall?",
    "Programas instalados, de mayor a menor tamaño. Puedes desinstalar el que elijas con su desinstalador normal de Windows.":
        "Installed programs, from largest to smallest. You can uninstall the one you choose with its normal Windows uninstaller.",
    "Se abrirá el desinstalador normal de este programa. Sigue sus pasos para terminar.":
        "This program's normal uninstaller will open. Follow its steps to finish.",
    "Abrir desinstalador": "Open uninstaller",
    "Se abrió el desinstalador de {name}. Al terminar, presiona «Actualizar».": "The uninstaller for {name} opened. When it's done, press \"Refresh\".",
    "No se pudo abrir el desinstalador": "Couldn't open the uninstaller",
    "Desinstalar": "Uninstall",
    "calculando tamaños...": "calculating sizes...",

    # --- Restauración
    "Crear punto ahora": "Create point now",
    "N°": "No.",
    "Fecha": "Date",
    "Descripción": "Description",
    "{n} puntos de restauración · Protección del sistema en C: {state}": "{n} restore points · System Protection on C: {state}",
    "Abre el programa como administrador para crear puntos.": "Open the program as administrator to create restore points.",
    "Creando punto de restauración (1-2 minutos)...": "Creating restore point (1-2 minutes)...",
    "Elige un punto": "Choose a restore point",
    "Selecciona un punto de restauración.": "Select a restore point.",
    "Se conserva": "It's kept",
    "El punto más reciente siempre se conserva.": "The most recent restore point is always kept.",
    "¿Borrar este punto de restauración?": "Delete this restore point?",
    "Borrado": "Deleted",
    "Punto de restauración borrado.": "Restore point deleted.",
    "Windows no permitió borrar ese punto.": "Windows didn't allow deleting that restore point.",
    "Antes de cada limpieza se crea un punto de restauración: si algo sale mal, puedes regresar la PC a como estaba. Aquí ves y administras esos puntos.":
        "A restore point is created before every cleanup: if something goes wrong, you can bring your PC back to how it was. Here you can view and manage those points.",
    "Abrir «Restaurar sistema» de Windows": "Open Windows \"System Restore\"",
    "Se necesitan permisos de administrador para ver los puntos de restauración.": "Administrator permission is needed to view restore points.",
    "Ya no podrás regresar la PC a ese momento.": "You will no longer be able to bring your PC back to that moment.",
    "Borrar seleccionado": "Delete selected",
    "El punto más reciente siempre se conserva y no se puede borrar desde aquí.": "The most recent restore point is always kept and can't be deleted from here.",
    "Punto creado": "Restore point created",
    "No se pudo crear": "Couldn't create it",
    "N° {seq} - {desc}": "No. {seq} - {desc}",
    "activada": "on",
    "DESACTIVADA": "OFF",
    "(más reciente, se conserva)": "(most recent, kept)",
    "No se pudo activar": "Couldn't turn it on",

    # --- Historial
    "Tipo": "Type",
    "Saltados": "Skipped",
    "Liberado: {size}": "Freed: {size}",
    "Elige una limpieza": "Choose a cleanup",
    "Selecciona una fila del historial.": "Select a row in the history.",
    "Registro no encontrado": "Log not found",
    "Cada limpieza queda anotada: cuándo fue, qué se borró y cuánto espacio se liberó.":
        "Every cleanup is recorded: when it happened, what was deleted and how much space was freed.",
    "Ver registro de esta limpieza": "View log for this cleanup",
    "Total liberado con PC Master Clear: {size}": "Total freed with PC Master Clear: {size}",
    "Todavía no hay limpiezas.": "No cleanups yet.",
    "{d} borrados, {s} saltados": "{d} deleted, {s} skipped",
    "A LA PAPELERA": "TO RECYCLE BIN",
    "NO SE PUDO ({why})": "FAILED ({why})",
    "Enviado a la Papelera de reciclaje (se puede recuperar)": "Sent to the Recycle Bin (can be recovered)",
    "Carpeta de registros": "Logs folder",

    # --- Configuración
    "Idioma de todos los textos del programa.": "Language for all of the program's text.",
    "Modo oscuro": "Dark mode",
    "Modo claro": "Light mode",
    "Colores de la ventana: oscuros o claros.": "Window colors: dark or light.",
    "Glass": "Glass",
    "Medianoche": "Midnight",
    "Atardecer": "Sunset",
    "Colores y menú de la ventana: cada tema navega distinto.": "Window colors and menu: each theme navigates differently.",
    "Buscar pantallas": "Search pages",
    "PRINCIPAL": "MAIN",
    "PROGRAMAS": "PROGRAMS",
    "SISTEMA": "SYSTEM",
    "AYUDA": "HELP",
    "AJUSTES": "SETTINGS",
    "ADMIN": "ADMIN",
    "SOLO VER": "VIEW ONLY",
    "Solo ver": "View only",
    "Desenfoque de Windows": "Windows blur",
    "Solo en el tema Glass: pone el desenfoque real de Windows detrás de la ventana. Apágalo si en tu pantalla la ventana se ve vacía.":
        "Only in the Glass theme: applies Windows' real blur behind the window. Turn it off if the window looks empty on your screen.",
    "100% local": "100% local",
    "Menú": "Menu",
    "Programas": "Programs",
    "Boletín": "Bulletin",
    "AVISO": "NOTICE",
    "Disco C: {p} % usado": "Drive C: {p}% used",
    "{u} de {t}": "{u} of {t}",
    "Expandir menú": "Expand menu",
    "Plegar menú": "Collapse menu",
    "Ninguna pantalla coincide": "No page matches",
    "Idioma, tema y más": "Language, theme and more",
    "Sin administrador: solo puedes ver, no limpiar": "No administrator: you can look, but not clean",
    "100% local · sin anuncios · sin telemetría": "100% local · no ads · no telemetry",
    "Idioma": "Language",
    "Tema": "Theme",
    "Espera un momento": "Please wait",
    "Hay una limpieza o un análisis en curso. Cambia la configuración cuando termine.":
        "A cleanup or analysis is in progress. Change the settings when it's done.",
    "Elige el idioma y los colores del programa. Los cambios se aplican al instante y se guardan para la próxima vez.":
        "Choose the program's language and colors. Changes apply right away and are saved for next time.",
    "(o en {path} si no hay permiso)": "(or in {path} if there's no permission)",
    "Los ajustes se guardan en: {path}": "Settings are saved in: {path}",

    # --- Categorías
    "Archivos temporales de Windows": "Windows temporary files",
    "C:\\Windows\\Temp y la carpeta temporal de tu usuario (%TEMP%).": "C:\\Windows\\Temp and your user's temp folder (%TEMP%).",
    "Archivos temporales de aplicaciones": "App temporary files",
    "%LOCALAPPDATA%\\Temp: restos que dejan los programas e instaladores.": "%LOCALAPPDATA%\\Temp: leftovers from programs and installers.",
    "Prefetch": "Prefetch",
    "Datos de arranque rápido de programas. Windows los vuelve a crear; la primera vez algunos programas abren un poco más lento.":
        "Quick-start data for programs. Windows recreates it; the first time, some programs may open a bit slower.",
    "Papelera de reciclaje": "Recycle Bin",
    "Vacía la Papelera. Lo que está ahí ya no se podrá recuperar.": "Empties the Recycle Bin. What's in it can no longer be recovered.",
    "Caché de navegadores": "Browser cache",
    "Caché de Chrome, Edge y Firefox. NO toca cookies, contraseñas, historial ni marcadores.":
        "Chrome, Edge and Firefox cache. Does NOT touch cookies, passwords, history or bookmarks.",
    "Cookies de navegadores (opcional)": "Browser cookies (optional)",
    "Borra las cookies de Chrome, Edge y Firefox: se cerrará tu sesión en las páginas web. Las contraseñas guardadas NO se tocan.":
        "Deletes Chrome, Edge and Firefox cookies: you'll be signed out of websites. Saved passwords are NOT touched.",
    "Vas a borrar las COOKIES de tus navegadores.\n\nEsto cierra tu sesión en todas las páginas (correo, redes sociales, bancos...) y tendrás que volver a entrar.\nTus contraseñas guardadas NO se borran.":
        "You're about to delete your browsers' COOKIES.\n\nThis signs you out of every website (email, social media, banks...) and you'll have to sign in again.\nYour saved passwords are NOT deleted.",
    "Restos de Windows Update": "Windows Update leftovers",
    "Descargas ya instaladas en C:\\Windows\\SoftwareDistribution\\Download. Se detiene el servicio de Windows Update mientras se limpia.":
        "Already-installed downloads in C:\\Windows\\SoftwareDistribution\\Download. The Windows Update service is stopped while cleaning.",
    "Archivos de registro (logs)": "Log files",
    "Registros de Windows en C:\\Windows\\Logs, incluidos los registros CBS.": "Windows logs in C:\\Windows\\Logs, including CBS logs.",
    "Volcados de memoria y minidumps": "Memory dumps and minidumps",
    "Archivos que Windows guarda cuando hay una pantalla azul (C:\\Windows\\Minidump, MEMORY.DMP).":
        "Files Windows saves after a blue screen (C:\\Windows\\Minidump, MEMORY.DMP).",
    "Caché de miniaturas e iconos": "Thumbnail and icon cache",
    "Miniaturas de fotos y videos e IconCache.db. Windows las vuelve a crear. Algunas están en uso por el Explorador y se saltan.":
        "Photo and video thumbnails and IconCache.db. Windows recreates them. Some are in use by File Explorer and are skipped.",
    "Caché de sombreadores DirectX": "DirectX shader cache",
    "Caché de gráficos (DirectX, NVIDIA, AMD, Intel). Se vuelve a generar al jugar.":
        "Graphics cache (DirectX, NVIDIA, AMD, Intel). It's rebuilt when you play.",
    "Optimización de entrega": "Delivery Optimization",
    "Archivos de actualizaciones que Windows comparte con otras PCs. Se pueden borrar sin problema.":
        "Update files that Windows shares with other PCs. They're safe to delete.",
    "Instalaciones antiguas de Windows": "Previous Windows installations",
    "Windows.old, $Windows.~BT y $Windows.~WS. Si los borras ya no podrás volver a la versión anterior de Windows.":
        "Windows.old, $Windows.~BT and $Windows.~WS. If you delete them, you can no longer go back to your previous version of Windows.",
    "Vas a borrar la instalación ANTERIOR de Windows (Windows.old y carpetas de actualización).\n\nDespués ya NO podrás volver a la versión anterior de Windows desde Configuración.\nTu Windows actual y tus archivos no se tocan.":
        "You're about to delete your PREVIOUS Windows installation (Windows.old and upgrade folders).\n\nAfterwards you will NOT be able to go back to the previous version of Windows from Settings.\nYour current Windows and your files are not touched.",
    "Informes de errores y bloqueos": "Error and crash reports",
    "Informes que se guardan cuando un programa se cierra solo (Reporte de errores de Windows y CrashDumps).":
        "Reports saved when a program closes unexpectedly (Windows Error Reporting and CrashDumps).",
    "Limpieza del almacén de componentes (DISM)": "Component store cleanup (DISM)",
    "Quita versiones viejas de componentes de Windows que ya fueron reemplazadas. Puede tardar de 5 a 30 minutos.":
        "Removes old versions of Windows components that have been replaced. It can take 5 to 30 minutes.",
    "Se ejecutará: DISM /Online /Cleanup-Image /StartComponentCleanup\n\nEs seguro y lo hace el propio Windows, pero puede tardar de 5 a 30 minutos. No apagues la PC mientras tanto.":
        "This will run: DISM /Online /Cleanup-Image /StartComponentCleanup\n\nIt's safe and done by Windows itself, but it can take 5 to 30 minutes. Don't turn off your PC in the meantime.",

    # --- v1.0.3: aviso de administrador
    "No mostrar de nuevo": "Don't show this again",
    "Mostrar aviso de permisos de administrador": "Show administrator permission notice",
    "Al abrir el programa sin permisos, explica por qué se piden antes del aviso de Windows. Ocultarlo no cambia la seguridad: Windows sigue pidiendo el permiso y siempre verás la lista antes de borrar.":
        "When the program opens without permission, it explains why it's needed before the Windows prompt. Hiding it doesn't change safety: Windows still asks for permission and you'll always see the list before anything is deleted.",
    "Encendido": "On",
    "Apagado": "Off",
    "¿Quieres abrirlo de nuevo como administrador? Windows te mostrará su aviso: elige «Sí».":
        "Do you want to reopen it as administrator? Windows will show its prompt: choose \"Yes\".",
    "Abrir como administrador": "Open as administrator",
    "No se dieron los permisos. Puedes intentarlo otra vez cuando quieras.": "Permission was not granted. You can try again whenever you like.",
    "Para limpiar, PC Master Clear necesita permisos de administrador (para crear el punto de restauración y limpiar carpetas de Windows).":
        "To clean, PC Master Clear needs administrator permission (to create the restore point and clean Windows folders).",

    # --- v1.0.4: residuos tras desinstalar
    "Residuos": "Leftovers",
    "coincide con el nombre de la app": "matches the app's name",
    "coincide con el editor": "matches the publisher",
    "no pasó la revisión de seguridad": "didn't pass the safety check",
    "carpeta": "folder",
    "archivo": "file",
    "acceso directo": "shortcut",
    "carpeta de instalación del programa": "the program's install folder",
    "acceso directo huérfano": "orphaned shortcut",
    "carpeta del menú Inicio sin programa": "Start menu folder with no program",
    "Buscar residuos": "Find leftovers",
    "Residuos de {name}": "Leftovers of {name}",
    "Buscando residuos de {name}...": "Looking for leftovers of {name}...",
    "Se encontraron {n} residuos de {name}": "Found {n} leftovers of {name}",
    "Eliminando residuos...": "Removing leftovers...",
    "Residuos eliminados": "Leftovers removed",
    "Nombre de la app": "App name",
    "Motivo": "Reason",
    "Ruta   (clic en ☑ para desmarcar)": "Path   (click ☑ to uncheck)",
    "Eliminar seleccionados": "Delete selected",
    "Seleccionado: {n} elementos · {size}": "Selected: {n} items · {size}",
    "¿Eliminar los residuos?": "Delete the leftovers?",
    "Se eliminarán {n} elementos ({size}). Se enviarán a la Papelera de reciclaje y antes se creará un punto de restauración.":
        "{n} items ({size}) will be deleted. They'll be sent to the Recycle Bin, and a restore point will be created first.",
    "No se encontraron residuos de {name}": "No leftovers of {name} were found",
    "Sin residuos": "No leftovers",
    "No se eliminó nada.": "Nothing was deleted.",
    "Buscar": "Search",
    "Eliminar": "Delete",
    "Escribe el nombre de una app que ya desinstalaste (por ejemplo: «Zoom» o «Spotify»). Se buscarán las carpetas y accesos directos que dejó.":
        "Type the name of an app you already uninstalled (for example: \"Zoom\" or \"Spotify\"). The folders and shortcuts it left behind will be searched for.",
    "Estas carpetas y archivos quedaron en tu PC después de desinstalar. Desmarca lo que quieras conservar. Lo eliminado se envía a la Papelera de reciclaje.":
        "These folders and files were left on your PC after uninstalling. Uncheck anything you want to keep. Deleted items go to the Recycle Bin.",
    "Para eliminar residuos con seguridad, PC Master Clear crea antes un punto de restauración, y para eso necesita permisos de administrador.":
        "To remove leftovers safely, PC Master Clear first creates a restore point, and that requires administrator permission.",
    "Escribe un nombre más largo (al menos 3 letras).": "Type a longer name (at least 3 letters).",
    "Esperando a que termine el desinstalador de {name}...": "Waiting for the {name} uninstaller to finish...",
    "Esa app sigue instalada": "That app is still installed",
    "«{name}» todavía está instalada. Desinstálala primero con el botón «Desinstalar»; al terminar se buscarán sus residuos automáticamente.":
        "\"{name}\" is still installed. Uninstall it first with the \"Uninstall\" button; its leftovers will be searched for automatically when it's done.",
    "{name} sigue instalada (¿se canceló la desinstalación?). No se buscaron residuos.":
        "{name} is still installed (was the uninstall cancelled?). No leftovers were searched for.",
    "Cuando el desinstalador termina, el programa busca los residuos que quedaron (carpetas en Archivos de programa, AppData y ProgramData, y accesos directos huérfanos) y te muestra la lista para que elijas qué eliminar. Con «Buscar residuos» puedes hacer lo mismo con una app que desinstalaste antes.":
        "When the uninstaller finishes, the program looks for the leftovers (folders in Program Files, AppData and ProgramData, and orphaned shortcuts) and shows you the list so you can choose what to delete. With \"Find leftovers\" you can do the same for an app you uninstalled earlier.",

    # --- v1.0.5: apps de Windows (Microsoft Store)
    "Apps de Windows": "Windows apps",
    "Buscar app...": "Search app...",
    "App": "App",
    "Sistema": "System",
    "{n} apps": "{n} apps",
    "Elige una app": "Choose an app",
    "Selecciona una sola app de la lista.": "Select a single app from the list.",
    "¿Desinstalar {name}?": "Uninstall {name}?",
    "Desinstalando {name}...": "Uninstalling {name}...",
    "Desinstalar app de Windows: {name}": "Uninstall Windows app: {name}",
    "No se pudo desinstalar": "Couldn't uninstall",
    "Windows no pudo desinstalar «{name}». Puede que esté abierta o que sea necesaria para el sistema. No se cambió nada.":
        "Windows couldn't uninstall \"{name}\". It may be open or required by the system. Nothing was changed.",
    "{name} se desinstaló.": "{name} was uninstalled.",
    "No se pudo desinstalar {name}.": "Couldn't uninstall {name}.",
    "Aplicaciones de la Microsoft Store instaladas para tu usuario. Las apps importantes del sistema no aparecen aquí. Si desinstalas una, la puedes volver a instalar desde la Microsoft Store.":
        "Microsoft Store apps installed for your user. Important system apps don't appear here. If you uninstall one, you can reinstall it from the Microsoft Store.",
    "Esta app se puede volver a instalar desde la Microsoft Store.": "This app can be reinstalled from the Microsoft Store.",
    "Se desinstala solo para tu usuario.": "It's uninstalled only for your user.",
    "Es una app de Windows": "This is a Windows app",
    "«{name}» es parte de Windows. Algunas funciones podrían dejar de estar disponibles hasta que la vuelvas a instalar desde la Microsoft Store. ¿Desinstalarla igual?":
        "\"{name}\" is part of Windows. Some features might stop being available until you reinstall it from the Microsoft Store. Uninstall it anyway?",
    "Sí, desinstalar": "Yes, uninstall",
    "DESINSTALADA": "UNINSTALLED",
    "Desinstalada solo para el usuario actual (Remove-AppxPackage)": "Uninstalled for the current user only (Remove-AppxPackage)",
    "datos de la app que quedaron": "app data left behind",
    "Las marcadas como «Sistema» son de Windows: piden una confirmación extra antes de desinstalarlas.":
        "Apps marked \"System\" belong to Windows: they ask for an extra confirmation before uninstalling.",
    "Muestra las aplicaciones de la Microsoft Store instaladas para tu usuario, ordenadas por nombre, con un buscador. Las apps importantes del sistema (como la Microsoft Store o la Seguridad de Windows) no aparecen.":
        "Shows the Microsoft Store apps installed for your user, sorted by name, with a search box. Important system apps (like the Microsoft Store or Windows Security) don't appear.",
    "«Desinstalar» la quita solo para tu usuario: la puedes volver a instalar desde la Microsoft Store. Después se buscan sus residuos, igual que con los programas clásicos.":
        "\"Uninstall\" removes it only for your user: you can reinstall it from the Microsoft Store. Afterwards its leftovers are searched for, just like with classic programs.",

    # --- v1.0.7
    "Cargando apps…": "Loading apps…",
    "Cargando programas de inicio…": "Loading startup programs…",

    # --- v1.0.8
    "Ruta   (clic en la casilla para desmarcar)": "Path   (click the box to uncheck)",

    # --- v1.0.9
    "Grupo / archivo   (clic en la casilla para marcar)": "Group / file   (click the box to mark)",
    "Marca con la casilla las copias que quieras borrar.": "Check the box of the copies you want to delete.",

    # --- v1.0.13: limpieza profunda de programas
    "Caché de Steam": "Steam cache",
    "Caché web y temporales del cliente de Steam, registros y volcados de errores. Nunca toca los juegos instalados ni las partidas guardadas.":
        "Steam client web cache and temporary files, logs and crash dumps. Never touches installed games or saved games.",
    "Caché de Discord": "Discord cache",
    "Imágenes, archivos temporales y datos en caché de Discord. Nunca toca los mensajes ni la cuenta (no se cierra la sesión).":
        "Discord's cached images, temporary files and data. Never touches your messages or account (you stay signed in).",
    "Caché de Spotify": "Spotify cache",
    "Música y datos temporales que Spotify guarda al reproducir. Nunca toca la música descargada para escuchar sin conexión ni la cuenta.":
        "Music and temporary data Spotify keeps while playing. Never touches music downloaded for offline listening or your account.",
    "Caché de Zoom": "Zoom cache",
    "Archivos temporales y registros de Zoom. Nunca toca las grabaciones guardadas.":
        "Zoom temporary files and logs. Never touches saved recordings.",
    "Caché de Microsoft Teams": "Microsoft Teams cache",
    "Archivos temporales y datos en caché de Teams (clásico y nuevo). Nunca toca los archivos ni los chats.":
        "Teams temporary files and cached data (classic and new). Never touches your files or chats.",
    "Archivo de hibernación": "Hibernation file",
    "C:\\hiberfil.sys: el archivo que Windows usa para hibernar. Al borrarlo se DESACTIVA la hibernación.":
        "C:\\hiberfil.sys: the file Windows uses to hibernate. Deleting it TURNS OFF hibernation.",
    "Vas a borrar el archivo de hibernación (hiberfil.sys).\n\nPara eso se DESACTIVA la hibernación de Windows: el equipo ya no podrá hibernar (y el «Inicio rápido» también se apaga). Puedes volver a activarla con el comando «powercfg /hibernate on».":
        "You're about to delete the hibernation file (hiberfil.sys).\n\nTo do that, Windows hibernation is TURNED OFF: the computer will no longer be able to hibernate (and \"Fast startup\" is turned off too). You can turn it back on with the command \"powercfg /hibernate on\".",
    "(se desactiva la hibernación)": "(hibernation will be turned off)",
    "Desactivando la hibernación (powercfg /hibernate off)...": "Turning off hibernation (powercfg /hibernate off)...",
    "Hibernación desactivada y archivo borrado: {p}": "Hibernation turned off and file deleted: {p}",
    "No se pudo desactivar la hibernación (código {code}).": "Couldn't turn off hibernation (code {code}).",
    "Windows no quitó el archivo (código {code})": "Windows didn't remove the file (code {code})",
    "Caché de la Tienda de Windows": "Windows Store cache",
    "Caché de la Microsoft Store (lo mismo que hace WSReset). Nunca toca las apps instaladas.":
        "Microsoft Store cache (the same thing WSReset does). Never touches installed apps.",
    "Caché de OneDrive": "OneDrive cache",
    "Registros y archivos temporales de la app de OneDrive. Nunca toca tus archivos (siguen en la nube y en tu carpeta OneDrive).":
        "Logs and temporary files of the OneDrive app. Never touches your files (they stay in the cloud and in your OneDrive folder).",
    "Archivos temporales de internet": "Temporary internet files",
    "Caché de internet de Windows (INetCache). Nunca toca contraseñas, cookies ni favoritos.":
        "Windows internet cache (INetCache). Never touches passwords, cookies or favorites.",
    "Caché de Office": "Office cache",
    "Caché de complementos, servicios web y registros de Microsoft Office. Nunca toca tus documentos (por seguridad tampoco la caché de documentos en la nube con cambios sin subir).":
        "Microsoft Office add-in, web service and log cache. Never touches your documents (for safety, not the cloud document cache with unsynced changes either).",

    # --- v1.0.14
    "No se dieron los permisos. Puedes intentarlo otra vez.": "Permission was not granted. You can try again.",

    # --- v1.0.15: desinstalar varios a la vez
    "Selecciona al menos un programa.": "Select at least one program.",
    "Selecciona al menos una app.": "Select at least one app.",
    "¿Desinstalar {n} programas?": "Uninstall {n} programs?",
    "¿Desinstalar {n} apps?": "Uninstall {n} apps?",
    "Se abrirá el desinstalador normal de cada programa, uno por uno y en este orden. Sigue sus pasos para terminar cada uno.":
        "Each program's normal uninstaller will open, one by one and in this order. Follow its steps to finish each one.",
    "Desinstalar todos": "Uninstall all",
    "Desinstalando {i} de {n}: {name}...": "Uninstalling {i} of {n}: {name}...",
    "no se pudo abrir el desinstalador ({e})": "couldn't open the uninstaller ({e})",
    "sigue instalado (¿se canceló la desinstalación?)": "still installed (was the uninstall canceled?)",
    "Listo: se desinstalaron {ok} de {n} programas.": "Done: {ok} of {n} programs were uninstalled.",
    "Listo: se desinstalaron {ok} de {n} apps.": "Done: {ok} of {n} apps were uninstalled.",
    "Se desinstalaron ({n}):": "Uninstalled ({n}):",
    "Quedaron instalados ({n}):": "Still installed ({n}):",
    "No se pudieron desinstalar ({n}):": "Couldn't be uninstalled ({n}):",
    "Puede que estén abiertas o que sean necesarias para el sistema.": "They may be open or needed by the system.",
    "Ahora se buscarán los residuos de los programas que se desinstalaron.":
        "Now the leftovers of the uninstalled programs will be searched for.",
    "Ahora se buscarán los residuos de las apps que se desinstalaron.":
        "Now the leftovers of the uninstalled apps will be searched for.",
    "Resumen de la desinstalación": "Uninstall summary",
    "No se puede desinstalar": "Can't uninstall",
    "Las apps seleccionadas son partes protegidas de Windows.": "The selected apps are protected parts of Windows.",
    "Son apps de Windows": "These are Windows apps",
    "Estas apps son parte de Windows. Algunas funciones podrían dejar de estar disponibles hasta que las vuelvas a instalar desde la Microsoft Store. ¿Desinstalarlas igual?":
        "These apps are part of Windows. Some features may stop being available until you reinstall them from the Microsoft Store. Uninstall them anyway?",
    "Estas apps se pueden volver a instalar desde la Microsoft Store.": "These apps can be reinstalled from the Microsoft Store.",
    "Se desinstalan solo para tu usuario.": "They're uninstalled only for your user.",
    # --- Manual: limpieza programada (1.0.17)
    'Limpieza programada':
        'Scheduled cleanup',
    'Hace la limpieza sola, en el horario que elijas, sin abrir el programa. Se activa en Configuración → «Limpieza programada»: enciende el interruptor, elige la frecuencia y presiona «Guardar».':
        'It cleans by itself, at the time you choose, without opening the program. Turn it on in Settings → "Scheduled cleanup": switch it on, choose the frequency and press "Save".',
    '• Frecuencia: Diaria, Semanal (eliges el día de la semana) o Mensual (eliges el día del mes, del 1 al 28). En todos los casos eliges la hora y los minutos.\n• Categorías: solo aparecen las 18 seguras, para limpiar sin nadie delante. Marca las que quieras. Nunca se limpian solas las cookies, el archivo de hibernación, las instalaciones antiguas de Windows ni DISM.':
        '• Frequency: Daily, Weekly (you choose the day of the week) or Monthly (you choose the day of the month, from 1 to 28). In every case you choose the hour and minutes.\n• Categories: only the 18 safe ones appear, so they can be cleaned with nobody watching. Check the ones you want. Cookies, the hibernation file, old Windows installations and DISM are never cleaned automatically.',
    'A la hora programada el programa se abre solo, en silencio y sin ventana. Antes de borrar crea un punto de restauración, igual que la limpieza normal. Si no puede crearlo, no borra nada. Limpia solo lo que marcaste y guarda el resultado en el Historial para que lo revises después.':
        "At the scheduled time the program opens by itself, silently and without a window. Before deleting anything it creates a restore point, just like the normal cleanup. If it can't create one, it deletes nothing. It cleans only what you checked and saves the result in the History so you can review it later.",
    'Si el navegador está abierto, se salta su caché para no tocar archivos en uso.':
        'If the browser is open, its cache is skipped so files in use are not touched.',
    'La tarea solo corre con tu sesión abierta: si cierras sesión o la PC está apagada a esa hora, no se limpia. Para desactivarla, apaga el interruptor y presiona «Guardar»: la tarea de Windows se borra.':
        'The task only runs while your session is open: if you sign out or the PC is off at that time, nothing is cleaned. To turn it off, switch it off and press "Save": the Windows task is deleted.',
    # --- v1.0.18: donación
    "Apoyar el proyecto":
        "Support the project",
    "El programa es gratis. Si quieres apoyar el proyecto, puedes invitarme un cafecito por PayPal.":
        "The program is free. If you'd like to support the project, you can buy me a coffee via PayPal.",
    "Donar para el cafecito":
        "Donate for a coffee",
    "Donar un cafecito":
        "Donate a coffee",
    "Donar":
        "Donate",
    "PC Master Clear es gratis y todas sus funciones están disponibles sin pagar.":
        "PC Master Clear is free, and all its features are available without paying.",
    "Si quieres apoyar el proyecto, puedes invitarme un cafecito por PayPal. El botón «Donar para el cafecito» está en el menú lateral, siempre visible, y también en Configuración → «Apoyar el proyecto». Solo abre la página de PayPal en tu navegador.":
        "If you'd like to support the project, you can buy me a coffee via PayPal. The “Donate for a coffee” button is in the side menu, always visible, and also in Settings → “Support the project”. It only opens the PayPal page in your browser.",
    "La donación es voluntaria: el programa funciona igual si no donas.":
        "Donating is voluntary: the program works the same if you don't donate.",
    # --- v1.0.21: política de privacidad
    "Privacidad":
        "Privacy",
    "PC Master Clear no recopila datos personales. Aquí puedes leer la política completa.":
        "PC Master Clear does not collect personal data. You can read the full policy here.",
    "Ver política de privacidad":
        "View privacy policy",
    "Política de privacidad":
        "Privacy policy",
    "No recopila datos personales. Su política de privacidad está en Configuración → Privacidad.":
        "It does not collect personal data. Its privacy policy is in Settings → Privacy.",
    # --- v1.0.22: desinstalación robusta (reintentos, forzar seguro) y lote con casillas
    "Programas instalados, de mayor a menor tamaño. Marca con la casilla uno o varios programas y desinstálalos todos a la vez. Cada desinstalador se abre con sus pasos normales de Windows.":
        "Installed programs, from largest to smallest. Tick the box of one or more programs and uninstall them all at once. Each uninstaller opens with its normal Windows steps.",
    "Programa   (marca la casilla para elegir)": "Program   (tick the box to choose)",
    "App   (marca la casilla para elegir)": "App   (tick the box to choose)",
    "Desinstalar seleccionados ({n})": "Uninstall selected ({n})",
    "Quitar selección": "Clear selection",
    "Seleccionar todo": "Select all",
    "Marca con la casilla al menos un programa.": "Tick the box of at least one program.",
    "Marca con la casilla una o varias apps y desinstálalas todas a la vez. Si desinstalas una, la puedes volver a instalar desde la Microsoft Store.":
        "Tick the box of one or more apps and uninstall them all at once. If you uninstall one, you can reinstall it from the Microsoft Store.",
    "Aplicaciones de la Microsoft Store instaladas para tu usuario. Las apps importantes del sistema no aparecen aquí. Marca con la casilla una o varias apps y desinstálalas todas a la vez. Si desinstalas una, la puedes volver a instalar desde la Microsoft Store.":
        "Microsoft Store apps installed for your user. Important system apps do not appear here. Tick the box of one or more apps and uninstall them all at once. If you uninstall one, you can reinstall it from the Microsoft Store.",
    "Marca la casilla de uno o varios programas y presiona «Desinstalar seleccionados (n)». El número cuenta cuántos llevas marcados. «Seleccionar todo» y «Quitar selección» ayudan. También puedes hacer clic en una fila y usar Ctrl o Mayús para elegir varias: las casillas se marcan igual.":
        "Tick the box of one or more programs and press “Uninstall selected (n)”. The number shows how many you have ticked. “Select all” and “Clear selection” help too. You can also click a row and use Ctrl or Shift to pick several: the boxes are ticked the same way.",
    "Se abre el desinstalador normal de cada programa, uno por uno. Si el programa está abierto, PC Master Clear te pregunta si lo cierra. Si el desinstalador falla, te dice el motivo y puedes reintentar (hasta 3 intentos en total). Después de 2 fallos aparece «Forzar desinstalación»: borra solo la entrada de ese programa en el registro de Windows y su carpeta de instalación (la carpeta va a la Papelera). Te advierte antes, y no ejecuta el desinstalador del programa.":
        "The normal uninstaller of each program opens, one at a time. If the program is open, PC Master Clear asks whether to close it. If the uninstaller fails, it tells you why and you can retry (up to 3 attempts in total). After 2 failures “Force uninstall” appears: it only deletes that program's entry in the Windows registry and its install folder (the folder goes to the Recycle Bin). It warns you first, and it does not run the program's uninstaller.",
    "Marca con la casilla una o varias apps y presiona «Desinstalar seleccionados (n)»: se quitan todas con una sola confirmación. «Desinstalar» la quita solo para tu usuario: la puedes volver a instalar desde la Microsoft Store. Después se buscan sus residuos, igual que con los programas clásicos.":
        "Tick the box of one or more apps and press “Uninstall selected (n)”: all of them are removed with a single confirmation. “Uninstall” removes it only for your user: you can reinstall it from the Microsoft Store. Then its leftovers are searched, just like with classic programs.",
    "El programa sigue abierto": "The program is still open",
    "El programa sigue abierto, ¿lo cierro para desinstalarlo?": "The program is still open. Should I close it so it can be uninstalled?",
    "Sí, cerrarlo": "Yes, close it",
    "No, seguir igual": "No, keep going",
    "Cerrando {name}...": "Closing {name}...",
    "no se pudo abrir el desinstalador: no existe el archivo {p}": "the uninstaller could not be opened: the file {p} does not exist",
    "el desinstalador terminó, pero el programa sigue registrado en Windows (se esperaron {n} minutos)":
        "the uninstaller finished, but the program is still registered in Windows ({n} minutes were waited)",
    "no se pudo comprobar si el programa se quitó ({e})": "it could not be checked whether the program was removed ({e})",
    "no se pudo forzar la desinstalación ({e})": "the forced uninstall failed ({e})",
    "error desconocido": "unknown error",
    "Motivo: {why}.": "Reason: {why}.",
    "Intento {n} de {max}.": "Attempt {n} of {max}.",
    "No se pudo desinstalar «{name}»": "Could not uninstall «{name}»",
    "Reintentar": "Retry",
    "Forzar desinstalación": "Force uninstall",
    "No se vuelve a lanzar el desinstalador.": "The uninstaller will not be launched again.",
    "«Forzar desinstalación» borra la entrada del programa en el registro de Windows y su carpeta de instalación (la carpeta va a la Papelera). No ejecuta el desinstalador del programa, así que sus archivos sueltos o configuraciones pueden quedar. Úsalo solo si el desinstalador normal ya falló.":
        "“Force uninstall” deletes the program's entry in the Windows registry and its install folder (the folder goes to the Recycle Bin). It does not run the program's uninstaller, so loose files or settings may remain. Use it only if the normal uninstaller has already failed.",
    "No se ofrece «Forzar desinstalación»: la carpeta de instalación no es segura de borrar.":
        "“Force uninstall” is not offered: the install folder is not safe to delete.",
    "¿Forzar la desinstalación?": "Force the uninstall?",
    "Se borrará la entrada de «{name}» en el registro de Windows y su carpeta de instalación. La carpeta va a la Papelera; la entrada del registro no se puede recuperar desde el programa.":
        "The entry of “{name}” in the Windows registry and its install folder will be deleted. The folder goes to the Recycle Bin; the registry entry cannot be recovered from the program.",
    "Forzar": "Force",
    "Forzando la desinstalación de {name}...": "Forcing the uninstall of {name}...",
    "{name} sigue instalada: {why}. No se buscaron residuos.": "{name} is still installed: {why}. No leftovers were searched.",
    "Desinstalación FORZADA: {name}": "FORCED uninstall: {name}",
    "Entrada del registro borrada": "Registry entry deleted",
    "NO se pudo borrar la entrada del registro ({e})": "Could NOT delete the registry entry ({e})",
    "Sin carpeta de instalación": "No install folder",
    "Entrada del registro quitada a la fuerza, sin el desinstalador del programa":
        "Registry entry removed by force, without the program's uninstaller",
    "Desinstalación forzada": "Forced uninstall",
    # --- v1.0.24: liberado real
    "Liberado real (medido en el disco): {size}": "Actually freed (measured on disk): {size}",
    "Suma de tamaños de archivos borrados: {size}": "Sum of deleted file sizes: {size}",
    "Tamaño total encontrado (estimación)": "Total size found (estimate)",
    "Tamaño borrado": "Deleted size",
    "El disco se llenó durante la limpieza (Windows escribió archivos), por eso el liberado medido es 0 aunque se borraron archivos":
        "The disk filled up during the cleanup (Windows wrote files), so the measured freed space is 0 even though files were deleted",

    # --- v1.0.25: actualizaciones desde la app
    "Actualizar a la {v}": "Update to {v}",
    "Descargando…": "Downloading…",
    "Descargando… {p}%": "Downloading… {p}%",
    "Actualizaciones": "Updates",
    "Apariencia": "Appearance",
    "Limpieza automática": "Automatic cleaning",
    "Privacidad y datos": "Privacy and data",
    "Apoyo": "Support",
    "Revisa si hay una versión nueva de PC Master Clear.": "Check whether there's a new version of PC Master Clear.",
    "Buscar actualizaciones": "Check for updates",
    "Buscando actualizaciones…": "Checking for updates…",
    "Estás en la última versión.": "You're on the latest version.",
    "Hay una nueva versión {v} disponible.": "A new version {v} is available.",
    "No se pudo comprobar si hay actualizaciones. Revisa tu conexión.": "Couldn't check for updates. Check your connection.",
    "No se pudo actualizar": "Couldn't update",
    "La descarga falló, inténtalo de nuevo.": "The download failed, please try again.",
    "El instalador descargado no coincide con el publicado (falló la verificación SHA-256). Se borró y no se instaló nada. Inténtalo de nuevo más tarde.":
        "The downloaded installer doesn't match the published one (the SHA-256 check failed). It was deleted and nothing was installed. Please try again later.",
    "El instalador se descargó, pero no se pudo iniciar la actualización. Inténtalo de nuevo.":
        "The installer was downloaded, but the update couldn't start. Please try again.",
    "Actualización de PC Master Clear": "PC Master Clear update",
    "PC Master Clear no terminó de cerrarse, así que no se instaló la actualización. Vuelve a abrir el programa e inténtalo de nuevo.":
        "PC Master Clear didn't finish closing, so the update wasn't installed. Open the program again and try again.",
    "No se instaló la actualización (se canceló o no se dio el permiso de Windows). Sigues con la versión que tenías y puedes intentarlo de nuevo desde el botón de actualizar.":
        "The update wasn't installed (it was canceled or Windows permission wasn't granted). You still have the version you had, and you can try again from the update button.",
    "La actualización se instaló, pero PC Master Clear no pudo abrirse.\n\nVuelve a instalarlo como administrador: haz clic derecho en el instalador y elige «Ejecutar como administrador».\n\nEl instalador está en:\n{path}":
        "The update was installed, but PC Master Clear couldn't open.\n\nInstall it again as administrator: right-click the installer and choose \"Run as administrator\".\n\nThe installer is at:\n{path}",
    "El instalador se descargó, pero no se abrió (¿se rechazó el permiso de Windows?). Inténtalo de nuevo.":
        "The installer was downloaded but didn't open (was the Windows permission declined?). Please try again.",
    "Hay una limpieza o un análisis en curso. Actualiza cuando termine.":
        "A cleanup or scan is in progress. Update when it finishes.",

    # --- v1.0.25: textos de «Limpieza programada» (1.0.16) que no tenían inglés
    "Limpia sola, en el horario que elijas, sin abrir el programa. Solo limpia las categorías seguras que marques aquí. Funciona si la PC está encendida y tu sesión iniciada a esa hora. Para programarla hace falta abrir el programa como administrador.":
        "Cleans on its own, at the time you choose, without opening the program. It only cleans the safe categories you check here. It works if the PC is on and your session is signed in at that time. To schedule it you need to open the program as administrator.",
    "Encendida": "On",
    "Apagada": "Off",
    "Diaria": "Daily",
    "Semanal": "Weekly",
    "Mensual": "Monthly",
    "Día": "Day",
    "Hora": "Time",
    "Lunes": "Monday",
    "Martes": "Tuesday",
    "Miércoles": "Wednesday",
    "Jueves": "Thursday",
    "Viernes": "Friday",
    "Sábado": "Saturday",
    "Domingo": "Sunday",
    "Categorías que se limpian solas": "Categories cleaned automatically",
    "Guardar": "Save",
    "Apagada. Presiona «Guardar» para quitar la tarea de Windows.": "Off. Press \"Save\" to remove the Windows task.",
    "Cada {d} a las {h}": "Every {d} at {h}",
    "El día {d} de cada mes a las {h}": "On day {d} of every month at {h}",
    "Todos los días a las {h}": "Every day at {h}",
    "Programada: {c}.": "Scheduled: {c}.",
    "Falta una categoría": "A category is missing",
    "Marca al menos una categoría para la limpieza programada.": "Check at least one category for the scheduled cleanup.",
    "Para programar la limpieza, abre PC Master Clear como administrador. Al abrirlo, el programa te explica cómo.":
        "To schedule the cleanup, open PC Master Clear as administrator. When it opens, the program explains how.",
    "No se pudo programar la limpieza": "Couldn't schedule the cleanup",
    "Windows no aceptó el cambio.": "Windows didn't accept the change.",

    # --- Residuos en el registro (v1.0.57)
    "clave del registro":
        "registry key",
    "entrada de desinstalación sin programa":
        "uninstall entry with no program",
    "no se pudo guardar el respaldo .reg (no se borró)":
        "couldn't save the .reg backup (nothing was deleted)",
    "no se pudo borrar: {why}":
        "couldn't delete: {why}",
    "sin permiso":
        "no permission",
    "demasiado anidada":
        "nested too deep",
    "Las claves del registro de Windows NO van a la Papelera. Antes de borrar cada una se guarda un respaldo .reg (carpeta: {dir}); solo se pueden recuperar con ese .reg o con el punto de restauración.":
        "Windows registry keys do NOT go to the Recycle Bin. Before each one is deleted, a .reg backup is saved (folder: {dir}); they can only be recovered with that .reg or the restore point.",
    "Registro de Windows (sin Papelera, con respaldo .reg)":
        "Windows registry (no Recycle Bin, with .reg backup)",
    "Además se borrarán {k} claves del registro de Windows. Esas NO van a la Papelera: antes de borrar cada una se guarda un respaldo .reg en {dir}; solo se recuperan con ese .reg o con el punto de restauración.":
        "{k} Windows registry keys will also be deleted. Those do NOT go to the Recycle Bin: before each one is deleted, a .reg backup is saved in {dir}; they can only be recovered with that .reg or the restore point.",
    "REGISTRO BORRADO (respaldo: {file})":
        "REGISTRY DELETED (backup: {file})",
    "{k} claves del registro borradas, con respaldo .reg":
        "{k} registry keys deleted, with .reg backup",
    "Se borraron {k} claves del registro (respaldo .reg en {dir}).":
        "{k} registry keys were deleted (.reg backup in {dir}).",
}
