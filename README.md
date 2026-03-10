# Control de Entrenamientos — RRHH

Sistema de gestión de entrenamientos impartidos por la organización, desarrollado en Python con Tkinter.

## Características

- **Dashboard** — KPIs en tiempo real: empleados activos, certificaciones vigentes/vencidas, próximas a vencer
- **Empleados** — Alta, edición y baja lógica de colaboradores
- **Entrenamientos** — Catálogo con categorías, duración y vigencia configurable
- **Asistencias** — Registro de participantes con calificación, cálculo automático de vencimiento
- **Reportes** — Filtros por estatus/departamento, exportación a Excel y PDF

## Requisitos

- Python 3.8+
- Tkinter (incluido con Python)
- openpyxl
- reportlab

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

La base de datos SQLite se crea automáticamente en el directorio del proyecto (`training_manager.db`).

## Estructura

```
training_manager/
├── main.py               # Punto de entrada
├── database.py           # Base de datos SQLite
├── config.py             # Colores y constantes
├── requirements.txt
├── views/
│   ├── dashboard.py
│   ├── empleados.py
│   ├── entrenamientos.py
│   ├── asistencias.py
│   └── reportes.py
└── utils/
    └── exportar.py       # Exportación Excel / PDF
```
