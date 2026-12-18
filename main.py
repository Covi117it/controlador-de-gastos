from database.conexion import inicializar_db
from ui.app import App


def main() -> None:
    inicializar_db()
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()