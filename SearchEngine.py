from collections import Counter

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from TextUtils import nettoyer_texte


class SearchEngine:
    def __init__(self, corpus):
        self.documents = list(corpus.id2doc.items())
        compteurs = [Counter(nettoyer_texte(doc.text).split())
                     for _, doc in self.documents]
        mots = sorted({mot for compteur in compteurs for mot in compteur})
        self.vocab = {mot: {"id": i} for i, mot in enumerate(mots)}

        lignes, colonnes, valeurs = [], [], []
        for i, compteur in enumerate(compteurs):
            for mot, nombre in compteur.items():
                lignes.append(i)
                colonnes.append(self.vocab[mot]["id"])
                valeurs.append(nombre)

        self.mat_TF = csr_matrix((valeurs, (lignes, colonnes)),
                                 shape=(len(compteurs), len(mots)), dtype=int)
        tf = np.asarray(self.mat_TF.sum(axis=0)).ravel()
        df = self.mat_TF.getnnz(axis=0)
        for mot, info in self.vocab.items():
            i = info["id"]
            info["TF"] = int(tf[i])
            info["DF"] = int(df[i])

        # IDF lissé : un mot présent partout conserve un poids de 1.
        self.idf = 1 + np.log((len(compteurs) + 1) / (df + 1))
        self.mat_TFxIDF = self.mat_TF.multiply(self.idf).tocsr()
        self.normes = np.sqrt(self.mat_TFxIDF.power(2).sum(axis=1)).A1

    def search(self, mots_cles, n=5):
        colonnes = ["id", "titre", "auteur", "date", "url", "score"]
        requete = np.zeros(len(self.vocab))
        for mot, nombre in Counter(nettoyer_texte(mots_cles).split()).items():
            if mot in self.vocab:
                requete[self.vocab[mot]["id"]] = nombre
        requete *= self.idf
        norme = np.linalg.norm(requete)
        if norme == 0 or n <= 0:
            return pd.DataFrame(columns=colonnes)

        # Similarité cosinus entre la requête et chaque document.
        produits = self.mat_TFxIDF @ requete
        denominateurs = self.normes * norme
        scores = np.divide(produits, denominateurs,
                           out=np.zeros_like(produits), where=denominateurs != 0)
        scores = np.clip(scores, 0, 1)
        indices = np.argsort(-scores, kind="stable")
        resultats = []
        for i in indices[:n]:
            if scores[i] <= 0:
                break
            doc_id, doc = self.documents[i]
            resultats.append([doc_id, doc.title, doc.author, doc.date,
                              doc.url, float(scores[i])])
        return pd.DataFrame(resultats, columns=colonnes)
