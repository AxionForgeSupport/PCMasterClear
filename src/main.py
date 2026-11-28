import sys

from pcmc.app import main

if __name__ == "__main__":
    # Lo lanza la tarea programada de Windows: limpia en silencio (sin ventana) y se cierra.
    if "--limpieza-programada" in sys.argv[1:]:
        from pcmc.programada import run_silent
        sys.exit(run_silent())
    main()
