#!/usr/bin/env python3
"""
Génère annonces.json à partir de vinted.md pour la mini-page index.html.
Extrait : id, num, title, price, price_numeric, size, condition, brand, hashtags, description, images.
"""

import json
import re
from pathlib import Path

INPUT_FILE = Path("vinted.md")
OUTPUT_JSON = Path("annonces.json")

KNOWN_BRANDS = [
    "H&M Home",
    "H&M",
    "Primark",
    "Zara Kids",
    "Zara",
    "Gémo",
    "Orchestra",
    "Tape à l'oeil",
    "TAO",
    "Okaïdi",
    "In Extenso",
    "Kipsta",
    "Quechua",
    "Starever",
    "Olaian",
    "Kiprun",
    "Decathlon",
    "Décathlon",
    "Cache-Cache",
    "Camaïeu",
    "Un Jour Ailleurs",
    "SuperDry",
    "CoolCat",
    "Mosquitos",
    "Chipie",
    "Bout'chou",
    "Oxybul",
    "Djeco",
    "Clementoni",
    "Nathan",
    "Play-Doh",
    "King",
    "Disney",
    "Marvel",
    "Pokémon",
    "Sonic The Hedgehog",
    "Jaym",
    "Curver",
    "FDJ",
    "générique",
]


def extract_brand(description: str, title: str) -> str:
    m = re.search(
        r"(?:^|\n)[^\n]*?\bMarque\s*(?:de la coque)?\s*:\s*([^\n]+)",
        description,
        flags=re.IGNORECASE,
    )
    if m:
        val = re.sub(r"\s+", " ", m.group(1).strip()).strip(" -•·")
        if val:
            return val

    m2 = re.search(r"(?:^|\n)[^\n]*?\bMarque\s+([A-ZÉÈÊË][\w&' .-]+)", description)
    if m2:
        return m2.group(1).strip()

    for b in KNOWN_BRANDS:
        if re.search(rf"\b{re.escape(b)}\b", title, flags=re.IGNORECASE):
            return b

    return ""


def extract_hashtags(sec: str):
    hashtags = []
    for ht in re.findall(r"#[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]+", sec):
        if ht not in hashtags:
            hashtags.append(ht)

    m_ht = re.search(r"\*\*Hashtags?\s*:\*\*\s*(.+)", sec, flags=re.IGNORECASE)
    if m_ht:
        for t in re.split(r"[\s,;]+", m_ht.group(1).strip()):
            t = t.strip()
            if not t:
                continue
            if not t.startswith("#"):
                t = "#" + t
            if t not in hashtags:
                hashtags.append(t)

    return hashtags


def parse_annonces(md_text: str):
    parts = re.split(r"(?=^##\s+\d+\.)", md_text, flags=re.MULTILINE)
    annonces = []

    for sec in parts[1:]:
        sec = re.sub(
            r'(<div\s+style="page-break-after:\s*always;"></div>\s*)+$', "", sec.strip()
        )

        m_head = re.match(r"^##\s+(\d+)\.\s+(.+)$", sec, flags=re.MULTILINE)
        if not m_head:
            continue

        num = m_head.group(1)
        head_title = m_head.group(2).strip()

        images = re.findall(r'<img\s+[^>]*src="([^"]+)"[^>]*>', sec)

        m_price = re.search(r"\*\*Prix de vente\s*:\*\*\s*(.+)", sec)
        m_size = re.search(r"\*\*Taille\s*:\*\*\s*(.+)", sec)
        m_cond = re.search(r"\*\*Condition\s*:\*\*\s*(.+)", sec)
        m_brand = re.search(r"\*\*Marque\s*:\*\*\s*(.+)", sec)

        price = m_price.group(1).strip() if m_price else ""
        size = m_size.group(1).strip() if m_size else "non précisée"
        condition = m_cond.group(1).strip() if m_cond else ""

        m_title_block = re.search(
            r"\*\*Titre\*\*\s*```text\s*(.*?)\s*```", sec, flags=re.DOTALL
        )
        title_text = m_title_block.group(1).strip() if m_title_block else head_title

        m_desc_block = re.search(
            r"\*\*Annonce\*\*\s*```text\s*(.*?)\s*```", sec, flags=re.DOTALL
        )
        description = m_desc_block.group(1).strip() if m_desc_block else ""

        brand = (
            m_brand.group(1).strip()
            if m_brand
            else extract_brand(description, title_text)
        )
        hashtags = extract_hashtags(sec)

        annonces.append(
            {
                "id": int(num),
                "num": num,
                "title": title_text,
                "price": price,
                "price_numeric": price.replace(" €", "").strip(),
                "size": size,
                "condition": condition,
                "brand": brand,
                "hashtags": hashtags,
                "description": description,
                "images": images,
            }
        )

    return annonces


def main():
    if not INPUT_FILE.exists():
        print(f"Erreur : fichier '{INPUT_FILE}' introuvable dans le dossier courant.")
        return

    raw = INPUT_FILE.read_text(encoding="utf-8")
    annonces = parse_annonces(raw)
    OUTPUT_JSON.write_text(
        json.dumps(annonces, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Terminé : {len(annonces)} annonces exportées vers {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
