"""Interfaz gráfica de escritorio en Tkinter con paleta Navy Blue (#202A44)."""

import tkinter as tk
from tkinter import ttk

from src.exceptions import BankingError
from src.models import Account, OperationType, Transaction
from src.service import BankingService


class ThemePalette:
    """Paleta de colores oscuros basada en Navy Blue (#202A44)."""

    BG_WINDOW = "#202A44"         # Fondo base Navy Blue solicitado
    BG_CARD = "#273454"           # Superficie elevada para tarjetas
    BORDER_CARD = "#3B4D7A"       # Borde sutil de tarjetas
    BG_INPUT = "#182035"          # Fondo oscuro de campos de entrada
    BORDER_INPUT = "#425688"      # Borde de campos de entrada
    BORDER_INPUT_FOCUS = "#5C85D6"

    TEXT_PRIMARY = "#F8FAFC"      # Títulos, saldo y nombre de titular
    TEXT_SECONDARY = "#B8C7E0"    # Etiquetas descriptivas
    TEXT_MUTED = "#8FA3C7"

    BTN_PRIMARY_BG = "#2E63B8"
    BTN_PRIMARY_HOVER = "#3A76D8"
    BTN_PRIMARY_FG = "#FFFFFF"

    BTN_SECONDARY_BG = "#2C3B5E"
    BTN_SECONDARY_HOVER = "#384B78"
    BTN_SECONDARY_BORDER = "#485E91"
    BTN_SECONDARY_FG = "#F1F5F9"

    TABLE_BG = "#1B243B"
    TABLE_ALT_BG = "#202A44"
    TABLE_HEADER_BG = "#304066"
    TABLE_HEADER_FG = "#F8FAFC"
    TABLE_SELECT_BG = "#2E63B8"

    STATUS_SUCCESS = "#4ADE80"
    STATUS_ERROR = "#F87171"
    STATUS_INFO = "#93C5FD"


class BankingApp(tk.Tk):
    """Ventana principal de la aplicación bancaria."""

    def __init__(self, service: BankingService) -> None:
        """Inicializa la ventana, estilos, widgets y estado inicial."""
        super().__init__()
        self._service = service
        self._active_account_number: str | None = None

        self.title("Sistema bancario")
        self.configure(bg=ThemePalette.BG_WINDOW)
        self.geometry("880x650")
        self.minsize(790, 580)

        self._holder_name_var = tk.StringVar()
        self._account_search_var = tk.StringVar()
        self._holder_display_var = tk.StringVar(value="Titular: —")
        self._balance_display_var = tk.StringVar(value="$0.00")
        self._amount_var = tk.StringVar()
        self._status_var = tk.StringVar(
            value="Listo. Crea una cuenta nueva o busca una cuenta existente."
        )

        self._configure_ttk_styles()
        self._build_layout()
        self._refresh_account_selector()
        self._load_initial_account_if_exists()
        self._center_window()

    def _center_window(self) -> None:
        """Centra la ventana en la pantalla principal al iniciar."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        pos_x = max((screen_w - width) // 2, 0)
        pos_y = max((screen_h - height) // 2, 0)
        self.geometry(f"{width}x{height}+{pos_x}+{pos_y}")

    def _configure_ttk_styles(self) -> None:
        """Configura el tema 'clam' para controles ttk acordes a la paleta oscura."""
        style = ttk.Style(self)
        style.theme_use("clam")

        # Estilos del Combobox de cuentas
        self.option_add("*TCombobox*Listbox.background", ThemePalette.BG_INPUT)
        self.option_add("*TCombobox*Listbox.foreground", ThemePalette.TEXT_PRIMARY)
        self.option_add("*TCombobox*Listbox.selectBackground", ThemePalette.BTN_PRIMARY_BG)
        self.option_add("*TCombobox*Listbox.selectForeground", ThemePalette.BTN_PRIMARY_FG)
        self.option_add("*TCombobox*Listbox.font", ("Segoe UI", 10))

        style.configure(
            "Navy.TCombobox",
            fieldbackground=ThemePalette.BG_INPUT,
            background=ThemePalette.BTN_SECONDARY_BG,
            foreground=ThemePalette.TEXT_PRIMARY,
            arrowcolor=ThemePalette.TEXT_PRIMARY,
            bordercolor=ThemePalette.BORDER_INPUT,
            darkcolor=ThemePalette.BORDER_INPUT,
            lightcolor=ThemePalette.BORDER_INPUT,
            selectbackground=ThemePalette.BTN_PRIMARY_BG,
            selectforeground=ThemePalette.BTN_PRIMARY_FG,
            padding=(8, 6),
        )
        style.map(
            "Navy.TCombobox",
            fieldbackground=[("readonly", ThemePalette.BG_INPUT)],
            background=[("active", ThemePalette.BTN_SECONDARY_HOVER)],
            bordercolor=[("focus", ThemePalette.BORDER_INPUT_FOCUS)],
        )

        # Estilos de la tabla Treeview
        style.configure(
            "Navy.Treeview",
            background=ThemePalette.TABLE_BG,
            fieldbackground=ThemePalette.TABLE_BG,
            foreground=ThemePalette.TEXT_PRIMARY,
            bordercolor=ThemePalette.BORDER_CARD,
            darkcolor=ThemePalette.BORDER_CARD,
            lightcolor=ThemePalette.BORDER_CARD,
            rowheight=32,
            font=("Segoe UI", 10),
        )
        style.map(
            "Navy.Treeview",
            background=[("selected", ThemePalette.TABLE_SELECT_BG)],
            foreground=[("selected", ThemePalette.BTN_PRIMARY_FG)],
        )

        style.configure(
            "Navy.Treeview.Heading",
            background=ThemePalette.TABLE_HEADER_BG,
            foreground=ThemePalette.TABLE_HEADER_FG,
            bordercolor=ThemePalette.BORDER_CARD,
            darkcolor=ThemePalette.TABLE_HEADER_BG,
            lightcolor=ThemePalette.TABLE_HEADER_BG,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padding=(10, 7),
        )
        style.map(
            "Navy.Treeview.Heading",
            background=[("active", ThemePalette.BTN_SECONDARY_HOVER)],
        )

        # Barra de desplazamiento oscura
        style.configure(
            "Navy.Vertical.TScrollbar",
            background=ThemePalette.BTN_SECONDARY_BG,
            troughcolor=ThemePalette.BG_INPUT,
            bordercolor=ThemePalette.BORDER_CARD,
            arrowcolor=ThemePalette.TEXT_SECONDARY,
        )
        style.map(
            "Navy.Vertical.TScrollbar",
            background=[("active", ThemePalette.BTN_SECONDARY_HOVER)],
        )

    def _build_layout(self) -> None:
        """Construye todas las tarjetas y controles replicando el diseño de referencia."""
        container = tk.Frame(self, bg=ThemePalette.BG_WINDOW, padx=24, pady=18)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(3, weight=1)

        # Encabezado principal
        header_label = tk.Label(
            container,
            text="Operaciones bancarias",
            font=("Segoe UI", 20, "bold"),
            fg=ThemePalette.TEXT_PRIMARY,
            bg=ThemePalette.BG_WINDOW,
            anchor="w",
        )
        header_label.grid(row=0, column=0, sticky="ew", pady=(0, 14))

        # Fila 1: Tarjetas "Abrir cuenta" y "Consultar cuenta"
        top_row = tk.Frame(container, bg=ThemePalette.BG_WINDOW)
        top_row.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        top_row.columnconfigure(0, weight=1, uniform="top_cards")
        top_row.columnconfigure(1, weight=1, uniform="top_cards")

        self._build_open_account_card(top_row)
        self._build_lookup_account_card(top_row)

        # Fila 2: Tarjeta de Saldo disponible e Importe (MXN)
        self._build_operations_card(container)

        # Fila 3: Tarjeta de Historial de movimientos
        self._build_history_card(container)

        # Fila 4: Barra inferior de estado
        self._status_label = tk.Label(
            container,
            textvariable=self._status_var,
            font=("Segoe UI", 10),
            fg=ThemePalette.STATUS_INFO,
            bg=ThemePalette.BG_WINDOW,
            anchor="w",
            justify="left",
            wraplength=820,
        )
        self._status_label.grid(row=4, column=0, sticky="ew", pady=(10, 0))

    @staticmethod
    def _create_card(parent: tk.Widget) -> tk.Frame:
        """Crea un contenedor estilo tarjeta con borde sutil."""
        return tk.Frame(
            parent,
            bg=ThemePalette.BG_CARD,
            highlightbackground=ThemePalette.BORDER_CARD,
            highlightthickness=1,
            padx=16,
            pady=14,
        )

    @staticmethod
    def _create_bordered_entry(
        parent: tk.Widget,
        textvariable: tk.StringVar,
        width: int = 24,
    ) -> tuple[tk.Frame, tk.Entry]:
        """Crea un campo Entry envuelto en un borde limpio de 1px acorde al tema."""
        border_frame = tk.Frame(
            parent,
            bg=ThemePalette.BORDER_INPUT,
            padx=1,
            pady=1,
        )
        inner = tk.Frame(border_frame, bg=ThemePalette.BG_INPUT, padx=8, pady=6)
        inner.pack(fill="both", expand=True)

        entry = tk.Entry(
            inner,
            textvariable=textvariable,
            width=width,
            bg=ThemePalette.BG_INPUT,
            fg=ThemePalette.TEXT_PRIMARY,
            insertbackground=ThemePalette.TEXT_PRIMARY,
            selectbackground=ThemePalette.BTN_PRIMARY_BG,
            selectforeground=ThemePalette.BTN_PRIMARY_FG,
            font=("Segoe UI", 10),
            bd=0,
            highlightthickness=0,
        )
        entry.pack(fill="x", expand=True)

        entry.bind(
            "<FocusIn>",
            lambda _e: border_frame.configure(bg=ThemePalette.BORDER_INPUT_FOCUS),
        )
        entry.bind(
            "<FocusOut>",
            lambda _e: border_frame.configure(bg=ThemePalette.BORDER_INPUT),
        )
        return border_frame, entry

    @staticmethod
    def _create_primary_button(
        parent: tk.Widget,
        text: str,
        command: object,
        padx: int = 18,
    ) -> tk.Button:
        """Crea un botón de acción principal (azul cobalto sobre navy)."""
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=ThemePalette.BTN_PRIMARY_BG,
            activebackground=ThemePalette.BTN_PRIMARY_HOVER,
            fg=ThemePalette.BTN_PRIMARY_FG,
            activeforeground=ThemePalette.BTN_PRIMARY_FG,
            font=("Segoe UI", 10, "bold"),
            bd=0,
            relief="flat",
            cursor="hand2",
            padx=padx,
            pady=7,
        )
        button.bind(
            "<Enter>",
            lambda _e: button.configure(bg=ThemePalette.BTN_PRIMARY_HOVER),
        )
        button.bind(
            "<Leave>",
            lambda _e: button.configure(bg=ThemePalette.BTN_PRIMARY_BG),
        )
        return button

    @staticmethod
    def _create_secondary_button(
        parent: tk.Widget,
        text: str,
        command: object,
        padx: int = 18,
    ) -> tk.Frame:
        """Crea un botón secundario oscuro con borde de 1px."""
        wrapper = tk.Frame(
            parent,
            bg=ThemePalette.BTN_SECONDARY_BORDER,
            padx=1,
            pady=1,
        )
        button = tk.Button(
            wrapper,
            text=text,
            command=command,
            bg=ThemePalette.BTN_SECONDARY_BG,
            activebackground=ThemePalette.BTN_SECONDARY_HOVER,
            fg=ThemePalette.BTN_SECONDARY_FG,
            activeforeground=ThemePalette.BTN_SECONDARY_FG,
            font=("Segoe UI", 10, "bold"),
            bd=0,
            relief="flat",
            cursor="hand2",
            padx=padx,
            pady=6,
        )
        button.pack(fill="both", expand=True)
        button.bind(
            "<Enter>",
            lambda _e: button.configure(bg=ThemePalette.BTN_SECONDARY_HOVER),
        )
        button.bind(
            "<Leave>",
            lambda _e: button.configure(bg=ThemePalette.BTN_SECONDARY_BG),
        )
        return wrapper

    def _build_open_account_card(self, parent: tk.Frame) -> None:
        """Construye la tarjeta izquierda: Abrir cuenta."""
        card = self._create_card(parent)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        card.columnconfigure(0, weight=1)

        tk.Label(
            card,
            text="Abrir cuenta",
            font=("Segoe UI", 13, "bold"),
            fg=ThemePalette.TEXT_PRIMARY,
            bg=ThemePalette.BG_CARD,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        tk.Label(
            card,
            text="Nombre del titular",
            font=("Segoe UI", 10),
            fg=ThemePalette.TEXT_SECONDARY,
            bg=ThemePalette.BG_CARD,
            anchor="w",
        ).grid(row=1, column=0, sticky="w", pady=(0, 5))

        entry_box, self._holder_entry = self._create_bordered_entry(
            card, self._holder_name_var, width=30
        )
        entry_box.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        self._holder_entry.bind("<Return>", lambda _e: self._on_create_account())

        create_btn = self._create_primary_button(
            card, text="Crear cuenta", command=self._on_create_account, padx=16
        )
        create_btn.grid(row=3, column=0, sticky="w")

    def _build_lookup_account_card(self, parent: tk.Frame) -> None:
        """Construye la tarjeta derecha: Consultar cuenta."""
        card = self._create_card(parent)
        card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        card.columnconfigure(0, weight=1)

        tk.Label(
            card,
            text="Consultar cuenta",
            font=("Segoe UI", 13, "bold"),
            fg=ThemePalette.TEXT_PRIMARY,
            bg=ThemePalette.BG_CARD,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        tk.Label(
            card,
            text="Número de cuenta",
            font=("Segoe UI", 10),
            fg=ThemePalette.TEXT_SECONDARY,
            bg=ThemePalette.BG_CARD,
            anchor="w",
        ).grid(row=1, column=0, sticky="w", pady=(0, 5))

        search_row = tk.Frame(card, bg=ThemePalette.BG_CARD)
        search_row.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        search_row.columnconfigure(0, weight=1)

        self._account_combo = ttk.Combobox(
            search_row,
            textvariable=self._account_search_var,
            style="Navy.TCombobox",
            font=("Segoe UI", 10),
        )
        self._account_combo.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self._account_combo.bind("<Return>", lambda _e: self._on_search_account())
        self._account_combo.bind(
            "<<ComboboxSelected>>", lambda _e: self._on_account_selected()
        )

        search_btn = self._create_secondary_button(
            search_row, text="Buscar", command=self._on_search_account, padx=16
        )
        search_btn.grid(row=0, column=1, sticky="e")

        tk.Label(
            card,
            textvariable=self._holder_display_var,
            font=("Segoe UI", 11, "bold"),
            fg=ThemePalette.TEXT_PRIMARY,
            bg=ThemePalette.BG_CARD,
            anchor="w",
        ).grid(row=3, column=0, sticky="w", pady=(2, 0))

    def _build_operations_card(self, parent: tk.Frame) -> None:
        """Construye la tarjeta intermedia de Saldo disponible y Depósitos/Retiros."""
        card = self._create_card(parent)
        card.grid(row=2, column=0, sticky="ew", pady=(0, 14))

        # Bloque izquierdo: Saldo disponible
        balance_block = tk.Frame(card, bg=ThemePalette.BG_CARD)
        balance_block.pack(side="left", anchor="w")

        tk.Label(
            balance_block,
            text="Saldo disponible",
            font=("Segoe UI", 10),
            fg=ThemePalette.TEXT_SECONDARY,
            bg=ThemePalette.BG_CARD,
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            balance_block,
            textvariable=self._balance_display_var,
            font=("Segoe UI", 22, "bold"),
            fg=ThemePalette.TEXT_PRIMARY,
            bg=ThemePalette.BG_CARD,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        # Bloque derecho: Importe y botones Depositar / Retirar
        ops_block = tk.Frame(card, bg=ThemePalette.BG_CARD)
        ops_block.pack(side="left", anchor="w", padx=(68, 0))

        tk.Label(
            ops_block,
            text="Importe (MXN)",
            font=("Segoe UI", 10),
            fg=ThemePalette.TEXT_SECONDARY,
            bg=ThemePalette.BG_CARD,
            anchor="w",
        ).pack(anchor="w", pady=(0, 5))

        controls_row = tk.Frame(ops_block, bg=ThemePalette.BG_CARD)
        controls_row.pack(anchor="w")

        amount_box, self._amount_entry = self._create_bordered_entry(
            controls_row, self._amount_var, width=20
        )
        amount_box.pack(side="left", padx=(0, 12))

        deposit_btn = self._create_primary_button(
            controls_row, text="Depositar", command=self._on_deposit, padx=18
        )
        deposit_btn.pack(side="left", padx=(0, 10))

        withdraw_btn = self._create_secondary_button(
            controls_row, text="Retirar", command=self._on_withdraw, padx=18
        )
        withdraw_btn.pack(side="left")

    def _build_history_card(self, parent: tk.Frame) -> None:
        """Construye la tarjeta inferior con la tabla de Historial de movimientos."""
        card = self._create_card(parent)
        card.grid(row=3, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)

        tk.Label(
            card,
            text="Historial de movimientos",
            font=("Segoe UI", 13, "bold"),
            fg=ThemePalette.TEXT_PRIMARY,
            bg=ThemePalette.BG_CARD,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        table_container = tk.Frame(
            card,
            bg=ThemePalette.BORDER_CARD,
            padx=1,
            pady=1,
        )
        table_container.grid(row=1, column=0, sticky="nsew")
        table_container.columnconfigure(0, weight=1)
        table_container.rowconfigure(0, weight=1)

        columns = ("fecha", "operacion", "importe", "saldo")
        self._history_tree = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            style="Navy.Treeview",
            selectmode="browse",
            height=5,
        )
        self._history_tree.heading("fecha", text="Fecha y hora", anchor="w")
        self._history_tree.heading("operacion", text="Operación", anchor="w")
        self._history_tree.heading("importe", text="Importe (MXN)", anchor="w")
        self._history_tree.heading("saldo", text="Saldo (MXN)", anchor="w")

        self._history_tree.column("fecha", width=190, minwidth=140, anchor="w")
        self._history_tree.column("operacion", width=160, minwidth=110, anchor="w")
        self._history_tree.column("importe", width=160, minwidth=120, anchor="w")
        self._history_tree.column("saldo", width=160, minwidth=120, anchor="w")

        self._history_tree.tag_configure("even", background=ThemePalette.TABLE_BG)
        self._history_tree.tag_configure("odd", background=ThemePalette.TABLE_ALT_BG)

        scrollbar = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self._history_tree.yview,
            style="Navy.Vertical.TScrollbar",
        )
        self._history_tree.configure(yscrollcommand=scrollbar.set)

        self._history_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def _set_status(self, message: str, kind: str = "info") -> None:
        """Actualiza el mensaje inferior con color semántico según el resultado."""
        color_map = {
            "success": ThemePalette.STATUS_SUCCESS,
            "error": ThemePalette.STATUS_ERROR,
            "info": ThemePalette.STATUS_INFO,
        }
        self._status_label.configure(fg=color_map.get(kind, ThemePalette.STATUS_INFO))
        self._status_var.set(message)

    def _refresh_account_selector(self) -> None:
        """Actualiza la lista desplegable con las cuentas guardadas en SQLite."""
        accounts = self._service.list_accounts()
        values = [f"{acc.account_number} - {acc.holder_name}" for acc in accounts]
        self._account_combo.configure(values=values)

    def _load_initial_account_if_exists(self) -> None:
        """Si existen cuentas guardadas al iniciar, muestra la primera para verificar persistencia."""
        accounts = self._service.list_accounts()
        if not accounts:
            self._clear_displayed_account()
            return

        first = accounts[0]
        account, transactions = self._service.get_account_summary(first.account_number)
        self._display_account(account, transactions)
        self._set_status(
            f"Cuenta {account.account_number} ({account.holder_name}) cargada desde SQLite.",
            kind="info",
        )

    def _display_account(self, account: Account, transactions: list[Transaction]) -> None:
        """Renderiza en pantalla el titular, saldo y tabla de movimientos de una cuenta."""
        self._active_account_number = account.account_number
        self._account_search_var.set(account.account_number)
        self._holder_display_var.set(f"Titular: {account.holder_name}")
        self._balance_display_var.set(account.formatted_balance)

        for item in self._history_tree.get_children():
            self._history_tree.delete(item)

        for index, tx in enumerate(transactions):
            tag = "even" if index % 2 == 0 else "odd"
            last_item = self._history_tree.insert(
                "",
                "end",
                values=(
                    tx.formatted_date,
                    tx.operation_type.value,
                    tx.formatted_amount,
                    tx.formatted_balance_after,
                ),
                tags=(tag,),
            )

        if transactions:
            self._history_tree.see(last_item)

    def _clear_displayed_account(self) -> None:
        """Limpia los datos mostrados cuando no hay una cuenta válida seleccionada."""
        self._active_account_number = None
        self._holder_display_var.set("Titular: —")
        self._balance_display_var.set("$0.00")
        for item in self._history_tree.get_children():
            self._history_tree.delete(item)

    def _resolve_target_account_number(self) -> str:
        """Obtiene el número de cuenta ingresado en el buscador o el activo actualmente."""
        typed = self._account_search_var.get().strip()
        if typed:
            return typed
        if self._active_account_number:
            return self._active_account_number
        return ""

    def _on_create_account(self) -> None:
        """Maneja el evento de apertura de nueva cuenta."""
        try:
            account = self._service.open_account(self._holder_name_var.get())
            self._holder_name_var.set("")
            self._refresh_account_selector()
            self._display_account(account, [])
            self._amount_var.set("")
            self._set_status(
                f"Última operación: cuenta {account.account_number} creada para "
                f"{account.holder_name} con saldo {account.formatted_balance}.",
                kind="success",
            )
            self._amount_entry.focus_set()
        except BankingError as exc:
            self._set_status(f"Error: {exc}", kind="error")
            self._holder_entry.focus_set()

    def _on_account_selected(self) -> None:
        """Extrae el número de cuenta al seleccionar desde el desplegable y la consulta."""
        raw_value = self._account_search_var.get()
        if " - " in raw_value:
            self._account_search_var.set(raw_value.split(" - ", 1)[0].strip())
        self._on_search_account()

    def _on_search_account(self) -> None:
        """Busca y carga una cuenta existente por su número."""
        try:
            account, transactions = self._service.get_account_summary(
                self._account_search_var.get()
            )
            self._display_account(account, transactions)
            self._set_status(
                f"Cuenta {account.account_number} cargada correctamente "
                f"({len(transactions)} movimientos).",
                kind="info",
            )
        except BankingError as exc:
            self._clear_displayed_account()
            self._set_status(f"Error: {exc}", kind="error")

    def _on_deposit(self) -> None:
        """Ejecuta un depósito sobre la cuenta seleccionada."""
        self._execute_movement(OperationType.DEPOSIT)

    def _on_withdraw(self) -> None:
        """Ejecuta un retiro sobre la cuenta seleccionada."""
        self._execute_movement(OperationType.WITHDRAWAL)

    def _execute_movement(self, operation_type: OperationType) -> None:
        """Delega depósitos o retiros al servicio bancario y actualiza la vista."""
        target_account = self._resolve_target_account_number()
        raw_amount = self._amount_var.get()

        try:
            if operation_type is OperationType.DEPOSIT:
                updated_account, _ = self._service.deposit(target_account, raw_amount)
                status_msg = "Última operación: depósito registrado correctamente."
            else:
                updated_account, _ = self._service.withdraw(target_account, raw_amount)
                status_msg = "Última operación: retiro registrado correctamente."

            _, transactions = self._service.get_account_summary(updated_account.account_number)
            self._display_account(updated_account, transactions)
            self._amount_var.set("")
            self._set_status(status_msg, kind="success")
        except BankingError as exc:
            self._set_status(f"Error: {exc}", kind="error")
            self._amount_entry.focus_set()
