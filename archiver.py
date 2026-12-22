#!/usr/bin/env python3
"""
Supprime de vinted.md les articles vendus (et déjà retirés des autres sites), ainsi que leurs photos.
  python3 archiver.py               -> affiche seulement la liste
  python3 archiver.py --appliquer   -> supprime, après confirmation
  python3 archiver.py --surveiller  -> vérifie chaque minute et supprime SANS confirmation
"""

import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

API_URL = "https://script.google.com/macros/s/AKfycbwZaXaZo5s_Z4XvXXQyZCsAwxld_rjLw-XwSD7TD2jhtLGQMvtbZ0N-GDseihfrKJA/exec"  # la même URL /exec que dans index.html
MD = Path("vinted.md")


def lire_statuts():
    req = urllib.request.Request(API_URL, data=json.dumps({"action": "get"}).encode())
    with urllib.request.urlopen(req, timeout=30) as rep:
        data = json.load(rep)
    if "statuts" not in data:
        raise RuntimeError(data.get("erreur"))
    return data["statuts"]


def termine(s):
    """Vendu, et plus aucune annonce à supprimer ailleurs."""
    if not s.get("vendu"):
        return False
    sites = [("Vinted", s.get("vinted")), ("Le Bon Coin", s.get("lbc"))]
    return not any(coche and nom != s["vendu"] for nom, coche in sites)


def photos_de(section):
    return set(re.findall(r'<img\s+[^>]*src="([^"]+)"', section))


def traiter(auto=False):
    if not API_URL:
        sys.exit("Renseigne API_URL en haut du script.")
    statuts = lire_statuts()
    parts = re.split(
        r"(?=^##\s+\d+\.)", MD.read_text(encoding="utf-8"), flags=re.MULTILINE
    )
    gardees, vendues = [parts[0]], []
    for sec in parts[1:]:
        num = re.match(r"##\s+(\d+)\.", sec).group(1)
        (vendues if termine(statuts.get(num, {})) else gardees).append(sec)

    if not vendues:
        if not auto:
            print("Rien à supprimer.")
        return
    for sec in vendues:
        print(" -", sec.splitlines()[0].lstrip("# "))
    if not auto:
        if "--appliquer" not in sys.argv:
            print(
                f"\n{len(vendues)} article(s). Relance avec --appliquer pour les supprimer."
            )
            return
        if (
            input("\nSupprimer définitivement texte et photos ? (oui/non) ")
            .strip()
            .lower()
            != "oui"
        ):
            print("Annulé.")
            return

    MD.write_text("".join(gardees), encoding="utf-8")

    utilisees = set().union(*map(photos_de, gardees))
    dossiers = set()
    for photo in set().union(*map(photos_de, vendues)) - utilisees:
        chemin = Path(photo)
        # sécurité : uniquement des fichiers du dossier des photos
        if (
            chemin.parts[:1] == ("photos_par_annonce",)
            and ".." not in chemin.parts
            and chemin.is_file()
        ):
            chemin.unlink()
            dossiers.add(chemin.parent)
    for d in dossiers:
        if not any(d.iterdir()):
            d.rmdir()

    subprocess.run([sys.executable, "vinted.py"], check=True)


def main():
    if "--surveiller" not in sys.argv:
        traiter()
        return
    print("Surveillance en cours (Ctrl+C pour arrêter).")
    while True:
        try:
            traiter(auto=True)
        except Exception as err:  # réseau coupé, etc. : on réessaie au tour suivant
            print("Erreur :", err)
        time.sleep(60)


if __name__ == "__main__":
    main()
