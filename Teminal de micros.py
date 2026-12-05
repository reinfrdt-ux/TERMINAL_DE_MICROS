import datetime
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk


class TerminalOmnibusApp:

  def __init__(self, root):
    self.root = root
    self.root.title(
        "Terminal de Ómnibus - Sistema con Base de Datos e Historial"
    )
    self.root.geometry("1150x700")
    self.root.configure(bg="#1e1e2f")

    # Inicializar Base de Datos SQLite
    self.inicializar_db()

    self.crear_interfaz()
    self.iniciar_monitoreo_tiempo()

  def inicializar_db(self):
    # Crea un archivo local llamado terminal.db automáticamente
    self.conn = sqlite3.connect("terminal.db")
    self.cursor = self.conn.cursor()
    self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS buses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT,
                empresa TEXT,
                coche TEXT,
                destino TEXT,
                llegada TEXT,
                salida TEXT,
                anden TEXT,
                estado TEXT
            )
        """)
    self.conn.commit()

  def crear_interfaz(self):
    # Título Principal
    titulo = tk.Label(
        self.root,
        text=(
            "TERMINAL DE ÓMNIBUS - CONTROL DE ANDENES E HISTORIAL PERSISTENTE"
        ),
        font=("Arial", 14, "bold"),
        bg="#1e1e2f",
        fg="#00d2ff",
    )
    titulo.pack(pady=10)

    # Reloj del sistema
    self.lbl_reloj = tk.Label(
        self.root,
        text="",
        font=("Arial", 11, "bold"),
        bg="#1e1e2f",
        fg="#ffffff",
    )
    self.lbl_reloj.pack(pady=2)

    # Marco Principal
    main_frame = tk.Frame(self.root, bg="#1e1e2f")
    main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

    # --- PANEL IZQUIERDO: FORMULARIO ---
    form_frame = tk.LabelFrame(
        main_frame,
        text=" Registro y Control de Andenes ",
        font=("Arial", 10, "bold"),
        bg="#2d2d44",
        fg="#ffffff",
        padx=10,
        pady=10,
    )
    form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

    tk.Label(
        form_frame, text="Tipo de Movimiento:", bg="#2d2d44", fg="#ffffff"
    ).anchor(tk.W)
    self.combo_tipo = ttk.Combobox(
        form_frame, values=["Arribo", "Salida"], state="readonly", width=22
    )
    self.combo_tipo.current(0)
    self.combo_tipo.pack(pady=4, fill=tk.X)
    self.combo_tipo.bind("<<ComboboxSelected>>", self.cambiar_tipo_movimiento)

    tk.Label(
        form_frame, text="Empresa de Colectivo:", bg="#2d2d44", fg="#ffffff"
    ).anchor(tk.W)
    self.txt_empresa = tk.Entry(form_frame, width=25)
    self.txt_empresa.pack(pady=4, fill=tk.X)

    tk.Label(
        form_frame, text="Número de Coche:", bg="#2d2d44", fg="#ffffff"
    ).anchor(tk.W)
    self.txt_coche = tk.Entry(form_frame, width=25)
    self.txt_coche.pack(pady=4, fill=tk.X)

    self.lbl_destino_origen = tk.Label(
        form_frame, text="Procedencia (Origen):", bg="#2d2d44", fg="#ffffff"
    )
    self.lbl_destino_origen.anchor(tk.W)
    self.lbl_destino_origen.pack(anchor=tk.W, pady=(4, 0))
    self.txt_destino = tk.Entry(form_frame, width=25)
    self.txt_destino.pack(pady=4, fill=tk.X)

    tk.Label(
        form_frame, text="Hora de Llegada (HH:MM):", bg="#2d2d44", fg="#ffffff"
    ).anchor(tk.W)
    self.txt_llegada = tk.Entry(form_frame, width=25)
    self.txt_llegada.pack(pady=4, fill=tk.X)
    hora_actual_str = datetime.datetime.now().strftime("%H:%M")
    self.txt_llegada.insert(0, hora_actual_str)

    tk.Label(
        form_frame, text="Hora de Salida (HH:MM):", bg="#2d2d44", fg="#ffffff"
    ).anchor(tk.W)
    self.txt_salida = tk.Entry(form_frame, width=25)
    self.txt_salida.pack(pady=4, fill=tk.X)

    # Autocalcular salida por defecto sumando 10 minutos
    hora_salida_def = (
        datetime.datetime.now() + datetime.timedelta(minutes=10)
    ).strftime("%H:%M")
    self.txt_salida.insert(0, hora_salida_def)

    tk.Label(
        form_frame, text="Asignar Andén:", bg="#2d2d44", fg="#ffffff"
    ).anchor(tk.W)
    self.combo_anden = ttk.Combobox(
        form_frame,
        values=[f"Andén {i}" for i in range(1, 15)],
        state="readonly",
        width=22,
    )
    self.combo_anden.current(0)
    self.combo_anden.pack(pady=4, fill=tk.X)

    btn_agregar = tk.Button(
        form_frame,
        text="Registrar en Base de Datos",
        bg="#00aa55",
        fg="white",
        font=("Arial", 10, "bold"),
        command=self.agregar_bus,
    )
    btn_agregar.pack(pady=12, fill=tk.X)

    btn_estado = tk.Button(
        form_frame,
        text="Activar Espera (10 min)",
        bg="#ffaa00",
        fg="black",
        font=("Arial", 9, "bold"),
        command=self.activar_espera_10_min,
    )
    btn_estado.pack(pady=4, fill=tk.X)

    btn_eliminar = tk.Button(
        form_frame,
        text="Liberar / Eliminar Unidad",
        bg="#cc3333",
        fg="white",
        font=("Arial", 9, "bold"),
        command=self.eliminar_bus,
    )
    btn_eliminar.pack(pady=4, fill=tk.X)

    # --- PANEL DERECHO: TABLA / TABLERO ---
    table_frame = tk.Frame(main_frame, bg="#1e1e2f")
    table_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    columns = (
        "ID",
        "Tipo",
        "Empresa",
        "Coche",
        "Origen/Destino",
        "Llegada",
        "Salida",
        "Andén",
        "Estado",
    )

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Treeview.Heading",
        background="#2d2d44",
        foreground="white",
        font=("Arial", 9, "bold"),
    )
    style.configure(
        "Treeview",
        background="#252538",
        foreground="white",
        fieldbackground="#252538",
        rowheight=25,
    )

    self.tree = ttk.Treeview(
        table_frame, columns=columns, show="headings", height=20
    )

    for col in columns:
      self.tree.heading(col, text=col)
      self.tree.column(col, width=95, anchor=tk.CENTER)

    self.tree.column("ID", width=40)
    self.tree.column("Empresa", width=120)
    self.tree.column("Origen/Destino", width=110)

    # Tags de colores para las alertas de tiempo
    self.tree.tag_configure("normal", background="#252538", foreground="white")
    self.tree.tag_configure(
        "advertencia", background="#d97706", foreground="white"
    )  # Naranja (faltan <= 3 min)
    self.tree.tag_configure(
        "vencido", background="#dc2626", foreground="white"
    )  # Rojo (tiempo cumplido)

    scrollbar = ttk.Scrollbar(
        table_frame, orient=tk.VERTICAL, command=self.tree.yview
    )
    self.tree.configure(yscroll=scrollbar.set)

    self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    self.actualizar_tabla()

  def cambiar_tipo_movimiento(self, event):
    tipo = self.combo_tipo.get()
    if tipo == "Arribo":
      self.lbl_destino_origen.config(text="Procedencia (Origen):")
    else:
      self.lbl_destino_origen.config(text="Destino:")

  def obtener_buses_db(self):
    self.cursor.execute("SELECT * FROM buses")
    return self.cursor.fetchall()

  def actualizar_tabla(self):
    for row in self.tree.get_children():
      self.tree.delete(row)

    buses = self.obtener_buses_db()
    for bus in buses:
      # bus[0] es el ID de la base de datos
      self.tree.insert("", tk.END, values=bus, iid=str(bus[0]), tags=("normal",))

  def iniciar_monitoreo_tiempo(self):
    self.actualizar_reloj_y_alertas()

  def actualizar_reloj_y_alertas(self):
    ahora = datetime.datetime.now()
    hora_actual_str = ahora.strftime("%d/%m/%Y - %H:%M:%S")
    self.lbl_reloj.config(text=f"Fecha y Hora del Sistema: {hora_actual_str}")

    buses = self.obtener_buses_db()
    for bus in buses:
      db_id = bus[0]
      hora_salida_str = bus[6]  # Columna Salida
      item_id = str(db_id)

      if self.tree.exists(item_id):
        try:
          hora_salida_dt = datetime.datetime.strptime(
              hora_salida_str, "%H:%M"
          ).replace(year=ahora.year, month=ahora.month, day=ahora.day)
          diferencia = hora_salida_dt - ahora
          minutos_restantes = diferencia.total_seconds() / 60

          valores_actuales = list(bus)

          if 0 < minutos_restantes <= 3:
            # Faltan 3 minutos o menos -> Alerta Naranja
            valores_actuales[8] = "¡Atención: Quedan ≤ 3 min!"
            self.tree.item(
                item_id, tags=("advertencia",), values=valores_actuales
            )
          elif minutos_restantes <= 0:
            # Tiempo Cumplido -> Alerta Roja
            valores_actuales[8] = "Tiempo Cumplido / Liberar Andén"
            self.tree.item(item_id, tags=("vencido",), values=valores_actuales)
          else:
            self.tree.item(item_id, tags=("normal",))
        except ValueError:
          pass

    self.root.after(1000, self.actualizar_reloj_y_alertas)

  def agregar_bus(self):
    tipo = self.combo_tipo.get()
    empresa = self.txt_empresa.get().strip()
    coche = self.txt_coche.get().strip()
    destino = self.txt_destino.get().strip()
    llegada = self.txt_llegada.get().strip()
    salida = self.txt_salida.get().strip()
    anden = self.combo_anden.get()

    if not empresa or not coche or not destino or not llegada or not salida:
      messagebox.showerror(
          "Error", "Por favor completa todos los campos del formulario."
      )
      return

    # Validar en la BD si el andén ya está ocupado
    self.cursor.execute("SELECT coche, empresa FROM buses WHERE anden = ?", (anden,))
    ocupado = self.cursor.fetchone()
    if ocupado:
      messagebox.showerror(
          "Andén Ocupado",
          f"El {anden} ya se encuentra asignado a la unidad {ocupado[0]}"
          f" ({ocupado[1]}).\nDebes liberar o eliminar la unidad actual antes"
          " de usar este andén.",
      )
      return

    estado = (
        "En Espera (10 min en andén)"
        if tipo == "Arribo"
        else "Embarcando en Andén"
    )

    # Insertar en la Base de Datos
    self.cursor.execute(
        """
            INSERT INTO buses (tipo, empresa, coche, destino, llegada, salida, anden, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (tipo, empresa, coche, destino, llegada, salida, anden, estado),
    )
    self.conn.commit()

    self.actualizar_tabla()

    # Limpiar campos de texto clave
    self.txt_empresa.delete(0, tk.END)
    self.txt_coche.delete(0, tk.END)
    self.txt_destino.delete(0, tk.END)
    messagebox.showinfo(
        "Éxito",
        f"Unidad {coche} de {empresa} guardada en BD y asignada al {anden}.",
    )

  def activar_espera_10_min(self):
    seleccionado = self.tree.selection()
    if not seleccionado:
      messagebox.showwarning(
          "Advertencia",
          "Selecciona una unidad de la tabla para activar la espera.",
      )
      return

    db_id = seleccionado[0]
    self.cursor.execute(
        "UPDATE buses SET estado = ? WHERE id = ?",
        ("En Espera (10 min)", db_id),
    )
    self.conn.commit()
    self.actualizar_tabla()
    messagebox.showinfo(
        "Control de Tiempos",
        "Se ha actualizado el estado de la unidad a En Espera (10 min).",
    )

  def eliminar_bus(self):
    seleccionado = self.tree.selection()
    if not seleccionado:
      messagebox.showwarning(
          "Advertencia",
          "Selecciona la unidad que deseas liberar o dar de baja del andén.",
      )
      return

    db_id = seleccionado[0]

    # Consultar datos para el mensaje de aviso
    self.cursor.execute(
        "SELECT coche, anden FROM buses WHERE id = ?", (db_id,)
    )
    datos = self.cursor.fetchone()

    if datos:
      coche_eliminado, anden_liberado = datos
      self.cursor.execute("DELETE FROM buses WHERE id = ?", (db_id,))
      self.conn.commit()
      self.actualizar_tabla()
      messagebox.showinfo(
          "Andén Liberado",
          f"El coche {coche_eliminado} salió de plataforma. El {anden_liberado}"
          " ya está disponible para otra unidad.",
      )

  def __del__(self):
    # Cerrar conexión a la BD al cerrar el programa
    try:
      self.conn.close()
    except:
      pass


if __name__ == "__main__":
  root = tk.Tk()
  app = TerminalOmnibusApp(root)
  root.mainloop()

 
