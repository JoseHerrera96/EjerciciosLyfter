from datetime import date
import FreeSimpleGUI as sg
from Logic import FinanceManager
from Validations import DATE_FORMAT


class FinanceApp:
    """FreeSimpleGUI interface for the personal finance manager."""

    def __init__(self, finance_manager: FinanceManager) -> None:
        self.finance_manager = finance_manager
        self.visible_movements = list(finance_manager.movements)
        sg.theme("LightBlue3")
        self.window = self._create_main_window()

    def _create_main_window(self):
        layout = [
            [sg.Text("Gestor de Finanzas Personales", font=("Arial", 18, "bold"))],
            [sg.Button("Agregar categoría", key="-ADD_CATEGORY-"), sg.Button("Agregar ingreso", key="-ADD_INCOME-"), sg.Button("Agregar gasto", key="-ADD_EXPENSE-"), sg.Button("Exportar CSV", key="-EXPORT-")],
            [sg.Text("Fecha inicial"), sg.Input(key="-START-", size=(12, 1)), sg.CalendarButton("Seleccionar", target="-START-", format=DATE_FORMAT), sg.Text("Fecha final"), sg.Input(key="-END-", size=(12, 1)), sg.CalendarButton("Seleccionar", target="-END-", format=DATE_FORMAT), sg.Button("Filtrar", key="-FILTER-"), sg.Button("Mostrar todo", key="-ALL-")],
            [sg.Table(values=[], headings=["Fecha", "Título", "Monto", "Categoría", "Tipo"], key="-TABLE-", auto_size_columns=True, expand_x=True, expand_y=True, justification="left", num_rows=15)],
            [sg.Text("Ingresos: ₡0.00", key="-INCOME-"), sg.Push(), sg.Text("Gastos: ₡0.00", key="-EXPENSES-"), sg.Push(), sg.Text("Balance: ₡0.00", key="-BALANCE-")],
        ]
        return sg.Window("Personal Finance Manager", layout, resizable=True, finalize=True)

    def _refresh(self, movements=None):
        self.visible_movements = list(self.finance_manager.movements if movements is None else movements)
        rows = [[m.date, m.title, f"₡{m.amount:.2f}", m.category, m.movement_type] for m in self.visible_movements]
        row_colors = [(index, self.finance_manager.get_category_color(m.category)) for index, m in enumerate(self.visible_movements)]
        self.window["-TABLE-"].update(values=rows, row_colors=row_colors)
        totals = self.finance_manager.calculate_totals(self.visible_movements)
        self.window["-INCOME-"].update(f"Ingresos: ₡{totals['income']:.2f}")
        self.window["-EXPENSES-"].update(f"Gastos: ₡{totals['expenses']:.2f}")
        self.window["-BALANCE-"].update(f"Balance: ₡{totals['balance']:.2f}")

    def _add_category_window(self):
        layout = [[sg.Text("Nombre"), sg.Input(key="-NAME-")], [sg.Text("Color hexadecimal"), sg.Input("#FFA500", key="-COLOR-")], [sg.Button("Guardar"), sg.Button("Cancelar")]]
        window = sg.Window("Agregar categoría", layout, modal=True)
        while True:
            event, values = window.read()
            if event in (sg.WIN_CLOSED, "Cancelar"): break
            if event == "Guardar":
                try:
                    self.finance_manager.add_category(values["-NAME-"], values["-COLOR-"])
                    break
                except ValueError as error: sg.popup_error(str(error))
        window.close()

    def _add_movement_window(self, movement_type: str):
        if not self.finance_manager.categories:
            sg.popup_error("Debe crear una categoría antes de agregar movimientos")
            return
        names = [category.name for category in self.finance_manager.categories]
        layout = [[sg.Text("Título"), sg.Input(key="-TITLE-")], [sg.Text("Monto"), sg.Input(key="-AMOUNT-")], [sg.Text("Categoría"), sg.Combo(names, readonly=True, key="-CATEGORY-")], [sg.Text("Fecha"), sg.Input(date.today().strftime(DATE_FORMAT), key="-DATE-"), sg.CalendarButton("Seleccionar", target="-DATE-", format=DATE_FORMAT)], [sg.Button("Guardar"), sg.Button("Cancelar")]]
        window = sg.Window(f"Agregar {movement_type.lower()}", layout, modal=True)
        while True:
            event, values = window.read()
            if event in (sg.WIN_CLOSED, "Cancelar"): break
            if event == "Guardar":
                try:
                    self.finance_manager.add_movement(values["-TITLE-"], values["-AMOUNT-"], values["-CATEGORY-"], movement_type, values["-DATE-"])
                    break
                except ValueError as error: sg.popup_error(str(error))
        window.close()

    def run(self) -> None:
        self._refresh()
        try:
            while True:
                event, values = self.window.read()
                if event == sg.WIN_CLOSED: break
                try:
                    if event == "-ADD_CATEGORY-": self._add_category_window(); self._refresh()
                    elif event == "-ADD_INCOME-": self._add_movement_window("Income"); self._refresh()
                    elif event == "-ADD_EXPENSE-": self._add_movement_window("Expense"); self._refresh()
                    elif event == "-FILTER-": self._refresh(self.finance_manager.filter_by_date_range(values["-START-"], values["-END-"]))
                    elif event == "-ALL-": self._refresh()
                    elif event == "-EXPORT-":
                        path = sg.popup_get_file("Exportar movimientos", save_as=True, default_extension=".csv", file_types=(("CSV", "*.csv"),))
                        if path: self.finance_manager.export_to_csv(path); sg.popup("Archivo exportado correctamente")
                except ValueError as error: sg.popup_error(str(error))
        finally:
            self.finance_manager.save()
            self.window.close()
