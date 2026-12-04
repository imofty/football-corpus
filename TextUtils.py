import re
from html import unescape


def supprimer_balises(texte):
    return re.sub(r"<[^>]*>", " ", texte)


def nettoyer_texte(texte):
    texte = supprimer_balises(unescape(texte)).lower()
    texte = re.sub(r"[\W\d_]+", " ", texte)
    return texte.strip()
