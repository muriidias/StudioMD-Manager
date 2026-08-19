import logging
from tkinter import messagebox
from types import TracebackType
from typing import Optional, Type

from config import APP_DATA_DIR


LOG_PATH = APP_DATA_DIR / "studiomd.log"


def configurar_logs() -> None:
    APP_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    logging.basicConfig(
        filename=LOG_PATH,
        level=logging.ERROR,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
        encoding="utf-8",
        force=True,
    )


def registrar_erro_da_interface(
    exception_type: Type[BaseException],
    exception_value: BaseException,
    exception_traceback: Optional[TracebackType],
) -> None:
    logging.getLogger("StudioMD").error(
        "Erro durante uma ação da interface.",
        exc_info=(
            exception_type,
            exception_value,
            exception_traceback,
        ),
    )

    messagebox.showerror(
        "Erro inesperado",
        (
            "Ocorreu um erro durante esta ação.\n\n"
            f"Tipo: {exception_type.__name__}\n"
            f"Detalhe: {exception_value or 'sem mensagem'}\n\n"
            "Os detalhes foram registrados em:\n"
            f"{LOG_PATH}"
        ),
    )


def main() -> None:
    configurar_logs()

    try:
        # O import fica dentro do bloco protegido para que erros de
        # dependência ou de módulos também sejam registrados no log.
        from app import App

        app = App()

        app.root.report_callback_exception = (
            registrar_erro_da_interface
        )

        app.run()

    except Exception as error:
        logging.getLogger("StudioMD").exception(
            "Falha ao iniciar ou executar o aplicativo."
        )

        try:
            messagebox.showerror(
                "Falha ao iniciar",
                (
                    "Não foi possível iniciar o StudioMD Manager."
                    f"\n\n{error}\n\n"
                    f"Consulte o log em:\n{LOG_PATH}"
                ),
            )
        finally:
            raise


if __name__ == "__main__":
    main()
