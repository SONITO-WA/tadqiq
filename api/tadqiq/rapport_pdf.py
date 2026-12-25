"""Mise en page du rapport : les références dans la marge, et des liens qui remontent jusqu'à la preuve."""

import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer

ENCRE = colors.HexColor("#15211B")
ROUGE = colors.HexColor("#B9301C")
LIGNE = colors.HexColor("#CBD8D0")
MARGE = 22 * mm

NIVEAUX = {"FAIBLE": "faible", "MOYEN": "moyen", "ELEVE": "élevé", "CRITIQUE": "critique"}

TEXTE = ParagraphStyle("texte", fontName="Helvetica", fontSize=9.5, leading=13, textColor=ENCRE,
                       leftIndent=MARGE, spaceAfter=3, bulletFontName="Courier", bulletFontSize=8.5)
TITRE = ParagraphStyle("titre", parent=TEXTE, fontName="Helvetica-Bold", fontSize=18, leading=22, spaceAfter=8)
SECTION = ParagraphStyle("section", parent=TEXTE, fontName="Helvetica-Bold", fontSize=12, leading=16,
                         spaceBefore=14, spaceAfter=6)
CONSTAT = ParagraphStyle("constat", parent=SECTION, bulletFontSize=10, bulletColor=ROUGE, fontSize=11)


def _p(texte: str, style: ParagraphStyle = TEXTE, marge: str | None = None) -> Paragraph:
    return Paragraph(texte, style, bulletText=marge)


def _lien(reference: str) -> str:
    return f'<a href="#{reference}" color="#1D5B43"><u>{reference}</u></a>'


def _date(iso: str) -> str:
    return "/".join(reversed(iso[:10].split("-")))


def _ancre(reference: str) -> str:
    return f'<a name="{reference}"/>'


def _champ(libelle: str, valeur: str) -> Paragraph:
    contenu = escape(valeur).replace("\n", "<br/>")
    return _p(f"<b>{libelle}.</b> {contenu}")


def _recommandation(recommandation: dict, constat_reference: str) -> Paragraph:
    return _p(
        f"{_ancre(recommandation['reference'])}<b>Recommandation.</b> {escape(recommandation['texte'])}<br/>"
        f"Constat {_lien(constat_reference)} · Responsable : {escape(recommandation['responsable'])} · "
        f"Échéance : {_date(recommandation['echeance'])}",
        marge=recommandation["reference"],
    )


def _constat(constat: dict) -> list:
    preuves = ", ".join(_lien(p["reference"]) for p in constat["preuves"])
    entete = _p(f"{_ancre(constat['reference'])}{escape(constat['titre'])}", CONSTAT, constat["reference"])
    cotation = _p(
        f"Risque <b>{NIVEAUX[constat['niveau']]}</b> (probabilité {constat['probabilite']} × "
        f"impact {constat['impact']} = {constat['score']}) · Contrôle {_lien(constat['controle_reference'])} · "
        f"Preuves : {preuves}"
    )
    return [
        KeepTogether([entete, cotation]),
        _champ("Fait", constat["fait"]),
        _champ("Critère", constat["critere"]),
        _champ("Cause", constat["cause"]),
        _champ("Risque", constat["risque"]),
        *[_recommandation(r, constat["reference"]) for r in constat["recommandations"]],
    ]


def _pied(fictif: bool, mission: str):
    def dessiner(toile, document) -> None:
        toile.saveState()
        toile.setStrokeColor(LIGNE)
        toile.line(18 * mm + MARGE - 4 * mm, 16 * mm, 18 * mm + MARGE - 4 * mm, A4[1] - 16 * mm)
        toile.setFont("Helvetica", 7.5)
        toile.setFillColor(ENCRE)
        mention = " · Données fictives" if fictif else ""
        toile.drawString(18 * mm, 10 * mm, f"Rapport d'audit {mission}{mention}")
        toile.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {document.page}")
        toile.restoreState()

    return dessiner


def produire(rapport: dict) -> bytes:
    """`rapport` : mission, constats validés (avec preuves et recommandations), contrôles et preuves cités."""
    mission = rapport["mission"]
    histoire = [
        _p(escape(mission["intitule"]), TITRE, mission["reference"]),
        _p(f"Du {_date(mission['date_debut'])} au {_date(mission['date_fin'])}"),
        _champ("Périmètre", mission["perimetre"]),
        _champ("Équipe", ", ".join(m["nom"] for m in mission["equipe"])),
    ]
    if mission["donnees_fictives"]:
        histoire.append(_p("<b>Données fictives.</b> Ce rapport sert à une démonstration.", TEXTE))

    histoire.append(_p("Synthèse", SECTION))
    for constat in rapport["constats"]:
        histoire.append(
            _p(f"{escape(constat['titre'])} — risque {NIVEAUX[constat['niveau']]}", TEXTE, constat["reference"])
        )

    histoire.append(_p("Constats et recommandations", SECTION))
    for constat in rapport["constats"]:
        histoire.extend(_constat(constat))
        histoire.append(Spacer(1, 4 * mm))

    histoire += [PageBreak(), _p("Contrôles cités", SECTION)]
    for controle in rapport["controles"]:
        histoire.append(
            _p(
                f"{_ancre(controle['reference'])}<b>{escape(controle['intitule'])}.</b> "
                f"{escape(controle['critere_attendu'])}",
                marge=controle["reference"],
            )
        )
    histoire.append(_p("Preuves citées", SECTION))
    for preuve in rapport["preuves"]:
        histoire.append(
            _p(
                f"{_ancre(preuve['reference'])}{escape(preuve['nom_fichier'])} · déposée par "
                f"{escape(preuve['deposee_par'])} le {_date(preuve['deposee_le'])}<br/>"
                f'<font name="Courier" size="7.5">SHA-256 {preuve["sha256"]}</font>',
                marge=preuve["reference"],
            )
        )

    tampon = io.BytesIO()
    document = SimpleDocTemplate(
        tampon, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=20 * mm,
        title=f"Rapport d'audit {mission['reference']}", author="Tadqiq",
    )
    pied = _pied(mission["donnees_fictives"], mission["reference"])
    document.build(histoire, onFirstPage=pied, onLaterPages=pied)
    return tampon.getvalue()
