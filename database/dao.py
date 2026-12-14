from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    @staticmethod
    def get_rotte_fino_ad_anno(anno):
        cnx = DBConnect.get_connection()
        result = []
        cursor = cnx.cursor(dictionary=True)
        query = f"SELECT * FROM rotta WHERE anno <= %s"
        cursor.execute(query, (anno,))

        for row in cursor:
            result.append(Rotta(**row))

        cnx.close()
        cursor.close()
        return result

    @staticmethod
    def get_magazzini_fino_ad_anno(anno):
        cnx = DBConnect.get_connection()
        result = []
        cursor = cnx.cursor(dictionary=True)
        query = f"SELECT DISTINCT m.*  FROM magazzino m,rotta r  WHERE (m.id=r.id_magazzino1 OR m.id=r.id_magazzino2) AND r.anno <= %s "
        cursor.execute(query, (anno,))
        for row in cursor:
            result.append(Magazzino(**row))

        cnx.close()
        cursor.close()
        return result
