
# Deadlock Avoidance Simulator GROUP-1

import tkinter as tk
from tkinter import ttk, messagebox
import string


def resource_names(count):
    """Return resource labels A, B, C, ..."""
    if count > 26:
        raise ValueError("The number of resource types cannot exceed 26.")
    return list(string.ascii_uppercase[:count])


def format_vector(values, labels):
    return "  ".join(f"{labels[j]}={values[j]}" for j in range(len(values)))


def format_matrix(title, matrix, labels):
    lines = [title, f"{'Process':<10}" + "".join(f"{name:>8}" for name in labels)]
    for i, row in enumerate(matrix):
        lines.append(f"{('P' + str(i)):<10}" + "".join(f"{value:>8}" for value in row))
    return lines


# ============================================================
#                    ALGORITHM LOGIC
# ============================================================

def calculate_need(allocation, maximum):
    return [
        [
            maximum[i][j] - allocation[i][j]
            for j in range(len(allocation[i]))
        ]
        for i in range(len(allocation))
    ]


def calculate_available(total, allocation):
    return [
        total[j] - sum(
            allocation[i][j] for i in range(len(allocation))
        )
        for j in range(len(total))
    ]


def safety_algorithm(allocation, need, available):
    """
    Returns:
        is_safe
        safe_sequence
        step_log

    Does not modify the original input matrices.
    """

    process_count = len(allocation)
    resource_count = len(available)
    labels = resource_names(resource_count)

    work = available.copy()
    finish = [False] * process_count
    sequence = []
    log = []

    log.append("=" * 60)
    log.append("BANKER'S ALGORITHM - SAFETY CHECK")
    log.append("=" * 60)

    log.append(f"Initial Work: [{format_vector(work, labels)}]")
    log.append(f"Initial Finish: {finish}")

    pass_number = 1

    while not all(finish):

        log.append("")
        log.append("=" * 60)
        log.append(f"PASS {pass_number}")
        log.append("=" * 60)

        found = False

        for i in range(process_count):

            if finish[i]:
                log.append(f"\nP{i}: Already finished - SKIPPED")
                continue

            log.append("")
            log.append(f"CHECKING P{i}")
            log.append(f"Need = [{format_vector(need[i], labels)}]")
            log.append(f"Work = [{format_vector(work, labels)}]")

            comparisons = []

            for j in range(resource_count):
                result = need[i][j] <= work[j]
                comparisons.append(result)

                log.append(
                    f"{labels[j]}: {need[i][j]} <= {work[j]} "
                    f"= {result}"
                )

            log.append(f"Need <= Work: {comparisons}")

            if all(comparisons):

                before = work.copy()
                released = allocation[i].copy()

                log.append(f"P{i}: CAN EXECUTE")

                log.append(
                    f"Released Allocation: [{format_vector(released, labels)}]"
                )

                work = [
                    work[j] + allocation[i][j]
                    for j in range(resource_count)
                ]

                finish[i] = True
                sequence.append(f"P{i}")
                found = True

                log.append(f"Previous Work: [{format_vector(before, labels)}]")
                log.append(f"Updated Work:  [{format_vector(work, labels)}]")
                log.append(f"Finish Flags:  {finish}")

            else:
                log.append(f"P{i}: CANNOT EXECUTE")
                log.append("Reason: Need exceeds Work.")

        if not found:
            log.append("")
            log.append(
                "No unfinished process can execute."
            )
            break

        pass_number += 1

    is_safe = all(finish)

    log.append("")
    log.append("=" * 60)
    log.append("FINAL SAFETY RESULT")
    log.append("=" * 60)

    log.append(f"Final Work: [{format_vector(work, labels)}]")
    log.append(f"Final Finish Flags: {finish}")

    if is_safe:
        log.append("SYSTEM STATUS: SAFE STATE")
        log.append(
            "Safe Sequence: " + " -> ".join(sequence)
        )
    else:
        unfinished = [
            f"P{i}"
            for i in range(process_count)
            if not finish[i]
        ]

        log.append("SYSTEM STATUS: UNSAFE STATE")
        log.append("No safe sequence exists.")
        log.append(f"Unfinished Processes: {unfinished}")

    return is_safe, sequence, log


# ============================================================
#                         GUI CLASS
# ============================================================

class BankersSimulator:

    BG = "#111827"
    PANEL = "#1f2a44"
    PANEL_LIGHT = "#e8eef7"
    TEXT = "#f8fafc"
    ACCENT = "#38bdf8"
    PURPLE = "#a78bfa"
    ENTRY_BG = "#f8fafc"
    DARK_TEXT = "#172033"

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Banker's Algorithm | Deadlock Avoidance Simulator"
        )

        self.root.geometry("1200x900")
        self.root.minsize(900, 680)
        self.root.configure(bg=self.BG)

        self.process_var = tk.StringVar()
        self.resource_var = tk.StringVar()
        self.total_var = tk.StringVar()

        self.allocation_entries = []
        self.maximum_entries = []

        self.generated_shape = None
        self.current_state = None

        self._setup_style()
        self._build_ui()
        self._reset_results()

    # ========================================================
    #                       STYLING
    # ========================================================

    def _setup_style(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background=self.ENTRY_BG,
            foreground=self.DARK_TEXT,
            fieldbackground=self.ENTRY_BG,
            rowheight=28,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#bfcbd2",
            foreground=self.DARK_TEXT,
            font=("Segoe UI", 10, "bold")
        )

        style.configure(
            "TCombobox",
            padding=5
        )

    # ========================================================
    #                       MAIN GUI
    # ========================================================

    def _build_ui(self):

        header = tk.Frame(self.root, bg=self.BG)
        header.pack(fill="x", padx=18, pady=(14, 8))

        tk.Label(
            header,
            text=(
                "BANKER'S ALGORITHM\n"
                "DEADLOCK AVOIDANCE SIMULATOR"
            ),
            bg="#dbeafe",
            fg="#172033",
            font=("Segoe UI", 16, "bold"),
            justify="center",
            padx=38,
            pady=10
        ).pack(anchor="center")

        # Scrollable area

        outer = tk.Frame(self.root, bg=self.BG)
        outer.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(4, 12)
        )

        self.canvas = tk.Canvas(
            outer,
            bg=self.BG,
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            outer,
            orient="vertical",
            command=self.canvas.yview
        )

        self.content = tk.Frame(
            self.canvas,
            bg=self.BG
        )

        self.content.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.content,
            anchor="nw"
        )

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(
                self.canvas_window,
                width=e.width
            )
        )

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ====================================================
        # INPUT DIMENSIONS
        # ====================================================

        top = tk.Frame(self.content, bg=self.BG)
        top.pack(fill="x", pady=(2, 12))

        self._field_label(top, "Number of processes", 0)

        self._entry(
            top,
            self.process_var,
            5,
            1
        )

        self._field_label(top, "Number of resources", 2)

        self._entry(
            top,
            self.resource_var,
            5,
            3
        )

        self._field_label(top, "Total vector", 4)

        self._entry(
            top,
            self.total_var,
            18,
            5
        )

        tk.Button(
            top,
            text="GENERATE FIELDS",
            command=self.generate_fields,
            bg=self.ACCENT,
            fg="#102126",
            activebackground="#7dd3fc",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=6,
            padx=(14, 0),
            sticky="w"
        )

        # ====================================================
        # ALLOCATION AND MAX MATRICES
        # ====================================================

        matrix_row = tk.Frame(
            self.content,
            bg=self.BG
        )

        matrix_row.pack(fill="x", pady=(0, 12))

        matrix_row.columnconfigure(0, weight=1)
        matrix_row.columnconfigure(1, weight=1)

        self.allocation_panel = self._panel(
            matrix_row,
            "ALLOCATION MATRIX",
            0
        )

        self.maximum_panel = self._panel(
            matrix_row,
            "MAX MATRIX",
            1
        )

        self.allocation_grid = tk.Frame(
            self.allocation_panel,
            bg=self.PANEL_LIGHT
        )

        self.allocation_grid.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self.maximum_grid = tk.Frame(
            self.maximum_panel,
            bg=self.PANEL_LIGHT
        )

        self.maximum_grid.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        # ====================================================
        # AVAILABLE DISPLAY
        # ====================================================

        available_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        available_frame.pack(
            fill="x",
            pady=(0, 12)
        )

        tk.Label(
            available_frame,
            text="AVAILABLE RESOURCES:",
            bg=self.BG,
            fg=self.ACCENT,
            font=("Segoe UI", 11, "bold")
        ).pack(side="left")

        self.available_value = tk.Label(
            available_frame,
            text="[ — ]",
            bg=self.BG,
            fg=self.TEXT,
            font=("Consolas", 12, "bold")
        )

        self.available_value.pack(
            side="left",
            padx=12
        )

        # ====================================================
        # RESOURCE REQUEST PANEL
        # ====================================================

        request_panel = self._panel(
            self.content,
            "RESOURCE REQUEST ALGORITHM",
            0
        )

        request_inner = tk.Frame(
            request_panel,
            bg=self.PANEL_LIGHT
        )

        request_inner.pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        tk.Label(
            request_inner,
            text="Process:",
            bg=self.PANEL_LIGHT,
            fg=self.DARK_TEXT,
            font=("Segoe UI", 10, "bold")
        ).grid(
            row=0,
            column=0,
            padx=8,
            pady=10
        )

        self.request_process = ttk.Combobox(
            request_inner,
            state="readonly",
            width=8,
            values=[]
        )

        self.request_process.grid(
            row=0,
            column=1,
            padx=8,
            pady=10
        )

        tk.Label(
            request_inner,
            text="Request Vector:",
            bg=self.PANEL_LIGHT,
            fg=self.DARK_TEXT,
            font=("Segoe UI", 10, "bold")
        ).grid(
            row=0,
            column=2,
            padx=8,
            pady=10
        )

        self.request_entry = tk.Entry(
            request_inner,
            width=20,
            bg="white",
            fg=self.DARK_TEXT,
            relief="solid",
            font=("Consolas", 11),
            justify="center"
        )

        self.request_entry.grid(
            row=0,
            column=3,
            padx=8,
            pady=10,
            ipady=5
        )

        tk.Button(
            request_inner,
            text="CHECK REQUEST",
            command=self.run_request,
            bg=self.ACCENT,
            fg="#102126",
            activebackground="#7dd3fc",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=8,
            cursor="hand2"
        ).grid(
            row=0,
            column=4,
            padx=10,
            pady=10
        )

        # ====================================================
        # RESULT AND TRACE PANELS
        # ====================================================

        lower = tk.Frame(
            self.content,
            bg=self.BG
        )

        lower.pack(fill="both", expand=True)

        lower.columnconfigure(0, weight=3)
        lower.columnconfigure(1, weight=2)
        lower.rowconfigure(0, weight=1)

        trace_panel = self._panel(
            lower,
            "SAFETY ALGORITHM - STEP-BY-STEP TRACE",
            0
        )

        trace_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 10)
        )

        trace_wrap = tk.Frame(
            trace_panel,
            bg=self.PANEL_LIGHT
        )

        trace_wrap.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self.trace_text = tk.Text(
            trace_wrap,
            wrap="word",
            bg=self.ENTRY_BG,
            fg=self.DARK_TEXT,
            font=("Consolas", 9),
            relief="flat",
            padx=10,
            pady=8,
            state="disabled",
            height=24
        )

        trace_scroll = ttk.Scrollbar(
            trace_wrap,
            orient="vertical",
            command=self.trace_text.yview
        )

        self.trace_text.configure(
            yscrollcommand=trace_scroll.set
        )

        self.trace_text.pack(
            side="left",
            fill="both",
            expand=True
        )

        trace_scroll.pack(
            side="right",
            fill="y"
        )

        # RESULT PANEL

        result_panel = self._panel(
            lower,
            "RESULT",
            1
        )

        result_panel.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        result_inner = tk.Frame(
            result_panel,
            bg=self.PANEL_LIGHT
        )

        result_inner.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        tk.Label(
            result_inner,
            text="Safe Sequence:",
            bg=self.PANEL_LIGHT,
            fg=self.DARK_TEXT,
            font=("Segoe UI", 11, "bold")
        ).pack(
            anchor="w",
            padx=12,
            pady=(12, 4)
        )

        self.sequence_label = tk.Label(
            result_inner,
            text="—",
            bg=self.PANEL_LIGHT,
            fg=self.DARK_TEXT,
            font=("Segoe UI", 12, "bold"),
            wraplength=330,
            justify="center"
        )

        self.sequence_label.pack(
            fill="x",
            padx=10,
            pady=(8, 18)
        )

        self.state_label = tk.Label(
            result_inner,
            text="READY TO SIMULATE",
            bg="#dce5e9",
            fg="#43535a",
            font=("Segoe UI", 14, "bold"),
            pady=14
        )

        self.state_label.pack(
            fill="x",
            padx=10,
            pady=(4, 12)
        )

        self.summary_label = tk.Label(
            result_inner,
            text="Enter the system data, then run the simulation.",
            bg=self.PANEL_LIGHT,
            fg="#43535a",
            font=("Segoe UI", 9),
            wraplength=330,
            justify="center"
        )

        self.summary_label.pack(
            fill="x",
            padx=12,
            pady=4
        )

        # ====================================================
        # ACTION BUTTONS
        # ====================================================

        actions = tk.Frame(
            self.content,
            bg=self.BG
        )

        actions.pack(
            fill="x",
            pady=(14, 12)
        )

        tk.Button(
            actions,
            text="RUN SIMULATION",
            command=self.run_simulation,
            bg=self.ACCENT,
            fg="#102126",
            activebackground="#7dd3fc",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=22,
            pady=10,
            cursor="hand2"
        ).pack(
            side="right",
            padx=(8, 0)
        )

        tk.Button(
            actions,
            text="CLEAR",
            command=self.clear_all,
            bg="#dbeafe",
            fg="#142127",
            activebackground="#e4ebef",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=28,
            pady=10,
            cursor="hand2"
        ).pack(side="right")

        self.canvas.bind_all(
            "<MouseWheel>",
            self._on_mousewheel
        )

    # ========================================================
    #                     GUI HELPERS
    # ========================================================

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    def _field_label(self, parent, text, column):

        tk.Label(
            parent,
            text=text + ":",
            bg=self.BG,
            fg=self.ACCENT,
            font=("Segoe UI", 10, "bold")
        ).grid(
            row=0,
            column=column,
            padx=(0 if column == 0 else 8, 4),
            pady=4,
            sticky="w"
        )

    def _entry(self, parent, variable, width, column):

        entry = tk.Entry(
            parent,
            textvariable=variable,
            width=width,
            bg=self.ENTRY_BG,
            fg=self.DARK_TEXT,
            insertbackground=self.DARK_TEXT,
            relief="flat",
            font=("Consolas", 11),
            justify="center"
        )

        entry.grid(
            row=0,
            column=column,
            padx=(0, 12),
            ipady=6,
            sticky="w"
        )

        return entry

    def _panel(self, parent, title, column):

        frame = tk.Frame(
            parent,
            bg=self.PANEL,
            highlightthickness=1,
            highlightbackground="#405174"
        )

        if parent is self.content:
            frame.pack(
                fill="both",
                expand=True,
                padx=(0, 8),
                pady=(0, 12)
            )
        else:
            frame.grid(
                row=0,
                column=column,
                sticky="nsew",
                padx=(0, 8) if column == 0 else (8, 0)
            )

        tk.Label(
            frame,
            text=title,
            bg=self.PANEL,
            fg=self.ACCENT,
            font=("Segoe UI", 11, "bold"),
            anchor="w",
            padx=10,
            pady=9
        ).pack(fill="x")

        return frame

    def _read_positive_int(self, var, label, maximum=30):

        raw = var.get().strip()

        try:
            value = int(raw)
        except ValueError:
            raise ValueError(
                f"{label} must be a whole number."
            )

        if not 1 <= value <= maximum:
            raise ValueError(
                f"{label} must be between 1 and {maximum}."
            )

        return value

    def _parse_vector(self, text, expected, label):

        parts = text.replace(",", " ").split()

        if len(parts) != expected:
            raise ValueError(
                f"{label}: enter exactly {expected} values."
            )

        try:
            values = [int(x) for x in parts]
        except ValueError:
            raise ValueError(
                f"{label}: use whole numbers only."
            )

        if any(x < 0 for x in values):
            raise ValueError(
                f"{label}: negative values are not allowed."
            )

        return values

    def _read_matrix(self, entries, p, r, label):

        matrix = []

        for i, row in enumerate(entries):

            values = []

            for j, entry in enumerate(row):

                raw = entry.get().strip()

                try:
                    value = int(raw)
                except ValueError:
                    raise ValueError(
                        f"{label}, P{i}, {resource_names(r)[j]}: "
                        "enter a whole number."
                    )

                if value < 0:
                    raise ValueError(
                        f"{label}, P{i}, {resource_names(r)[j]}: "
                        "negative values are not allowed."
                    )

                values.append(value)

            matrix.append(values)

        return matrix

    def _write_trace(self, lines):

        self.trace_text.config(state="normal")

        self.trace_text.delete("1.0", "end")

        self.trace_text.insert(
            "1.0",
            "\n".join(lines)
        )

        self.trace_text.config(state="disabled")

        self.trace_text.see("1.0")

    def _reset_results(self):

        self._write_trace([
            "Your step-by-step algorithm trace will appear here.",
            "",
            "Enter the system data and click RUN SIMULATION."
        ])

        self.sequence_label.config(text="—")

        self.state_label.config(
            text="READY TO SIMULATE",
            bg="#dce5e9",
            fg="#43535a"
        )

        self.summary_label.config(
            text="Enter the system data, then run the simulation."
        )

    # ========================================================
    #                    GENERATE MATRICES
    # ========================================================

    def generate_fields(self):

        try:

            p = self._read_positive_int(
                self.process_var,
                "Number of processes"
            )

            r = self._read_positive_int(
                self.resource_var,
                "Number of resources",
                maximum=26
            )

        except ValueError as exc:

            messagebox.showerror(
                "Invalid dimensions",
                str(exc)
            )

            return

        for widget in self.allocation_grid.winfo_children():
            widget.destroy()

        for widget in self.maximum_grid.winfo_children():
            widget.destroy()

        self.allocation_entries = []
        self.maximum_entries = []

        self.generated_shape = (p, r)
        self.current_state = None

        for grid, collection in (
            (self.allocation_grid, self.allocation_entries),
            (self.maximum_grid, self.maximum_entries)
        ):

            tk.Label(
                grid,
                text="PROCESS",
                bg="#bfcbd2",
                fg=self.DARK_TEXT,
                font=("Segoe UI", 9, "bold"),
                padx=8,
                pady=6
            ).grid(
                row=0,
                column=0,
                sticky="nsew"
            )

            labels = resource_names(r)
            for j in range(r):

                tk.Label(
                    grid,
                    text=labels[j],
                    bg="#bfcbd2",
                    fg=self.DARK_TEXT,
                    font=("Segoe UI", 9, "bold"),
                    padx=5,
                    pady=6
                ).grid(
                    row=0,
                    column=j + 1,
                    sticky="nsew"
                )

                grid.columnconfigure(
                    j + 1,
                    weight=1,
                    minsize=48
                )

            grid.columnconfigure(
                0,
                weight=0,
                minsize=76
            )

            for i in range(p):

                tk.Label(
                    grid,
                    text=f"P{i}",
                    bg=self.PANEL_LIGHT,
                    fg=self.DARK_TEXT,
                    font=("Segoe UI", 9, "bold"),
                    padx=8,
                    pady=4
                ).grid(
                    row=i + 1,
                    column=0,
                    sticky="nsew"
                )

                row_entries = []

                for j in range(r):

                    entry = tk.Entry(
                        grid,
                        width=5,
                        justify="center",
                        bg="white",
                        fg=self.DARK_TEXT,
                        relief="solid",
                        bd=1,
                        font=("Consolas", 10)
                    )

                    entry.grid(
                        row=i + 1,
                        column=j + 1,
                        padx=3,
                        pady=3,
                        ipady=4,
                        sticky="ew"
                    )

                    row_entries.append(entry)

                collection.append(row_entries)

        self.request_process["values"] = [
            f"P{i}" for i in range(p)
        ]

        self.request_process.current(0)
        self.request_entry.delete(0, tk.END)

        self._reset_results()

        self.available_value.config(text="[ — ]")

        self.root.update_idletasks()

    # ========================================================
    #                  DISPLAY MATRIX VALUES
    # ========================================================

    def _update_matrix_entries(self, allocation, maximum):

        for i, row in enumerate(allocation):

            for j, value in enumerate(row):

                entry = self.allocation_entries[i][j]

                entry.delete(0, tk.END)
                entry.insert(0, str(value))

        for i, row in enumerate(maximum):

            for j, value in enumerate(row):

                entry = self.maximum_entries[i][j]

                entry.delete(0, tk.END)
                entry.insert(0, str(value))

    # ========================================================
    #                    RUN SIMULATION
    # ========================================================

    def run_simulation(self):

        try:

            p = self._read_positive_int(
                self.process_var,
                "Number of processes"
            )

            r = self._read_positive_int(
                self.resource_var,
                "Number of resources",
                maximum=26
            )

            if self.generated_shape != (p, r):

                self.generate_fields()

                messagebox.showinfo(
                    "Input fields generated",
                    "The process/resource counts changed. "
                    "Enter the matrix values and run again."
                )

                return

            total = self._parse_vector(
                self.total_var.get(),
                r,
                "Total resources vector"
            )

            allocation = self._read_matrix(
                self.allocation_entries,
                p,
                r,
                "Allocation matrix"
            )

            maximum = self._read_matrix(
                self.maximum_entries,
                p,
                r,
                "Max matrix"
            )

            for i in range(p):

                for j in range(r):

                    if allocation[i][j] > maximum[i][j]:

                        raise ValueError(
                            f"Allocation cannot exceed Max "
                            f"at P{i}, {resource_names(r)[j]}."
                        )

            for j in range(r):

                allocated = sum(
                    allocation[i][j]
                    for i in range(p)
                )

                if allocated > total[j]:

                    raise ValueError(
                        f"Allocated amount of {resource_names(r)[j]} "
                        f"({allocated}) exceeds total "
                        f"resources ({total[j]})."
                    )

            available = calculate_available(
                total,
                allocation
            )

            need = calculate_need(
                allocation,
                maximum
            )

            safe, sequence, log = safety_algorithm(
                allocation,
                need,
                available
            )

            self.current_state = {
                "total": total.copy(),
                "allocation": [
                    row.copy() for row in allocation
                ],
                "maximum": [
                    row.copy() for row in maximum
                ],
                "need": [
                    row.copy() for row in need
                ],
                "available": available.copy()
            }

            # Initial system information

            labels = resource_names(r)
            total_allocated = [
                sum(allocation[i][j] for i in range(p))
                for j in range(r)
            ]

            initial_log = [
                "=" * 72,
                "INITIAL SYSTEM INFORMATION",
                "=" * 72,
                f"Resource Types: {', '.join(labels)}",
                f"Total Resources: [{format_vector(total, labels)}]",
                f"Total Allocated: [{format_vector(total_allocated, labels)}]",
                f"Available:       [{format_vector(available, labels)}]",
                ""
            ]
            initial_log.extend(format_matrix("ALLOCATION MATRIX", allocation, labels))
            initial_log.append("")
            initial_log.extend(format_matrix("MAX MATRIX", maximum, labels))
            initial_log.append("")
            initial_log.extend(format_matrix("NEED MATRIX (MAX - ALLOCATION)", need, labels))
            initial_log.append("")

            initial_log.extend(log)

            self.available_value.config(
                text=f"[ {'   '.join(map(str, available))} ]"
            )

            self._write_trace(initial_log)

            self.sequence_label.config(
                text=(
                    " -> ".join(sequence)
                    if safe
                    else "No safe sequence exists."
                )
            )

            if safe:

                self.state_label.config(
                    text="THE SYSTEM IS IN A SAFE STATE",
                    bg="#c9f0df",
                    fg="#126443"
                )

                self.summary_label.config(
                    text=(
                        "A safe execution order exists. "
                        "All processes can complete."
                    )
                )

            else:

                unfinished = [
                    f"P{i}"
                    for i in range(p)
                    if f"P{i}" not in sequence
                ]

                self.state_label.config(
                    text="THE SYSTEM IS IN AN UNSAFE STATE",
                    bg="#f5d4d4",
                    fg="#922f2f"
                )

                self.summary_label.config(
                    text=(
                        "No safe sequence exists. "
                        "Unfinished processes: "
                        + ", ".join(unfinished)
                    )
                )

        except ValueError as exc:

            # Invalid input is NOT classified as an unsafe state.
            # Show the validation message in the Result panel instead
            # of displaying a separate pop-up window.
            self.sequence_label.config(text="Input could not be checked.")

            self.state_label.config(
                text="INVALID INPUT",
                bg="#f5e5bd",
                fg="#805b12"
            )

            self.summary_label.config(
                text=str(exc)
            )

            self._write_trace([
                "INPUT VALIDATION ERROR",
                "=" * 60,
                str(exc),
                "",
                "Correct the input values and run the simulation again.",
                "An invalid input is not automatically an unsafe state."
            ])

    # ========================================================
    #                 RESOURCE REQUEST ALGORITHM
    # ========================================================

    def run_request(self):

        if self.current_state is None:

            messagebox.showwarning(
                "No System State",
                "Please run the simulation first."
            )

            return

        try:

            process_text = self.request_process.get()

            if not process_text:
                raise ValueError("Select a process.")

            p = int(process_text[1:])

            state = self.current_state

            total = state["total"].copy()

            allocation = [
                row.copy()
                for row in state["allocation"]
            ]

            maximum = [
                row.copy()
                for row in state["maximum"]
            ]

            need = [
                row.copy()
                for row in state["need"]
            ]

            available = state["available"].copy()

            resource_count = len(available)
            labels = resource_names(resource_count)

            request = self._parse_vector(
                self.request_entry.get(),
                resource_count,
                "Request Vector"
            )

            log = []

            log.append("=" * 60)
            log.append("RESOURCE REQUEST ALGORITHM")
            log.append("=" * 60)

            log.append(f"Process: P{p}")
            log.append(f"Request: [{format_vector(request, labels)}]")

            log.append("")
            log.append("CURRENT SYSTEM STATE")

            log.append(f"Total: {total}")
            log.append(f"Allocation: {allocation}")
            log.append(f"Max: {maximum}")
            log.append(f"Need: {need}")
            log.append(f"Available: {available}")

            # ------------------------------------------------
            # CHECK 1: REQUEST <= NEED
            # ------------------------------------------------

            log.append("")
            log.append("=" * 60)
            log.append("CHECK 1: REQUEST <= NEED")
            log.append("=" * 60)

            request_need = [
                request[j] <= need[p][j]
                for j in range(resource_count)
            ]

            for j in range(resource_count):

                log.append(
                    f"{labels[j]}: {request[j]} <= {need[p][j]} "
                    f"= {request_need[j]}"
                )

            if not all(request_need):

                log.append("")
                log.append(
                    "RESULT: REQUEST EXCEEDS NEED"
                )

                log.append("DECISION: REJECT REQUEST")

                self._write_trace(log)

                self.state_label.config(
                    text="REQUEST REJECTED",
                    bg="#f5d4d4",
                    fg="#922f2f"
                )

                self.sequence_label.config(text="—")

                self.summary_label.config(
                    text=(
                        "Request exceeds the remaining "
                        "declared need."
                    )
                )

                return

            log.append("CHECK 1 PASSED.")

            # ------------------------------------------------
            # CHECK 2: REQUEST <= AVAILABLE
            # ------------------------------------------------

            log.append("")
            log.append("=" * 60)
            log.append("CHECK 2: REQUEST <= AVAILABLE")
            log.append("=" * 60)

            request_available = [
                request[j] <= available[j]
                for j in range(resource_count)
            ]

            for j in range(resource_count):

                log.append(
                    f"{labels[j]}: {request[j]} <= {available[j]} "
                    f"= {request_available[j]}"
                )

            if not all(request_available):

                log.append("")
                log.append(
                    "RESULT: INSUFFICIENT RESOURCES"
                )

                log.append(
                    "DECISION: WAIT"
                )

                log.append(
                    "Original system state remains unchanged."
                )

                self._write_trace(log)

                self.state_label.config(
                    text="REQUEST WAITING",
                    bg="#f5e5bd",
                    fg="#805b12"
                )

                self.sequence_label.config(text="—")

                self.summary_label.config(
                    text=(
                        "Not enough resources are available. "
                        "Request must wait."
                    )
                )

                return

            log.append("CHECK 2 PASSED.")

            # ------------------------------------------------
            # TENTATIVE ALLOCATION
            # ------------------------------------------------

            original_allocation = [
                row.copy()
                for row in allocation
            ]

            original_need = [
                row.copy()
                for row in need
            ]

            original_available = available.copy()

            log.append("")
            log.append("=" * 60)
            log.append("TENTATIVE RESOURCE ALLOCATION")
            log.append("=" * 60)

            for j in range(resource_count):

                available[j] -= request[j]

                allocation[p][j] += request[j]

                need[p][j] -= request[j]

            log.append(
                f"Tentative Allocation: {allocation}"
            )

            log.append(
                f"Tentative Need: {need}"
            )

            log.append(
                f"Tentative Available: {available}"
            )

            # ------------------------------------------------
            # SAFETY TEST
            # ------------------------------------------------

            safe, sequence, safety_log = safety_algorithm(
                allocation,
                need,
                available
            )

            log.append("")
            log.append("=" * 60)
            log.append("TENTATIVE SAFETY TEST")
            log.append("=" * 60)

            log.extend(safety_log)

            # ------------------------------------------------
            # GRANT REQUEST
            # ------------------------------------------------

            if safe:

                self.current_state = {
                    "total": total.copy(),
                    "allocation": allocation,
                    "maximum": maximum,
                    "need": need,
                    "available": available
                }

                log.append("")
                log.append("=" * 60)
                log.append("REQUEST DECISION: GRANT")
                log.append("=" * 60)

                log.append(
                    "Tentative state is SAFE."
                )

                log.append(
                    "Request successfully granted."
                )

                self._update_matrix_entries(
                    allocation,
                    maximum
                )

                self.available_value.config(
                    text=(
                        f"[ {'   '.join(map(str, available))} ]"
                    )
                )

                self.sequence_label.config(
                    text=" -> ".join(sequence)
                )

                self.state_label.config(
                    text="REQUEST GRANTED",
                    bg="#c9f0df",
                    fg="#126443"
                )

                self.summary_label.config(
                    text=(
                        "Request granted. "
                        "New system state is safe."
                    )
                )

            # ------------------------------------------------
            # WAIT AND ROLLBACK
            # ------------------------------------------------

            else:

                allocation = original_allocation
                need = original_need
                available = original_available

                self.current_state = {
                    "total": total.copy(),
                    "allocation": allocation,
                    "maximum": maximum,
                    "need": need,
                    "available": available
                }

                log.append("")
                log.append("=" * 60)
                log.append("REQUEST DECISION: WAIT")
                log.append("=" * 60)

                log.append(
                    "Tentative state is UNSAFE."
                )

                log.append(
                    "Request cannot be granted."
                )

                log.append(
                    "ROLLBACK: Original system state restored."
                )

                log.append(
                    f"Restored Allocation: {allocation}"
                )

                log.append(
                    f"Restored Need: {need}"
                )

                log.append(
                    f"Restored Available: {available}"
                )

                self.sequence_label.config(
                    text="No safe sequence exists."
                )

                self.state_label.config(
                    text="REQUEST WAITING",
                    bg="#f5e5bd",
                    fg="#805b12"
                )

                self.summary_label.config(
                    text=(
                        "Request cannot be granted safely. "
                        "Original state restored."
                    )
                )

            self.available_value.config(
                text=(
                    f"[ {'   '.join(map(str, self.current_state['available']))} ]"
                )
            )

            self._write_trace(log)

        except ValueError as exc:

            messagebox.showerror(
                "Invalid Request",
                str(exc)
            )

    # ========================================================
    #                       CLEAR ALL
    # ========================================================

    def clear_all(self):

        self.process_var.set("")
        self.resource_var.set("")
        self.total_var.set("")

        for widget in self.allocation_grid.winfo_children():
            widget.destroy()

        for widget in self.maximum_grid.winfo_children():
            widget.destroy()

        self.allocation_entries = []
        self.maximum_entries = []

        self.generated_shape = None
        self.current_state = None

        self.request_process.set("")
        self.request_process["values"] = []

        self.request_entry.delete(0, tk.END)

        self.available_value.config(
            text="[ — ]"
        )

        self._reset_results()


# ============================================================
#                       MAIN PROGRAM
# ============================================================

def main():

    root = tk.Tk()

    BankersSimulator(root)

    root.mainloop()


if __name__ == "__main__":
    main()
