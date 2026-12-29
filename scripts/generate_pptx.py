"""
Genere une presentation PowerPoint (.pptx) propre et concise (8 slides)
pour la soutenance du Mini-Projet G08 : Virtualisation d'un serveur DHCP.
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE = Path(__file__).resolve().parent.parent
SHOTS = BASE / "screenshots"
OUT_PPTX = BASE / "Presentation_G08_Virtualisation_DHCP.pptx"

# Palette EMSI sobre et moderne
GREEN = RGBColor(0, 112, 60)
DARK_BLUE = RGBColor(20, 52, 82)
LIGHT_BG = RGBColor(246, 248, 250)
WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(33, 37, 41)
TEXT_MUTED = RGBColor(100, 110, 120)
BORDER = RGBColor(210, 218, 226)
SOFT_GREEN = RGBColor(232, 245, 238)
SOFT_BLUE = RGBColor(235, 242, 250)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def set_bg(slide, color=LIGHT_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str = "", page_num: int = 0):
    # Top bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = DARK_BLUE
    bar.line.fill.background()

    # Accent green stripe
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.05), Inches(13.333), Inches(0.08))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = GREEN
    stripe.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.15), Inches(11.5), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Calibri"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        tb2 = slide.shapes.add_textbox(Inches(0.6), Inches(0.64), Inches(11.5), Inches(0.35))
        p2 = tb2.text_frame.paragraphs[0]
        p2.text = subtitle
        p2.font.name = "Calibri"
        p2.font.size = Pt(14)
        p2.font.color.rgb = RGBColor(200, 220, 235)

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(9.5), Inches(0.35))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "EMSI 4IIR (Groupe 1)  |  Projet : Virtualisation d'un serveur DHCP  |  BATICHA Akram & AOUINA Mehdi"
    fp.font.name = "Calibri"
    fp.font.size = Pt(11)
    fp.font.color.rgb = TEXT_MUTED

    if page_num > 0:
        pg = slide.shapes.add_textbox(Inches(12.0), Inches(7.05), Inches(0.8), Inches(0.35))
        pp = pg.text_frame.paragraphs[0]
        pp.text = f"{page_num} / 8"
        pp.alignment = PP_ALIGN.RIGHT
        pp.font.name = "Calibri"
        pp.font.size = Pt(11)
        pp.font.bold = True
        pp.font.color.rgb = DARK_BLUE


def add_card(slide, left, top, width, height, title=None, bg_color=WHITE, border_color=BORDER, title_color=DARK_BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.2)
    if title:
        tb = slide.shapes.add_textbox(left + Inches(0.22), top + Inches(0.14), width - Inches(0.44), Inches(0.42))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = title_color
    return card


def add_bullets(slide, left, top, width, height, items, font_size=15.5, space_after=8):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = "• " + lead + " "
            r1.font.name = "Calibri"
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = DARK_BLUE
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = "Calibri"
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = TEXT_DARK
        else:
            p.text = "• " + item
            p.font.name = "Calibri"
            p.font.size = Pt(font_size)
            p.font.color.rgb = TEXT_DARK


# ============================================================================
# SLIDE 1 : PAGE DE GARDE
# ============================================================================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, DARK_BLUE)

# Left vertical green accent
acc = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.35), Inches(7.5))
acc.fill.solid()
acc.fill.fore_color.rgb = GREEN
acc.line.fill.background()

# Institution header
tb = s1.shapes.add_textbox(Inches(0.9), Inches(0.7), Inches(11.5), Inches(0.9))
tf = tb.text_frame
p = tf.paragraphs[0]
p.text = "ÉCOLE MAROCAINE DES SCIENCES DE L'INGÉNIEUR (EMSI)"
p.font.name = "Calibri"
p.font.size = Pt(20)
p.font.bold = True
p.font.color.rgb = RGBColor(120, 220, 165)

p2 = tf.add_paragraph()
p2.text = "4ème Année IIR — Groupe 1  |  Module : Virtualisation & Cloud"
p2.font.name = "Calibri"
p2.font.size = Pt(15)
p2.font.color.rgb = RGBColor(210, 225, 240)

# Main title block
box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(2.0), Inches(11.5), Inches(2.7))
box.adjustments[0] = 0.04
box.fill.solid()
box.fill.fore_color.rgb = RGBColor(28, 68, 105)
box.line.color.rgb = GREEN
box.line.width = Pt(2)

tb_t = s1.shapes.add_textbox(Inches(1.3), Inches(2.25), Inches(10.7), Inches(2.2))
tft = tb_t.text_frame
tft.word_wrap = True
pt0 = tft.paragraphs[0]
pt0.text = "PROJET DE VIRTUALISATION"
pt0.font.name = "Calibri"
pt0.font.size = Pt(16)
pt0.font.bold = True
pt0.font.color.rgb = RGBColor(120, 220, 165)

pt1 = tft.add_paragraph()
pt1.text = "Virtualisation d'un serveur DHCP"
pt1.font.name = "Calibri"
pt1.font.size = Pt(42)
pt1.font.bold = True
pt1.font.color.rgb = WHITE
pt1.space_before = Pt(6)

pt2 = tft.add_paragraph()
pt2.text = "Déploiement d'un serveur DHCP sous Ubuntu Server 24.04 LTS dans un réseau interne isolé VirtualBox et validation de l'attribution automatique des adresses IP"
pt2.font.name = "Calibri"
pt2.font.size = Pt(17)
pt2.font.color.rgb = RGBColor(220, 232, 245)
pt2.space_before = Pt(10)

# Authors & Professor
tb_a = s1.shapes.add_textbox(Inches(0.9), Inches(5.3), Inches(6.0), Inches(1.4))
tfa = tb_a.text_frame
pa0 = tfa.paragraphs[0]
pa0.text = "Réalisé par :"
pa0.font.name = "Calibri"
pa0.font.size = Pt(15)
pa0.font.bold = True
pa0.font.color.rgb = RGBColor(120, 220, 165)

for name in ["BATICHA Akram", "AOUINA Mehdi"]:
    pn = tfa.add_paragraph()
    pn.text = name
    pn.font.name = "Calibri"
    pn.font.size = Pt(20)
    pn.font.bold = True
    pn.font.color.rgb = WHITE

tb_p = s1.shapes.add_textbox(Inches(7.5), Inches(5.3), Inches(4.9), Inches(1.4))
tfp = tb_p.text_frame
pp0 = tfp.paragraphs[0]
pp0.text = "Encadré par :"
pp0.alignment = PP_ALIGN.RIGHT
pp0.font.name = "Calibri"
pp0.font.size = Pt(15)
pp0.font.bold = True
pp0.font.color.rgb = RGBColor(120, 220, 165)

pp1 = tfp.add_paragraph()
pp1.text = "Pr A. OUARDI"
pp1.alignment = PP_ALIGN.RIGHT
pp1.font.name = "Calibri"
pp1.font.size = Pt(20)
pp1.font.bold = True
pp1.font.color.rgb = WHITE

pp2 = tfp.add_paragraph()
pp2.text = "Année universitaire : 2026 – 2027"
pp2.alignment = PP_ALIGN.RIGHT
pp2.font.name = "Calibri"
pp2.font.size = Pt(14)
pp2.font.color.rgb = RGBColor(190, 210, 225)
pp2.space_before = Pt(10)


# ============================================================================
# SLIDE 2 : CONTEXTE ET OBJECTIFS
# ============================================================================
s2 = prs.slides.add_slide(BLANK)
set_bg(s2)
add_header(s2, "1. Contexte et objectifs du projet", "Virtualisation réseau & automatisation de l'adressage IP", 2)

add_card(s2, Inches(0.6), Inches(1.45), Inches(5.9), Inches(2.5), "Pourquoi virtualiser un serveur DHCP ?", WHITE, BORDER, GREEN)
add_bullets(s2, Inches(0.85), Inches(2.0), Inches(5.4), Inches(1.8), [
    ("Cloisonnement & sécurité :", "tester un service réseau sans perturber le LAN physique."),
    ("Économie de matériel :", "un seul PC héberge le serveur, le client et le vSwitch."),
    ("Reproductibilité :", "sauvegarde rapide via snapshots et clonage de VMs."),
], font_size=15)

add_card(s2, Inches(6.8), Inches(1.45), Inches(5.9), Inches(2.5), "Le protocole DHCP en bref", WHITE, BORDER, DARK_BLUE)
add_bullets(s2, Inches(7.05), Inches(2.0), Inches(5.4), Inches(1.8), [
    ("Rôle :", "attribuer automatiquement IP, masque, passerelle et DNS."),
    ("Avantage :", "élimine les erreurs manuelles et les conflits d'adresses IP."),
    ("Cycle DORA :", "Discover → Offer → Request → Acknowledge."),
], font_size=15)

add_card(s2, Inches(0.6), Inches(4.25), Inches(12.1), Inches(2.5), "Objectifs du Projet", SOFT_GREEN, GREEN, GREEN)
add_bullets(s2, Inches(0.9), Inches(4.8), Inches(11.5), Inches(1.8), [
    ("Hyperviseur Type 2 :", "déployer 2 VMs Ubuntu Server 24.04 LTS sous Oracle VM VirtualBox."),
    ("Réseau virtuel isolé :", "interconnecter serveur et client sur un réseau interne dédié (dhcp-net)."),
    ("Service DHCP :", "configurer isc-dhcp-server (IP fixe 192.168.100.1/24, plage .50 à .100) et créer un snapshot."),
    ("Validation :", "prouver l'attribution automatique (logs DORA, baux actifs, ip address show et ping)."),
], font_size=15.5, space_after=6)


# ============================================================================
# SLIDE 3 : ARCHITECTURE DE LA MAQUETTE
# ============================================================================
s3 = prs.slides.add_slide(BLANK)
set_bg(s3)
add_header(s3, "2. Architecture de la maquette", "Réseau interne isolé (vSwitch dhcp-net) sous Oracle VM VirtualBox", 3)

# Outer hypervisor box
hyp = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.4), Inches(8.1), Inches(5.35))
hyp.adjustments[0] = 0.03
hyp.fill.solid()
hyp.fill.fore_color.rgb = WHITE
hyp.line.color.rgb = DARK_BLUE
hyp.line.width = Pt(1.8)

t_hyp = s3.shapes.add_textbox(Inches(0.85), Inches(1.5), Inches(7.5), Inches(0.4))
p_hyp = t_hyp.text_frame.paragraphs[0]
p_hyp.text = "Oracle VM VirtualBox (Hyperviseur Type 2 — Hôte Windows 64 bits)"
p_hyp.font.name = "Calibri"
p_hyp.font.size = Pt(14)
p_hyp.font.bold = True
p_hyp.font.color.rgb = DARK_BLUE

# NAT pill above server
nat = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.15), Inches(2.0), Inches(2.9), Inches(0.65))
nat.fill.solid()
nat.fill.fore_color.rgb = RGBColor(235, 238, 242)
nat.line.color.rgb = TEXT_MUTED
tf_nat = nat.text_frame
tf_nat.word_wrap = True
p_nat = tf_nat.paragraphs[0]
p_nat.alignment = PP_ALIGN.CENTER
p_nat.text = "NAT (enp0s3)\nInstallation paquet uniquement"
p_nat.font.name = "Calibri"
p_nat.font.size = Pt(11.5)
p_nat.font.color.rgb = TEXT_MUTED

# VM 1: DHCP-Server
vm1 = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(2.95), Inches(3.35), Inches(2.05))
vm1.adjustments[0] = 0.05
vm1.fill.solid()
vm1.fill.fore_color.rgb = SOFT_BLUE
vm1.line.color.rgb = DARK_BLUE
vm1.line.width = Pt(1.8)
tf1 = vm1.text_frame
tf1.word_wrap = True
p1 = tf1.paragraphs[0]
p1.alignment = PP_ALIGN.CENTER
p1.text = "VM 1 : DHCP-Server"
p1.font.name = "Calibri"
p1.font.size = Pt(16)
p1.font.bold = True
p1.font.color.rgb = DARK_BLUE
for line in ["Ubuntu Server 24.04 LTS", "enp0s8 : 192.168.100.1/24 (Statique)", "Service : isc-dhcp-server", "Plage : .50 → .100 | Snapshot OK"]:
    pl = tf1.add_paragraph()
    pl.alignment = PP_ALIGN.CENTER
    pl.text = line
    pl.font.name = "Calibri"
    pl.font.size = Pt(12.5)
    pl.font.color.rgb = TEXT_DARK

# VM 2: DHCP-Client
vm2 = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.95), Inches(2.95), Inches(3.35), Inches(2.05))
vm2.adjustments[0] = 0.05
vm2.fill.solid()
vm2.fill.fore_color.rgb = SOFT_GREEN
vm2.line.color.rgb = GREEN
vm2.line.width = Pt(1.8)
tf2 = vm2.text_frame
tf2.word_wrap = True
p2 = tf2.paragraphs[0]
p2.alignment = PP_ALIGN.CENTER
p2.text = "VM 2 : DHCP-Client"
p2.font.name = "Calibri"
p2.font.size = Pt(16)
p2.font.bold = True
p2.font.color.rgb = GREEN
for line in ["Ubuntu Server 24.04 LTS", "enp0s3 : DHCP automatique", "IP obtenue : 192.168.100.50/24", "1 seule carte (100 % isolée)"]:
    pl = tf2.add_paragraph()
    pl.alignment = PP_ALIGN.CENTER
    pl.text = line
    pl.font.name = "Calibri"
    pl.font.size = Pt(12.5)
    pl.font.color.rgb = TEXT_DARK

# vSwitch bar
vsw = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(5.45), Inches(7.35), Inches(1.0))
vsw.adjustments[0] = 0.1
vsw.fill.solid()
vsw.fill.fore_color.rgb = GREEN
vsw.line.fill.background()
tfv = vsw.text_frame
tfv.word_wrap = True
pv = tfv.paragraphs[0]
pv.alignment = PP_ALIGN.CENTER
pv.text = "Réseau interne isolé (vSwitch VirtualBox : dhcp-net)"
pv.font.name = "Calibri"
pv.font.size = Pt(15.5)
pv.font.bold = True
pv.font.color.rgb = WHITE
pv2 = tfv.add_paragraph()
pv2.alignment = PP_ALIGN.CENTER
pv2.text = "Sous-réseau : 192.168.100.0/24  |  Masque : 255.255.255.0  |  Broadcast : 192.168.100.255"
pv2.font.name = "Calibri"
pv2.font.size = Pt(12)
pv2.font.color.rgb = RGBColor(230, 248, 238)

# Simple vertical connectors
for x, y, h in [(Inches(2.58), Inches(2.65), Inches(0.30)), (Inches(2.58), Inches(5.0), Inches(0.45)), (Inches(6.60), Inches(5.0), Inches(0.45))]:
    conn = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, Inches(0.06), h)
    conn.fill.solid()
    conn.fill.fore_color.rgb = DARK_BLUE
    conn.line.fill.background()

# Right explanation card
add_card(s3, Inches(9.0), Inches(1.4), Inches(3.75), Inches(5.35), "Pourquoi Réseau interne ?", WHITE, GREEN, GREEN)
add_bullets(s3, Inches(9.2), Inches(2.0), Inches(3.35), Inches(4.6), [
    ("Pas de NAT :", "VirtualBox impose son propre DHCP et isole les VMs entre elles."),
    ("Pas de Bridged :", "risque de conflit avec le routeur physique (rogue DHCP)."),
    ("Réseau interne :", "vSwitch totalement isolé → seul notre serveur répond."),
    ("Résultat :", "maquette 100 % fiable et sans danger pour le réseau local."),
], font_size=14, space_after=10)


# ============================================================================
# SLIDE 4 : SPECIFICATIONS & PLAN D'ADRESSAGE
# ============================================================================
s4 = prs.slides.add_slide(BLANK)
set_bg(s4)
add_header(s4, "3. Spécifications des VMs et plan d'adressage", "Ressources virtuelles et vérification du sous-réseau 192.168.100.0/24", 4)

rows, cols = 8, 3
tbl_shape = s4.shapes.add_table(rows, cols, Inches(0.6), Inches(1.5), Inches(12.1), Inches(4.55))
tbl = tbl_shape.table
tbl.columns[0].width = Inches(3.3)
tbl.columns[1].width = Inches(4.4)
tbl.columns[2].width = Inches(4.4)

data = [
    ["Paramètre", "VM 1 : DHCP-Server", "VM 2 : DHCP-Client"],
    ["Système invité", "Ubuntu Server 24.04 LTS (64 bits)", "Ubuntu Server 24.04 LTS (64 bits)"],
    ["RAM / CPU / Disque", "1 Go / 1 vCPU / 10 Go VDI dynamique", "1 Go / 1 vCPU / 10 Go VDI dynamique"],
    ["Interfaces réseau", "enp0s3 (NAT) + enp0s8 (dhcp-net)", "enp0s3 uniquement (dhcp-net)"],
    ["Adresse MAC (dhcp-net)", "08:00:27:e1:e2:ba", "08:00:27:69:6f:64"],
    ["Adresse IPv4 & Masque", "192.168.100.1 / 24 (Statique)", "192.168.100.50 / 24 (Dynamique DHCP)"],
    ["Adresse réseau", "192.168.100.0", "192.168.100.0"],
    ["Adresse de broadcast", "192.168.100.255", "192.168.100.255"],
]

for r_idx, row in enumerate(data):
    for c_idx, val in enumerate(row):
        cell = tbl.cell(r_idx, c_idx)
        cell.text = val
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Calibri"
        p.font.size = Pt(14.5)
        if r_idx == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = DARK_BLUE
            p.font.bold = True
            p.font.color.rgb = WHITE
        else:
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 1 else LIGHT_BG
            p.font.bold = (c_idx == 0)
            p.font.color.rgb = DARK_BLUE if c_idx == 0 else TEXT_DARK

# Bottom note
note = add_card(s4, Inches(0.6), Inches(6.22), Inches(12.1), Inches(0.62), bg_color=SOFT_GREEN, border_color=GREEN)
tn = s4.shapes.add_textbox(Inches(0.85), Inches(6.32), Inches(11.6), Inches(0.42))
pn = tn.text_frame.paragraphs[0]
pn.text = "Vérification : même adresse réseau (192.168.100.0/24) et même broadcast (192.168.100.255) → communication directe validée."
pn.font.name = "Calibri"
pn.font.size = Pt(14.5)
pn.font.bold = True
pn.font.color.rgb = GREEN


# ============================================================================
# SLIDE 5 : CONFIGURATION DU SERVEUR DHCP
# ============================================================================
s5 = prs.slides.add_slide(BLANK)
set_bg(s5)
add_header(s5, "4. Configuration du serveur DHCP", "IP statique Netplan, installation d'isc-dhcp-server et Snapshot", 5)

add_card(s5, Inches(0.6), Inches(1.45), Inches(5.35), Inches(5.3), "Étapes clés sur DHCP-Server", WHITE, BORDER, DARK_BLUE)
add_bullets(s5, Inches(0.82), Inches(2.05), Inches(4.95), Inches(4.5), [
    ("1. IP statique Netplan :", "enp0s8 fixée à 192.168.100.1/24 (sudo netplan apply)."),
    ("2. Installation :", "sudo apt install -y isc-dhcp-server."),
    ("3. Interface d'écoute :", "INTERFACESv4=\"enp0s8\" dans /etc/default/isc-dhcp-server."),
    ("4. Plage DHCP (/etc/dhcp/dhcpd.conf) :", "sous-réseau 192.168.100.0/24, range .50 → .100, passerelle .1, DNS 8.8.8.8, bail 600 s."),
    ("5. Démarrage & Snapshot :", "service active (running) + snapshot VirtualBox Config_DHCP_OK."),
], font_size=14.5, space_after=10)

# Real screenshot
add_card(s5, Inches(6.2), Inches(1.45), Inches(6.55), Inches(5.3), "Capture réelle : /etc/dhcp/dhcpd.conf", WHITE, BORDER, GREEN)
s5.shapes.add_picture(str(SHOTS / "02_dhcpd_conf.png"), Inches(6.4), Inches(2.05), width=Inches(6.15))


# ============================================================================
# SLIDE 6 : CYCLE DORA & PREUVES SERVEUR
# ============================================================================
s6 = prs.slides.add_slide(BLANK)
set_bg(s6)
add_header(s6, "5. Attribution automatique : cycle DORA & baux actifs", "Preuves temps réel côté DHCP-Server (journalctl et dhcpd.leases)", 6)

# 4 DORA pills
steps = [
    ("1. DISCOVER", "Client cherche un serveur\n(Broadcast)", DARK_BLUE),
    ("2. OFFER", "Serveur propose\n192.168.100.50", GREEN),
    ("3. REQUEST", "Client accepte\nl'offre proposée", DARK_BLUE),
    ("4. ACK", "Serveur valide le bail\n(600 s + passerelle + DNS)", GREEN),
]
for idx, (st_title, st_desc, col) in enumerate(steps):
    x = Inches(0.6 + idx * 3.08)
    pill = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.4), Inches(2.88), Inches(1.15))
    pill.adjustments[0] = 0.08
    pill.fill.solid()
    pill.fill.fore_color.rgb = col
    pill.line.fill.background()
    tf = pill.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = st_title
    p.font.name = "Calibri"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = st_desc
    p2.font.name = "Calibri"
    p2.font.size = Pt(12)
    p2.font.color.rgb = RGBColor(235, 245, 240)

# Two real screenshots side by side
add_card(s6, Inches(0.6), Inches(2.75), Inches(5.9), Inches(4.05), "Journaux DORA (journalctl)", WHITE, BORDER, DARK_BLUE)
s6.shapes.add_picture(str(SHOTS / "04_dhcp_dora_logs.png"), Inches(0.8), Inches(3.28), width=Inches(5.5))

add_card(s6, Inches(6.8), Inches(2.75), Inches(5.9), Inches(4.05), "Table des baux (/var/lib/dhcp/dhcpd.leases)", WHITE, BORDER, GREEN)
s6.shapes.add_picture(str(SHOTS / "05_dhcp_leases.png"), Inches(7.0), Inches(3.28), width=Inches(5.5))


# ============================================================================
# SLIDE 7 : VALIDATION COTE CLIENT
# ============================================================================
s7 = prs.slides.add_slide(BLANK)
set_bg(s7)
add_header(s7, "6. Validation côté client (DHCP-Client)", "Vérification de l'IP dynamique, du routage et de la connectivité", 7)

add_card(s7, Inches(0.6), Inches(1.45), Inches(4.65), Inches(5.3), "Résultats vérifiés", WHITE, BORDER, GREEN)
add_bullets(s7, Inches(0.82), Inches(2.05), Inches(4.25), Inches(4.5), [
    ("ip address show enp0s3 :", "adresse 192.168.100.50/24 reçue avec la mention dynamic."),
    ("ip route :", "passerelle par défaut 192.168.100.1 apprise automatiquement (proto dhcp)."),
    ("ping -c 4 192.168.100.1 :", "4 paquets transmis, 4 reçus, 0 % de perte (latence ≈ 2,1 ms)."),
    ("Conclusion test :", "attribution automatique 100 % fonctionnelle."),
], font_size=15, space_after=12)

add_card(s7, Inches(5.5), Inches(1.45), Inches(7.25), Inches(5.3), "Capture réelle : console DHCP-Client", WHITE, BORDER, DARK_BLUE)
s7.shapes.add_picture(str(SHOTS / "06_client_ip_and_ping.png"), Inches(5.7), Inches(2.05), width=Inches(6.85))


# ============================================================================
# SLIDE 8 : ANALYSE, PERSPECTIVES & CONCLUSION
# ============================================================================
s8 = prs.slides.add_slide(BLANK)
set_bg(s8)
add_header(s8, "7. Analyse, limites et conclusion", "Bilan du projet et ouverture vers la production", 8)

add_card(s8, Inches(0.6), Inches(1.45), Inches(5.9), Inches(3.85), "Apports de la virtualisation", WHITE, GREEN, GREEN)
add_bullets(s8, Inches(0.85), Inches(2.05), Inches(5.4), Inches(3.1), [
    ("Consolidation :", "un seul hôte remplace plusieurs équipements physiques."),
    ("Isolation :", "tests DHCP sans aucun risque sur le réseau réel."),
    ("Agilité :", "snapshots (Config_DHCP_OK), clonage rapide de clients et export OVA/OVF."),
    ("Maîtrise complète :", "service isc-dhcp-server validé de bout en bout."),
], font_size=15, space_after=10)

add_card(s8, Inches(6.8), Inches(1.45), Inches(5.9), Inches(3.85), "Évolutions en production (entreprise)", WHITE, DARK_BLUE, DARK_BLUE)
add_bullets(s8, Inches(7.05), Inches(2.05), Inches(5.4), Inches(3.1), [
    ("Hyperviseur Type 1 :", "déploiement sur VMware ESXi ou Proxmox VE (bare-metal)."),
    ("Haute disponibilité :", "redondance avec 2 serveurs DHCP en mode Failover."),
    ("Réservations MAC :", "adresses IP fixes attribuées aux serveurs critiques."),
    ("Sécurité réseau :", "activation du DHCP Snooping sur les commutateurs."),
], font_size=15, space_after=10)

# Closing banner
end_box = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.55), Inches(12.1), Inches(1.2))
end_box.adjustments[0] = 0.08
end_box.fill.solid()
end_box.fill.fore_color.rgb = DARK_BLUE
end_box.line.fill.background()
tfe = end_box.text_frame
tfe.word_wrap = True
tfe.vertical_anchor = MSO_ANCHOR.MIDDLE
pe = tfe.paragraphs[0]
pe.alignment = PP_ALIGN.CENTER
pe.text = "Merci pour votre attention !"
pe.font.name = "Calibri"
pe.font.size = Pt(26)
pe.font.bold = True
pe.font.color.rgb = WHITE

prs.save(str(OUT_PPTX))
print(f"SAVED: {OUT_PPTX}")
