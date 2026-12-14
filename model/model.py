import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()
        self._id_map = {}
        self._fattori_strada = {
            "autostrada":1,
            "statale":1.5,
            "sterrata":2
        }

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()
        self._id_map.clear()
        rotte = DAO.get_rotte_fino_ad_anno(year)
        magazzini = DAO.get_magazzini_fino_ad_anno(year)

        # Aggiungo i nodi e popolo la mappa id
        self.G.add_nodes_from(magazzini)

        for m in magazzini:
            self._id_map[m.id] = m

        # Aggiungo gli archi pesati
        for r in rotte:
            m1 = self._id_map[r.id_magazzino1]
            m2 = self._id_map[r.id_magazzino2]
            peso = float(r.distanza) * self._fattori_strada[r.tipo_strada]
            self.G.add_edge(m1, m2, weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        pesi = []
        for u,v,data in self.G.edges(data=True):
            pesi.append(data["weight"])

        if len(pesi) == 0:
            return None,None

        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0

        for u,v,data in self.G.edges(data=True):
            peso = data["weight"]
            if peso < soglia:
                minori += 1
            elif peso > soglia:
                maggiori += 1

        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    def get_shortest_path(self,soglia):
        subG = nx.Graph()
        for u,v,data in self.G.edges(data=True):
            if data["weight"] > soglia:
                subG.add_edge(u, v, weight=data["weight"])

        best_path = []
        best_weight = float("inf")
        for u,(distanze,cammini) in nx.all_pairs_dijkstra(subG,weight="weight"):
            for v, path in cammini.items():
                if len(path) >= 3:
                    peso = distanze[v]
                    if peso < best_weight:
                        best_weight = peso
                        best_path = path
        return best_path

    def get_shortest_path_recursive(self,soglia):
        subG = nx.Graph()
        for u,v,data in self.G.edges(data=True):
            if data["weight"] > soglia:
                subG.add_edge(u, v, weight=data["weight"])

        self._best_path = []
        self._best_weight = float("inf")

        for nodo in subG.nodes():
            self._ricorsione([nodo], 0, subG)
        return self._best_path

    def _ricorsione(self,parziale,peso_parziale,subG):
        # Pruning: se sto già spendendo troppo, esco
        if peso_parziale >= self._best_weight:
            return

        # Caso base: abbiamo 2 archi (3 nodi) e peso migliore del minimo attuale
        if len(parziale) == 3:
            self._best_weigth = peso_parziale
            self._best_path = list(parziale)
            return

        # Passo ricorsivo: esploro i vicini dell'ultimo nodo
        ultimo = parziale[-1]
        for vicino in subG.neighbors(ultimo):
            if vicino not in parziale:
                peso_arco = subG[ultimo][vicino]["weight"]
                parziale.append(vicino)
                self._ricorsione(parziale, peso_parziale + peso_arco, subG)
                parziale.pop()
