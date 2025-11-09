import flet as ft
import database
import patients
import doctors


def main(page: ft.Page):
    """Main Flet application entry point."""
    # Initialize database
    database.connect_db()

    # Configure page
    page.title = "Hospital Management System"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.window_width = 1200
    page.window_height = 800
    page.window_min_width = 800
    page.window_min_height = 600

    # State variables
    selected_patient_id = None
    selected_doctor_id = None

    # Patient form fields
    patient_name_field = ft.TextField(
        label="Name",
        width=300,
        autofocus=True,
        border_color=ft.Colors.BLUE_400,
    )
    patient_age_field = ft.TextField(
        label="Age",
        width=300,
        keyboard_type=ft.KeyboardType.NUMBER,
        border_color=ft.Colors.BLUE_400,
    )
    patient_disease_field = ft.TextField(
        label="Disease",
        width=300,
        border_color=ft.Colors.BLUE_400,
    )
    patient_doctor_dropdown = ft.Dropdown(
        label="Assigned Doctor (Optional)",
        width=300,
        border_color=ft.Colors.BLUE_400,
    )

    # Doctor form fields
    doctor_name_field = ft.TextField(
        label="Name",
        width=300,
        autofocus=True,
        border_color=ft.Colors.BLUE_400,
    )
    doctor_specialization_field = ft.TextField(
        label="Specialization",
        width=300,
        border_color=ft.Colors.BLUE_400,
    )

    # Data tables
    patients_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Name", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Age", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Disease", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Doctor", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Actions", weight=ft.FontWeight.BOLD)),
        ],
        rows=[],
        border=ft.border.all(1, ft.Colors.GREY_300),
        border_radius=10,
        heading_row_color=ft.Colors.BLUE_100,
        heading_row_height=50,
    )

    doctors_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Name", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Specialization", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Actions", weight=ft.FontWeight.BOLD)),
        ],
        rows=[],
        border=ft.border.all(1, ft.Colors.GREY_300),
        border_radius=10,
        heading_row_color=ft.Colors.BLUE_100,
        heading_row_height=50,
    )

    # Message snackbar
    def show_message(message: str, color: str = ft.Colors.GREEN):
        """Show a message snackbar."""
        page.snack_bar = ft.SnackBar(
            content=ft.Text(message),
            bgcolor=color,
            duration=3000,
        )
        page.snack_bar.open = True
        page.update()

    # Refresh doctor dropdown (for patient form)
    def refresh_doctor_dropdown():
        """Refresh the doctor dropdown with current doctors."""
        doctor_list = doctors.get_all_doctors()
        patient_doctor_dropdown.options = [
            ft.dropdown.Option(key=str(doc[0]), text=f"{doc[1]} - {doc[2]}")
            for doc in doctor_list
        ]
        patient_doctor_dropdown.options.insert(
            0, ft.dropdown.Option(key="", text="None")
        )
        page.update()

    # Refresh patients table
    def refresh_patients_table():
        """Refresh the patients DataTable with current data."""
        patient_list = patients.get_all_patients()
        patients_table.rows = []

        for patient in patient_list:
            patient_id, name, age, disease, doctor_id, doctor_name, doctor_spec = (
                patient[0],
                patient[1],
                patient[2],
                patient[3],
                patient[4],
                patient[5],
                patient[6],
            )

            doctor_display = "None"
            if doctor_name and doctor_spec:
                doctor_display = f"{doctor_name} ({doctor_spec})"

            # Create edit and delete buttons for each row
            edit_btn = ft.IconButton(
                icon=ft.Icons.EDIT,
                icon_color=ft.Colors.BLUE,
                tooltip="Edit",
                on_click=lambda e, pid=patient_id: edit_patient(pid),
            )
            delete_btn = ft.IconButton(
                icon=ft.Icons.DELETE,
                icon_color=ft.Colors.RED,
                tooltip="Delete",
                on_click=lambda e, pid=patient_id: delete_patient(pid),
            )

            patients_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(patient_id))),
                        ft.DataCell(ft.Text(name)),
                        ft.DataCell(ft.Text(str(age))),
                        ft.DataCell(ft.Text(disease)),
                        ft.DataCell(ft.Text(doctor_display)),
                        ft.DataCell(
                            ft.Row([edit_btn, delete_btn], spacing=5, tight=True)
                        ),
                    ]
                )
            )

        page.update()

    # Refresh doctors table
    def refresh_doctors_table():
        """Refresh the doctors DataTable with current data."""
        doctor_list = doctors.get_all_doctors()
        doctors_table.rows = []

        for doctor in doctor_list:
            doctor_id, name, specialization = doctor[0], doctor[1], doctor[2]

            # Create edit and delete buttons for each row
            edit_btn = ft.IconButton(
                icon=ft.Icons.EDIT,
                icon_color=ft.Colors.BLUE,
                tooltip="Edit",
                on_click=lambda e, did=doctor_id: edit_doctor(did),
            )
            delete_btn = ft.IconButton(
                icon=ft.Icons.DELETE,
                icon_color=ft.Colors.RED,
                tooltip="Delete",
                on_click=lambda e, did=doctor_id: delete_doctor(did),
            )

            doctors_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(doctor_id))),
                        ft.DataCell(ft.Text(name)),
                        ft.DataCell(ft.Text(specialization)),
                        ft.DataCell(
                            ft.Row([edit_btn, delete_btn], spacing=5, tight=True)
                        ),
                    ]
                )
            )

        page.update()

    # Patient CRUD operations
    def add_patient_click(e):
        """Handle add patient button click."""
        nonlocal selected_patient_id
        name = patient_name_field.value.strip()
        age_str = patient_age_field.value.strip()
        disease = patient_disease_field.value.strip()
        doctor_id_str = patient_doctor_dropdown.value

        if not name or not age_str or not disease:
            show_message("Please fill in all required fields!", ft.Colors.RED)
            return

        try:
            age = int(age_str)
        except ValueError:
            show_message("Age must be a valid number!", ft.Colors.RED)
            return

        doctor_id = None
        if doctor_id_str and doctor_id_str != "":
            try:
                doctor_id = int(doctor_id_str)
            except ValueError:
                show_message("Invalid doctor selection!", ft.Colors.RED)
                return

        result = patients.add_patient(name, age, disease, doctor_id)
        if "Error" in result or "not found" in result:
            show_message(result, ft.Colors.RED)
        else:
            show_message(result, ft.Colors.GREEN)
            # Clear form
            patient_name_field.value = ""
            patient_age_field.value = ""
            patient_disease_field.value = ""
            patient_doctor_dropdown.value = ""
            selected_patient_id = None
            refresh_patients_table()
            refresh_doctor_dropdown()

    def edit_patient(patient_id: int):
        """Load patient data into form for editing."""
        nonlocal selected_patient_id
        patient_list = patients.get_all_patients()
        for patient in patient_list:
            if patient[0] == patient_id:
                selected_patient_id = patient_id
                patient_name_field.value = patient[1]
                patient_age_field.value = str(patient[2])
                patient_disease_field.value = patient[3]
                if patient[4]:  # doctor_id
                    patient_doctor_dropdown.value = str(patient[4])
                else:
                    patient_doctor_dropdown.value = ""
                page.update()
                # Scroll to form
                page.scroll_to(key="patient_form", duration=500)
                break

    def update_patient_click(e):
        """Handle update patient button click."""
        nonlocal selected_patient_id
        if selected_patient_id is None:
            show_message("Please select a patient to update!", ft.Colors.RED)
            return

        name = patient_name_field.value.strip()
        age_str = patient_age_field.value.strip()
        disease = patient_disease_field.value.strip()
        doctor_id_str = patient_doctor_dropdown.value

        if not name or not age_str or not disease:
            show_message("Please fill in all required fields!", ft.Colors.RED)
            return

        try:
            age = int(age_str)
        except ValueError:
            show_message("Age must be a valid number!", ft.Colors.RED)
            return

        doctor_id = None
        if doctor_id_str and doctor_id_str != "":
            try:
                doctor_id = int(doctor_id_str)
            except ValueError:
                show_message("Invalid doctor selection!", ft.Colors.RED)
                return

        result = patients.update_patient(
            selected_patient_id, name, age, disease, doctor_id
        )
        if "Error" in result or "not found" in result:
            show_message(result, ft.Colors.RED)
        else:
            show_message(result, ft.Colors.GREEN)
            # Clear form
            patient_name_field.value = ""
            patient_age_field.value = ""
            patient_disease_field.value = ""
            patient_doctor_dropdown.value = ""
            selected_patient_id = None
            refresh_patients_table()
            refresh_doctor_dropdown()

    def delete_patient(patient_id: int):
        """Handle delete patient."""

        def confirm_delete(e):
            result = patients.delete_patient(patient_id)
            if "Error" in result or "not found" in result:
                show_message(result, ft.Colors.RED)
            else:
                show_message(result, ft.Colors.GREEN)
                refresh_patients_table()
                refresh_doctor_dropdown()
            dialog.open = False
            page.update()

        def cancel_delete(e):
            dialog.open = False
            page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirm Delete"),
            content=ft.Text(
                f"Are you sure you want to delete patient ID {patient_id}?"
            ),
            actions=[
                ft.TextButton("Cancel", on_click=cancel_delete),
                ft.ElevatedButton(
                    "Delete",
                    on_click=confirm_delete,
                    color=ft.Colors.WHITE,
                    bgcolor=ft.Colors.RED,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.dialog = dialog
        dialog.open = True
        page.update()

    def clear_patient_form(e):
        """Clear patient form."""
        nonlocal selected_patient_id
        selected_patient_id = None
        patient_name_field.value = ""
        patient_age_field.value = ""
        patient_disease_field.value = ""
        patient_doctor_dropdown.value = ""
        page.update()

    # Doctor CRUD operations
    def add_doctor_click(e):
        """Handle add doctor button click."""
        nonlocal selected_doctor_id
        name = doctor_name_field.value.strip()
        specialization = doctor_specialization_field.value.strip()

        if not name or not specialization:
            show_message("Please fill in all fields!", ft.Colors.RED)
            return

        result = doctors.add_doctor(name, specialization)
        if "Error" in result:
            show_message(result, ft.Colors.RED)
        else:
            show_message(result, ft.Colors.GREEN)
            # Clear form
            doctor_name_field.value = ""
            doctor_specialization_field.value = ""
            selected_doctor_id = None
            refresh_doctors_table()
            refresh_doctor_dropdown()

    def edit_doctor(doctor_id: int):
        """Load doctor data into form for editing."""
        nonlocal selected_doctor_id
        doctor_list = doctors.get_all_doctors()
        for doctor in doctor_list:
            if doctor[0] == doctor_id:
                selected_doctor_id = doctor_id
                doctor_name_field.value = doctor[1]
                doctor_specialization_field.value = doctor[2]
                page.update()
                # Scroll to form
                page.scroll_to(key="doctor_form", duration=500)
                break

    def update_doctor_click(e):
        """Handle update doctor button click."""
        nonlocal selected_doctor_id
        if selected_doctor_id is None:
            show_message("Please select a doctor to update!", ft.Colors.RED)
            return

        name = doctor_name_field.value.strip()
        specialization = doctor_specialization_field.value.strip()

        if not name or not specialization:
            show_message("Please fill in all fields!", ft.Colors.RED)
            return

        result = doctors.update_doctor(selected_doctor_id, name, specialization)
        if "Error" in result or "not found" in result:
            show_message(result, ft.Colors.RED)
        else:
            show_message(result, ft.Colors.GREEN)
            # Clear form
            doctor_name_field.value = ""
            doctor_specialization_field.value = ""
            selected_doctor_id = None
            refresh_doctors_table()
            refresh_doctor_dropdown()

    def delete_doctor(doctor_id: int):
        """Handle delete doctor."""

        def confirm_delete(e):
            result = doctors.delete_doctor(doctor_id)
            if "Error" in result or "not found" in result:
                show_message(result, ft.Colors.RED)
            else:
                show_message(result, ft.Colors.GREEN)
                refresh_doctors_table()
                refresh_doctor_dropdown()
            dialog.open = False
            page.update()

        def cancel_delete(e):
            dialog.open = False
            page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirm Delete"),
            content=ft.Text(f"Are you sure you want to delete doctor ID {doctor_id}?"),
            actions=[
                ft.TextButton("Cancel", on_click=cancel_delete),
                ft.ElevatedButton(
                    "Delete",
                    on_click=confirm_delete,
                    color=ft.Colors.WHITE,
                    bgcolor=ft.Colors.RED,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.dialog = dialog
        dialog.open = True
        page.update()

    def clear_doctor_form(e):
        """Clear doctor form."""
        nonlocal selected_doctor_id
        selected_doctor_id = None
        doctor_name_field.value = ""
        doctor_specialization_field.value = ""
        page.update()

    # Dashboard tab
    dashboard_tab = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(
                                "Welcome to Hospital Management System",
                                size=32,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.BLUE_700,
                            ),
                            ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                            ft.Text(
                                "Manage your hospital's doctors and patients efficiently.",
                                size=16,
                                color=ft.Colors.GREY_700,
                            ),
                            ft.Divider(height=40, color=ft.Colors.TRANSPARENT),
                            ft.Row(
                                [
                                    ft.Container(
                                        content=ft.Column(
                                            [
                                                ft.Icon(
                                                    ft.Icons.PEOPLE,
                                                    size=48,
                                                    color=ft.Colors.BLUE_600,
                                                ),
                                                ft.Text(
                                                    "Doctors",
                                                    size=20,
                                                    weight=ft.FontWeight.BOLD,
                                                ),
                                                ft.Text("Manage doctor records"),
                                            ],
                                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        ),
                                        padding=20,
                                        border_radius=10,
                                        bgcolor=ft.Colors.BLUE_50,
                                        width=200,
                                    ),
                                    ft.Container(
                                        content=ft.Column(
                                            [
                                                ft.Icon(
                                                    ft.Icons.HEALTH_AND_SAFETY,
                                                    size=48,
                                                    color=ft.Colors.GREEN_600,
                                                ),
                                                ft.Text(
                                                    "Patients",
                                                    size=20,
                                                    weight=ft.FontWeight.BOLD,
                                                ),
                                                ft.Text("Manage patient records"),
                                            ],
                                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        ),
                                        padding=20,
                                        border_radius=10,
                                        bgcolor=ft.Colors.GREEN_50,
                                        width=200,
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=20,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=40,
                    alignment=ft.alignment.center,
                ),
            ],
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        expand=True,
    )

    # Patients tab
    patients_tab = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    key="patient_form",
                    content=ft.Card(
                        content=ft.Container(
                            content=ft.Column(
                                [
                                    ft.Text(
                                        "Patient Information",
                                        size=20,
                                        weight=ft.FontWeight.BOLD,
                                        color=ft.Colors.BLUE_700,
                                    ),
                                    ft.Divider(),
                                    ft.Row(
                                        [patient_name_field, patient_age_field],
                                        spacing=20,
                                    ),
                                    ft.Row(
                                        [
                                            patient_disease_field,
                                            patient_doctor_dropdown,
                                        ],
                                        spacing=20,
                                    ),
                                    ft.Row(
                                        [
                                            ft.ElevatedButton(
                                                "Add Patient",
                                                icon=ft.Icons.ADD,
                                                on_click=add_patient_click,
                                                bgcolor=ft.Colors.GREEN,
                                                color=ft.Colors.WHITE,
                                            ),
                                            ft.ElevatedButton(
                                                "Update Patient",
                                                icon=ft.Icons.UPDATE,
                                                on_click=update_patient_click,
                                                bgcolor=ft.Colors.BLUE,
                                                color=ft.Colors.WHITE,
                                            ),
                                            ft.OutlinedButton(
                                                "Clear",
                                                icon=ft.Icons.CLEAR,
                                                on_click=clear_patient_form,
                                            ),
                                        ],
                                        spacing=10,
                                    ),
                                ],
                                spacing=15,
                            ),
                            padding=20,
                        ),
                        elevation=2,
                    ),
                    padding=20,
                ),
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(
                                "Patients List",
                                size=20,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.BLUE_700,
                            ),
                            ft.Container(
                                content=patients_table,
                                border_radius=10,
                            ),
                        ],
                        spacing=10,
                    ),
                    padding=20,
                    expand=True,
                ),
            ],
            scroll=ft.ScrollMode.AUTO,
            spacing=0,
        ),
        expand=True,
    )

    # Doctors tab
    doctors_tab = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    key="doctor_form",
                    content=ft.Card(
                        content=ft.Container(
                            content=ft.Column(
                                [
                                    ft.Text(
                                        "Doctor Information",
                                        size=20,
                                        weight=ft.FontWeight.BOLD,
                                        color=ft.Colors.BLUE_700,
                                    ),
                                    ft.Divider(),
                                    ft.Row(
                                        [
                                            doctor_name_field,
                                            doctor_specialization_field,
                                        ],
                                        spacing=20,
                                    ),
                                    ft.Row(
                                        [
                                            ft.ElevatedButton(
                                                "Add Doctor",
                                                icon=ft.Icons.ADD,
                                                on_click=add_doctor_click,
                                                bgcolor=ft.Colors.GREEN,
                                                color=ft.Colors.WHITE,
                                            ),
                                            ft.ElevatedButton(
                                                "Update Doctor",
                                                icon=ft.Icons.UPDATE,
                                                on_click=update_doctor_click,
                                                bgcolor=ft.Colors.BLUE,
                                                color=ft.Colors.WHITE,
                                            ),
                                            ft.OutlinedButton(
                                                "Clear",
                                                icon=ft.Icons.CLEAR,
                                                on_click=clear_doctor_form,
                                            ),
                                        ],
                                        spacing=10,
                                    ),
                                ],
                                spacing=15,
                            ),
                            padding=20,
                        ),
                        elevation=2,
                    ),
                    padding=20,
                ),
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(
                                "Doctors List",
                                size=20,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.BLUE_700,
                            ),
                            ft.Container(
                                content=doctors_table,
                                border_radius=10,
                            ),
                        ],
                        spacing=10,
                    ),
                    padding=20,
                    expand=True,
                ),
            ],
            scroll=ft.ScrollMode.AUTO,
            spacing=0,
        ),
        expand=True,
    )

    # Create tabs
    tabs = ft.Tabs(
        selected_index=0,
        tabs=[
            ft.Tab(
                text="Dashboard",
                icon=ft.Icons.DASHBOARD,
                content=dashboard_tab,
            ),
            ft.Tab(
                text="Patients",
                icon=ft.Icons.PEOPLE,
                content=patients_tab,
            ),
            ft.Tab(
                text="Doctors",
                icon=ft.Icons.MEDICAL_SERVICES,
                content=doctors_tab,
            ),
        ],
        expand=True,
    )

    # Set page content
    page.add(tabs)

    # Initialize data
    refresh_doctors_table()
    refresh_patients_table()
    refresh_doctor_dropdown()


if __name__ == "__main__":
    ft.app(target=main)
