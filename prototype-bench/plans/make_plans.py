import json, os, re
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, Flowable, KeepTogether, ListFlowable, ListItem)
from reportlab.lib.styles import ParagraphStyle

H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(H, "data.json")))
FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Sans", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-B", FD + "DejaVuSans-Bold.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("Sans", normal="Sans", bold="Sans-B", italic="Sans", boldItalic="Sans-B")

INK = colors.HexColor("#23292e"); MUTED = colors.HexColor("#5d666e"); ACC = colors.HexColor("#c4500e")
RULE = colors.HexColor("#d9d3c7"); TINT = colors.HexColor("#f4efe6"); BLUE = colors.HexColor("#2f6fb0")
WATER = colors.HexColor("#9cc7e0"); WOOD = colors.HexColor("#d8b27a"); PVC = colors.HexColor("#efeee8"); STEEL = colors.HexColor("#8f979e"); RUB = colors.HexColor("#333333")

ss = lambda **k: ParagraphStyle("x", **{"fontName": "Sans", "fontSize": 9.5, "leading": 13.5, "textColor": INK, **k})
T1 = ss(fontName="Sans-B", fontSize=22, leading=26); SUB = ss(fontSize=12, leading=16, textColor=MUTED)
H2 = ss(fontName="Sans-B", fontSize=15, leading=19, spaceBefore=4, spaceAfter=8); H3 = ss(fontName="Sans-B", fontSize=11, leading=14, spaceBefore=8, spaceAfter=4)
BODY = ss(); SMALL = ss(fontSize=8, leading=10.5, textColor=MUTED); CELL = ss(fontSize=8, leading=10); CELLB = ss(fontName="Sans-B", fontSize=8, leading=10)
NOTE = ss(fontSize=9, leading=12.5, backColor=TINT, borderPadding=(7, 8, 7, 8), spaceBefore=6, spaceAfter=10)

TITLE = "Wind-powered dinghy bilge pump"
VER = "Build plans · Option A, 6″ PVC rotor · Prototype edition, December 2026"

def frame_page(c, doc):
    c.saveState(); w, h = letter
    c.setStrokeColor(RULE); c.setLineWidth(0.6); c.line(0.75 * inch, 0.62 * inch, w - 0.75 * inch, 0.62 * inch)
    c.setFont("Sans", 7.5); c.setFillColor(MUTED)
    c.drawString(0.75 * inch, 0.45 * inch, TITLE + " · build plans")
    c.drawRightString(w - 0.75 * inch, 0.45 * inch, f"Page {doc.page}")
    c.restoreState()

def img(name, width):
    from PIL import Image as PI
    p = os.path.join(H, name); iw, ih = PI.open(p).size
    return Image(p, width=width, height=width * ih / iw)

def table(rows, widths, head=True, zebra=True, align_right=()):
    t = Table(rows, colWidths=widths, repeatRows=1 if head else 0)
    st = [("FONT", (0, 0), (-1, -1), "Sans", 8), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE)]
    if head: st += [("FONT", (0, 0), (-1, 0), "Sans-B", 8), ("TEXTCOLOR", (0, 0), (-1, 0), MUTED), ("LINEBELOW", (0, 0), (-1, 0), 0.9, INK)]
    for c in align_right: st.append(("ALIGN", (c, 0), (c, -1), "RIGHT"))
    t.setStyle(TableStyle(st)); return t

P = lambda t, s=CELL: Paragraph(t, s)

# ---------- detail drawings ----------
class Detail(Flowable):
    def __init__(self, w, h, draw, caption):
        super().__init__(); self.w, self.h, self.draw, self.caption = w, h, draw, caption
    def wrap(self, *a): return self.w, self.h + 16
    def drawOn(self, canv, x, y, _sW=0):
        canv.saveState(); canv.translate(x, y + 16); canv.setStrokeColor(RULE); canv.setLineWidth(0.6); canv.rect(0, 0, self.w, self.h)
        self.draw(canv, self.w, self.h); canv.restoreState()
        canv.saveState(); canv.setFont("Sans-B", 8.5); canv.setFillColor(INK); canv.drawString(x, y + 3, self.caption); canv.restoreState()

def label(c, x, y, tx, ty, text, right=False):
    c.setStrokeColor(ACC); c.setLineWidth(0.6); c.line(x, y, tx, ty); c.setFillColor(ACC); c.circle(x, y, 1.4, fill=1, stroke=0)
    c.setFillColor(INK); c.setFont("Sans", 7)
    for i, ln in enumerate(text.split("\n")):
        (c.drawRightString if right else c.drawString)(tx + (-3 if right else 3), ty - 2.5 - i * 8.5, ln)

def box(c, x, y, w, h, fill, stroke=INK, lw=0.6):
    c.setFillColor(fill); c.setStrokeColor(stroke); c.setLineWidth(lw); c.rect(x, y, w, h, fill=1, stroke=1)

def draw_valve(c, W, H):
    # cross-section of the homemade flap valve, flow upward
    cx, y0 = W * 0.42, 22; bw, bh = 46, 120
    box(c, cx - bw / 2, y0, 7, bh, PVC); box(c, cx + bw / 2 - 7, y0, 7, bh, PVC)          # coupling walls
    box(c, cx - bw / 2 + 7, y0 + 8, bw - 14, bh * 0.38 - 8, WATER, stroke=WATER)          # water below
    box(c, cx - bw / 2 + 7, y0 + bh * 0.38, bw - 14, 6, PVC)                              # PVC disc
    c.setFillColor(colors.white); c.rect(cx - 5, y0 + bh * 0.38, 10, 6, fill=1, stroke=0)  # hole in disc
    c.setFillColor(RUB); c.setStrokeColor(RUB)
    p = c.beginPath(); p.moveTo(cx - 13, y0 + bh * 0.38 + 6); p.lineTo(cx + 13, y0 + bh * 0.38 + 15); p.lineTo(cx + 13, y0 + bh * 0.38 + 18); p.lineTo(cx - 13, y0 + bh * 0.38 + 9); p.close(); c.drawPath(p, fill=1, stroke=0)
    box(c, cx - 15, y0 + bh * 0.38 + 6, 3, 6, STEEL, STEEL)                               # screw
    c.setStrokeColor(BLUE); c.setLineWidth(1.4); c.line(cx, y0 + 18, cx, y0 + bh * 0.38 - 4); c.line(cx, y0 + bh * 0.38 + 22, cx, y0 + bh - 14)
    c.setFillColor(BLUE); p = c.beginPath(); p.moveTo(cx - 4, y0 + bh - 18); p.lineTo(cx + 4, y0 + bh - 18); p.lineTo(cx, y0 + bh - 10); p.close(); c.drawPath(p, fill=1, stroke=0)
    label(c, cx + bw / 2, y0 + bh - 20, W - 70, y0 + bh + 4, "PVC coupling")
    label(c, cx + 12, y0 + bh * 0.38 + 15, W - 70, y0 + bh * 0.62, "rubber faucet\nwasher (flap)")
    label(c, cx - 14, y0 + bh * 0.38 + 9, 10, y0 + bh * 0.85, "#6 screw\nat one edge")
    label(c, cx + 14, y0 + bh * 0.38 + 3, W - 70, y0 + bh * 0.33, "disc cut from\nPVC cap, drilled")
    c.setFont("Sans", 7); c.setFillColor(MUTED); c.drawString(8, 8, "Water lifts the flap going up; the flap seals coming back.")

def draw_piston(c, W, H):
    cy, x0 = H * 0.5, 24
    box(c, x0, cy + 22, W - 48, 6, PVC); box(c, x0, cy - 28, W - 48, 6, PVC)
    box(c, x0, cy - 22, W - 48, 44, WATER, stroke=WATER)
    px = W * 0.55
    box(c, px - 18, cy - 21, 3, 42, STEEL); box(c, px - 15, cy - 22, 5, 44, RUB, RUB); box(c, px - 10, cy - 22, 5, 44, RUB, RUB); box(c, px - 5, cy - 21, 3, 42, STEEL)
    box(c, x0 - 14, cy - 1.5, px - 2 - x0 + 14, 3, STEEL, STEEL); box(c, px - 2, cy - 3, 6, 6, STEEL, STEEL)
    label(c, x0 + 30, cy + 28, x0, H - 12, "PVC pipe (pump cylinder)")
    label(c, px - 10, cy + 22, px + 20, H - 12, "2 rubber faucet washers,\nsnug sliding fit")
    label(c, px - 4, cy - 21, px + 20, 26, "fender washer each side")
    label(c, x0 + 20, cy - 1, x0, 26, "¼″ bolt, to the\nconnecting rod")

def draw_drive(c, W, H):
    cx, L, sw = W * 0.26, W * 0.58, W * 0.46
    def lab(x, y, ty, t): label(c, x, y, L, ty, t)
    y = 12; box(c, cx - sw / 2, y, sw, 10, WOOD); lab(cx + sw / 2, y + 5, 12, "mounting board (¾″ plywood)")
    box(c, cx - 7, y + 10, 14, 2, STEEL, STEEL); lab(cx + 7, y + 11, 27, "greased fender washer: the pivot")
    box(c, cx - 3, y + 12, 6, H - y - 14, STEEL, STEEL); c.setFillColor(STEEL); c.circle(cx, y + 13, 3, fill=1, stroke=0)
    yc = 30; box(c, cx - 8, yc, 50, 9, WOOD); box(c, cx + 34, yc - 8, 4, 9, STEEL, STEEL)
    lab(cx + 42, yc + 5, 46, "2×4 crank arm, ¼″ bolt crank pin")
    yf = 46; box(c, cx - 24, yf, 48, 24, colors.HexColor("#b5b2a8")); lab(cx + 24, yf + 12, 64, "flywheel: 3″ PVC cap filled with mortar")
    yl = 76; box(c, cx - sw / 2, yl, sw, 8, WOOD)                                           # cover lid
    c.setStrokeColor(INK); c.setDash(3, 2); c.setLineWidth(0.6); c.rect(cx - sw / 2 + 4, y + 10, sw - 8, yl - y - 10, fill=0, stroke=1); c.setDash()
    lab(cx + sw / 2, yl + 4, 84, "drive cover: plywood lid and sides\n(dashed), open ends drain")
    box(c, cx - 9, yl + 9, 18, 2.5, RUB, RUB); lab(cx + 9, yl + 10, 104, "rubber drip collar")
    yx = 92; box(c, cx - sw / 2, yx, sw, 16, colors.HexColor("#a5a37a")); lab(cx + sw / 2, yx + 8, 118, "bottom crossbar (2×4)")
    yb = yx + 16; box(c, cx - 26, yb, 52, 12, colors.HexColor("#a5a37a")); box(c, cx - 5, yb, 10, 12, colors.HexColor("#e9dcb8"))
    lab(cx + 26, yb + 5, 134, "treated 2×4 block, CPVC bushing inside")
    box(c, cx - 9, yb + 10, 18, 2.5, RUB, RUB); lab(cx + 9, yb + 11, 148, "rubber drip collar")
    ye = yb + 22; box(c, cx - 8, ye - 4, 16, 4, STEEL, STEEL); box(c, cx - 56, ye, 112, 9, WOOD)
    lab(cx + 56, ye + 5, 166, "rotor end plate, hose clamp under it")
    c.setFont("Sans", 7); c.setFillColor(MUTED); c.drawString(L, H - 10, "Weight rides on the rounded rod end.")

story = []
# ---------- page 1: cover ----------
story += [Paragraph(TITLE, T1), Spacer(1, 4), Paragraph(VER, SUB), Spacer(1, 12), img("model.png", 4.6 * inch), Spacer(1, 10)]
spec = [["What it does", "Pumps rain out of a moored dinghy using the wind. No battery, solar panel or wiring."],
        ["Rotor", "12 3/16″ across × 15 3/4″ tall, from 6″ PVC pipe sawn in half. Turns in wind from any direction."],
        ["Pump", "¾″ PVC piston pump, 13/16″ stroke, two homemade rubber flap valves. Lifts 24″ from the bilge floor to over the side."],
        ["Size", f"Stands about {re.search(r'stands about (.+?) above', D['notes']).group(1)} above the seat. Clamps to a seat with two cleats and four wing nuts."],
        ["Weatherproofing", "Sealed wood, plastic bushings, rubber drip collars on the shaft and a cover over the crank and flywheel."],
        ["Materials", f"About ${sum(b['cost'] for b in D['buy']):.0f}, all from a lumber store (less if you have offcuts)."],
        ["Build time", "A weekend: about 6 to 8 hours of work, plus a day for the mortar flywheel to cure."],
        ["Skill", "Basic: sawing, drilling square holes, PVC gluing."]]
story += [table([[P(a, CELLB), P(b)] for a, b in spec], [1.25 * inch, 5.75 * inch], head=False)]
story.append(PageBreak())

# ---------- page 2: performance, tools ----------
story.append(Paragraph("What to expect", H2))
story.append(Paragraph("Estimated water pumped at a 24″ lift. These are calculated figures from the design model, not yet measured on a built pump: the prototype test (page 9) checks them.", BODY))
story.append(Spacer(1, 6))
rows = [["Wind", "Rotor speed", "Water pumped", "Per hour", "Status"]]
for r in D["sim"]:
    st = {"pumping": "pumps", "stalled": "too light to turn the pump", "torque": "too light to turn the pump"}[r["status"]]
    rows.append([f"{r['v']*2.237:.0f} mph ({r['v']:.1f} m/s)", f"{r['rpm']:.0f} rpm", f"{r['Lmin']:.2f} L/min", f"{r['Lmin']*60:.0f} L ({r['Lmin']*60/3.785:.0f} gal)", st])
story += [table(rows, [1.55 * inch, 1.1 * inch, 1.2 * inch, 1.45 * inch, 1.7 * inch], align_right=(1, 2, 3)), Spacer(1, 6)]
story.append(Paragraph("<b>Best use:</b> keeping rain out of a dinghy on a mooring or at a dock. It pumps hardest in the windy weather that brings the rain. <b>It is not a safety pump:</b> it cannot keep up with a leak or a breaking wave, and it does nothing in a calm.", NOTE))
story.append(Paragraph("Tools", H3))
tools = ["Circular saw or handsaw, and a jigsaw (for the discs and to split the 6″ pipe)", "Drill with ½″, ¼″, ⅛″ bits; a drill guide or drill press for the square ½″ holes",
         "File (to round the shaft end), hacksaw (rod and bolts)", "PVC primer and cement, screwdriver, wrenches, tape measure, square, plumb line or level",
         "Bucket and trowel for the mortar, waterproof grease, candle wax"]
story.append(ListFlowable([ListItem(Paragraph(t, BODY), leftIndent=10) for t in tools], bulletType="bullet", start="•", leftIndent=12))
story.append(Paragraph("Hardware also needed (small, not on the cut list)", H3))
story.append(Paragraph("Stainless or hot-dip galvanised screws 1¼″ and 2½″ (about 40), 4 hose clamps for the ½″ shaft, 2 hose clamps for the hoses, a scrap of window screen, a few #6 stainless screws, rust-proof paint for the steel rod.", BODY))
story.append(PageBreak())

# ---------- page 3: drawings ----------
story.append(Paragraph("Drawings", H2))
story.append(Paragraph("Overall sizes include the 4′ dinghy seat, shown for placement. Heights are measured from the bilge floor.", SMALL))
story.append(Spacer(1, 6))
story += [Paragraph("Front", H3), img("vF.png", 5.2 * inch)]
two = Table([[Paragraph("Side", H3), Paragraph("Top", H3)], [img("vS.png", 3.4 * inch), img("vT.png", 3.4 * inch)]], colWidths=[3.55 * inch, 3.55 * inch])
two.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
story += [two, PageBreak()]

# ---------- page 4: exploded ----------
story.append(Paragraph("How it goes together", H2))
story.append(img("explode.png", 5.6 * inch))
story.append(Paragraph("Numbers match the parts list on the next page. The parts stacked on the shaft (pivot, crank, flywheel, bearing blocks, end plates) are shown clearer in the drive detail on page 7.", SMALL))
story.append(PageBreak())

# ---------- page 5: parts list ----------
story.append(Paragraph("Parts list and cut list", H2))
rows = [["No.", "Qty", "Part", "Material", "Cut size"]]
for r in D["rows"]:
    rows.append([str(r["n"]), str(r["qty"]), P(r["name"]), P(r["mat"]), P(r["txt"] if r["txt"] != "—" else "—")])
story += [table(rows, [0.4 * inch, 0.4 * inch, 2.3 * inch, 2.4 * inch, 1.5 * inch]), PageBreak()]

# ---------- page 6: shopping ----------
story.append(Paragraph("Shopping list", H2))
story.append(Paragraph("Lengths are what to buy, with the cuts packed into them. Prices are typical US lumber store prices and will vary.", SMALL)); story.append(Spacer(1, 6))
rows = [["Buy", "Item", "About"]]; tot = 0
for b in D["buy"]:
    if b["cost"] == 0: continue
    rows.append([b["qty"], P(b["name"]), f"${b['cost']:.2f}"]); tot += b["cost"]
rows.append(["", P("<b>Total</b>"), f"${tot:.2f}"])
t = table(rows, [1.1 * inch, 4.9 * inch, 1.0 * inch], align_right=(2,)); t.setStyle(TableStyle([("FONT", (2, -1), (2, -1), "Sans-B", 8), ("LINEABOVE", (0, -1), (-1, -1), 0.9, INK)]))
story += [t, Spacer(1, 8), Paragraph("All the plywood parts come out of one 2′ × 4′ panel. Buy exterior-glue plywood (CDX or BC): interior project panels come apart when they stay wet. If your store has no 2′ × 4′ exterior panels, most will cut a sheet for you. The 6″ PVC is usually sold by the foot at the counter or in 2′ lengths.", NOTE), PageBreak()]

# ---------- page 7: details ----------
story.append(Paragraph("Details of the homemade parts", H2))
W = 7.0 * inch
story += [Detail(W, 2.55 * inch, draw_drive, "Drive detail: what sits on the shaft, bottom to top (side view, cut through the middle)"), Spacer(1, 12)]
dt = Table([[Detail(3.4 * inch, 2.05 * inch, draw_valve, "Flap valve (make two)"), Detail(3.4 * inch, 2.05 * inch, draw_piston, "Piston in the pump cylinder")]], colWidths=[3.5 * inch, 3.5 * inch])
dt.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
story += [dt, Spacer(1, 10)]
story.append(Paragraph("<b>Flap valves:</b> the inlet valve goes below the tee and the outlet valve above it, both with the flap on the top side of the disc so water can only move up. Test each one by blowing through it: air passes one way only.", BODY))
story.append(Spacer(1, 4))
story.append(Paragraph("<b>Piston fit:</b> tighten the nut until the rubber washers just touch the pipe all round. Too tight and the rotor stalls in light wind; too loose and water slips past. Grease it.", BODY))
story.append(PageBreak())

# ---------- page 8: steps ----------
story.append(Paragraph("Assembly", H2))
story.append(ListFlowable([ListItem(Paragraph(s, BODY), leftIndent=22, value=i + 1) for i, s in enumerate(D["steps"])], bulletType="1", bulletFontName="Sans-B", bulletColor=ACC, leftIndent=22, spaceBefore=2))
story.append(PageBreak())

# ---------- page 9: test, use, care ----------
story.append(Paragraph("Test it", H2))
tests = ["Turn the rotor by hand with the pump primed: water should come out on every turn.",
         "Put a box fan or leaf blower in front of the rotor and read the wind speed with an anemometer at the rotor.",
         "At each wind speed, time how long it takes to fill a measuring jug at the outlet. Litres ÷ minutes = L/min.",
         "Note the lowest wind speed that starts it turning on its own, and the lowest that keeps it pumping.",
         "Compare with the table on page 2. If it is well below, check the piston is not too tight and the shaft turns freely by itself."]
story.append(ListFlowable([ListItem(Paragraph(s, BODY), leftIndent=14) for s in tests], bulletType="1", bulletFontName="Sans-B", bulletColor=ACC, leftIndent=16))
log = [["Wind (mph)", "Starts on its own?", "Time to fill (s)", "Volume (L)", "L/min", "Notes"]] + [[""] * 6 for _ in range(7)]
lt = table(log, [0.9 * inch, 1.2 * inch, 1.1 * inch, 0.9 * inch, 0.8 * inch, 2.1 * inch]); lt.setStyle(TableStyle([("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white]), ("GRID", (0, 0), (-1, -1), 0.4, RULE), ("TOPPADDING", (0, 1), (-1, -1), 9), ("BOTTOMPADDING", (0, 1), (-1, -1), 9)]))
story += [Spacer(1, 6), Paragraph("Test log", H3), lt]
story.append(Paragraph("Use and care", H2))
care = ["Set the suction hose at the lowest point of the bilge, screened. Lead the outlet over the gunwale so it ends above the waterline, or water can siphon back in.",
        "Strap the rotor in storms and remove the pump when you use the boat.",
        "Every month: grease the bushings, pivot washer and piston; check the flaps seal and the drip collars are tight on the shaft.",
        "Every year: sand and recoat any bare wood, and touch up the paint on the rod.",
        "Every season: replace the rubber faucet washers (piston and flaps). They are the parts that wear.",
        "Rinse with fresh water after salt spray. Keep the drive cover on: it is what keeps the crank and pivot dry."]
story.append(ListFlowable([ListItem(Paragraph(s, BODY), leftIndent=10) for s in care], bulletType="bullet", start="•", leftIndent=12))
story.append(Paragraph("<b>Limits.</b> This pump moves about a litre a minute in a good breeze. It is for rainwater in a moored dinghy. Do not rely on it to keep a boat afloat, and check your boat regularly.", NOTE))

doc = BaseDocTemplate(os.path.join(H, "dinghy_wind_bilge_pump_plans.pdf"), pagesize=letter, leftMargin=0.75 * inch, rightMargin=0.75 * inch, topMargin=0.7 * inch, bottomMargin=0.85 * inch,
                      title=TITLE + " build plans", author="")
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")], onPage=frame_page)])
doc.build(story)
print("ok")
