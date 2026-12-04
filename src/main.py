import sys

from pcmc.app import main

if __name__ == "__main__":
    # Lo lanza la tarea programada de Windows: limpia en silencio (sin ventana) y se cierra.
    if "--ayudante-actualizacion" in sys.argv[1:]:
        # v1.0.29: copia temporal del programa que instala la actualización cuando la app ya se cerró
        from pcmc.ayudante import main_cli
        sys.exit(main_cli(sys.argv))
    if "--limpieza-programada" in sys.argv[1:]:
        from pcmc.programada import run_silent
        sys.exit(run_silent())
    main()
