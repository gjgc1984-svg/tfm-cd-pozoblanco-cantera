
from fpdf import FPDF
from tempfile import NamedTemporaryFile

def build_summary_pdf(title, subtitle, metrics, table_rows):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, title.encode("latin-1", "replace").decode("latin-1"), ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(0, 7, subtitle.encode("latin-1", "replace").decode("latin-1"))
    pdf.ln(2)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Indicadores principales", ln=True)
    pdf.set_font("Arial", "", 10)
    for key, value in metrics.items():
        line = f"- {key}: {value}"
        pdf.multi_cell(0, 6, line.encode("latin-1", "replace").decode("latin-1"))

    pdf.ln(2)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Muestra de jugadores", ln=True)
    pdf.set_font("Arial", "", 9)

    headers = ["Jugador", "Equipo", "Pos", "Rend.", "Fatiga"]
    widths = [60, 35, 15, 20, 25]
    for i, h in enumerate(headers):
        pdf.cell(widths[i], 8, h, border=1)
    pdf.ln()

    for row in table_rows[:15]:
        values = [
            str(row.get("player_name",""))[:28],
            str(row.get("team",""))[:16],
            str(row.get("position","")),
            f'{row.get("expected_next_performance",0):.2f}',
            str(row.get("fatigue_label","")),
        ]
        for i, v in enumerate(values):
            pdf.cell(widths[i], 7, v.encode("latin-1","replace").decode("latin-1"), border=1)
        pdf.ln()

    with NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        pdf.output(tmp.name)
        return tmp.name
