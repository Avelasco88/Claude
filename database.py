import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'training_manager.db')


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS empleados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            departamento TEXT NOT NULL,
            cargo TEXT,
            email TEXT,
            activo INTEGER DEFAULT 1,
            fecha_ingreso TEXT,
            fecha_registro TEXT DEFAULT (datetime('now', 'localtime'))
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS entrenamientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            instructor TEXT,
            duracion_horas REAL,
            vigencia_meses INTEGER DEFAULT 12,
            categoria TEXT,
            fecha_creacion TEXT DEFAULT (datetime('now', 'localtime'))
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS asistencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            empleado_id INTEGER NOT NULL,
            entrenamiento_id INTEGER NOT NULL,
            fecha_realizacion TEXT NOT NULL,
            fecha_vencimiento TEXT,
            calificacion REAL,
            estatus TEXT DEFAULT 'Vigente',
            notas TEXT,
            fecha_registro TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (empleado_id) REFERENCES empleados(id),
            FOREIGN KEY (entrenamiento_id) REFERENCES entrenamientos(id)
        )
    ''')
    conn.commit()
    conn.close()


# ────────────────── EMPLEADOS ──────────────────

def get_all_empleados(solo_activos=True):
    conn = get_connection()
    c = conn.cursor()
    if solo_activos:
        c.execute("SELECT * FROM empleados WHERE activo=1 ORDER BY apellido, nombre")
    else:
        c.execute("SELECT * FROM empleados ORDER BY apellido, nombre")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def add_empleado(nombre, apellido, departamento, cargo, email, fecha_ingreso):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO empleados (nombre, apellido, departamento, cargo, email, fecha_ingreso) VALUES (?,?,?,?,?,?)",
        (nombre, apellido, departamento, cargo, email, fecha_ingreso)
    )
    conn.commit()
    conn.close()


def update_empleado(emp_id, nombre, apellido, departamento, cargo, email, fecha_ingreso):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE empleados SET nombre=?,apellido=?,departamento=?,cargo=?,email=?,fecha_ingreso=? WHERE id=?",
        (nombre, apellido, departamento, cargo, email, fecha_ingreso, emp_id)
    )
    conn.commit()
    conn.close()


def delete_empleado(emp_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE empleados SET activo=0 WHERE id=?", (emp_id,))
    conn.commit()
    conn.close()


# ────────────────── ENTRENAMIENTOS ──────────────────

def get_all_entrenamientos():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM entrenamientos ORDER BY nombre")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def add_entrenamiento(nombre, descripcion, instructor, duracion_horas, vigencia_meses, categoria):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO entrenamientos (nombre, descripcion, instructor, duracion_horas, vigencia_meses, categoria) VALUES (?,?,?,?,?,?)",
        (nombre, descripcion, instructor, duracion_horas, vigencia_meses, categoria)
    )
    conn.commit()
    conn.close()


def update_entrenamiento(ent_id, nombre, descripcion, instructor, duracion_horas, vigencia_meses, categoria):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE entrenamientos SET nombre=?,descripcion=?,instructor=?,duracion_horas=?,vigencia_meses=?,categoria=? WHERE id=?",
        (nombre, descripcion, instructor, duracion_horas, vigencia_meses, categoria, ent_id)
    )
    conn.commit()
    conn.close()


def delete_entrenamiento(ent_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM entrenamientos WHERE id=?", (ent_id,))
    conn.commit()
    conn.close()


# ────────────────── ASISTENCIAS ──────────────────

def _calc_vencimiento(fecha_str, vigencia_meses):
    dt = datetime.strptime(fecha_str, '%Y-%m-%d')
    month = dt.month - 1 + vigencia_meses
    year = dt.year + month // 12
    month = month % 12 + 1
    import calendar
    day = min(dt.day, calendar.monthrange(year, month)[1])
    return datetime(year, month, day)


def get_all_asistencias():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        SELECT a.id,
               e.nombre || ' ' || e.apellido AS empleado,
               e.departamento,
               t.nombre AS entrenamiento,
               t.categoria,
               a.fecha_realizacion,
               a.fecha_vencimiento,
               a.calificacion,
               a.estatus,
               a.notas,
               a.empleado_id,
               a.entrenamiento_id
        FROM asistencias a
        JOIN empleados e ON a.empleado_id = e.id
        JOIN entrenamientos t ON a.entrenamiento_id = t.id
        ORDER BY a.fecha_realizacion DESC
    ''')
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def add_asistencia(empleado_id, entrenamiento_id, fecha_realizacion, calificacion, notas):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT vigencia_meses FROM entrenamientos WHERE id=?", (entrenamiento_id,))
    row = c.fetchone()
    vigencia = row['vigencia_meses'] if row else 12
    venc_dt = _calc_vencimiento(fecha_realizacion, vigencia)
    fecha_vencimiento = venc_dt.strftime('%Y-%m-%d')
    estatus = 'Vigente' if venc_dt > datetime.now() else 'Vencido'
    c.execute(
        "INSERT INTO asistencias (empleado_id, entrenamiento_id, fecha_realizacion, fecha_vencimiento, calificacion, estatus, notas) VALUES (?,?,?,?,?,?,?)",
        (empleado_id, entrenamiento_id, fecha_realizacion, fecha_vencimiento, calificacion, estatus, notas)
    )
    conn.commit()
    conn.close()


def delete_asistencia(asist_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM asistencias WHERE id=?", (asist_id,))
    conn.commit()
    conn.close()


def update_estatus_asistencias():
    """Recalcula el estatus de todas las asistencias según la fecha actual."""
    conn = get_connection()
    c = conn.cursor()
    today = datetime.now().strftime('%Y-%m-%d')
    c.execute("UPDATE asistencias SET estatus='Vencido' WHERE fecha_vencimiento < ? AND estatus='Vigente'", (today,))
    c.execute("UPDATE asistencias SET estatus='Vigente' WHERE fecha_vencimiento >= ? AND estatus='Vencido'", (today,))
    conn.commit()
    conn.close()


# ────────────────── DASHBOARD / ESTADÍSTICAS ──────────────────

def get_stats():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) AS t FROM empleados WHERE activo=1")
    total_empleados = c.fetchone()['t']
    c.execute("SELECT COUNT(*) AS t FROM entrenamientos")
    total_entrenamientos = c.fetchone()['t']
    c.execute("SELECT COUNT(*) AS t FROM asistencias WHERE estatus='Vigente'")
    vigentes = c.fetchone()['t']
    c.execute("SELECT COUNT(*) AS t FROM asistencias WHERE estatus='Vencido'")
    vencidos = c.fetchone()['t']
    today = datetime.now()
    in_30 = (today + timedelta(days=30)).strftime('%Y-%m-%d')
    today_str = today.strftime('%Y-%m-%d')
    c.execute(
        "SELECT COUNT(*) AS t FROM asistencias WHERE estatus='Vigente' AND fecha_vencimiento<=? AND fecha_vencimiento>=?",
        (in_30, today_str)
    )
    proximos = c.fetchone()['t']
    conn.close()
    return {
        'total_empleados': total_empleados,
        'total_entrenamientos': total_entrenamientos,
        'certificaciones_vigentes': vigentes,
        'certificaciones_vencidas': vencidos,
        'proximos_vencer': proximos,
    }


def get_alertas_pronto(days=30):
    conn = get_connection()
    c = conn.cursor()
    today = datetime.now()
    in_days = (today + timedelta(days=days)).strftime('%Y-%m-%d')
    today_str = today.strftime('%Y-%m-%d')
    c.execute('''
        SELECT e.nombre || ' ' || e.apellido AS empleado,
               e.departamento,
               t.nombre AS entrenamiento,
               a.fecha_vencimiento,
               CAST(julianday(a.fecha_vencimiento) - julianday('now') AS INTEGER) AS dias_restantes
        FROM asistencias a
        JOIN empleados e ON a.empleado_id = e.id
        JOIN entrenamientos t ON a.entrenamiento_id = t.id
        WHERE a.estatus='Vigente' AND a.fecha_vencimiento<=? AND a.fecha_vencimiento>=?
        ORDER BY a.fecha_vencimiento ASC
    ''', (in_days, today_str))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_alertas_vencidas():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        SELECT e.nombre || ' ' || e.apellido AS empleado,
               e.departamento,
               t.nombre AS entrenamiento,
               a.fecha_vencimiento,
               CAST(julianday('now') - julianday(a.fecha_vencimiento) AS INTEGER) AS dias_vencido
        FROM asistencias a
        JOIN empleados e ON a.empleado_id = e.id
        JOIN entrenamientos t ON a.entrenamiento_id = t.id
        WHERE a.estatus='Vencido'
        ORDER BY a.fecha_vencimiento DESC
        LIMIT 30
    ''')
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_report_data():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        SELECT e.nombre, e.apellido, e.departamento, e.cargo,
               t.nombre AS entrenamiento, t.categoria,
               a.fecha_realizacion, a.fecha_vencimiento,
               a.calificacion, a.estatus
        FROM asistencias a
        JOIN empleados e ON a.empleado_id = e.id
        JOIN entrenamientos t ON a.entrenamiento_id = t.id
        ORDER BY e.apellido, e.nombre, t.nombre
    ''')
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_departamentos():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT DISTINCT departamento FROM empleados WHERE activo=1 ORDER BY departamento")
    rows = [r['departamento'] for r in c.fetchall()]
    conn.close()
    return rows
