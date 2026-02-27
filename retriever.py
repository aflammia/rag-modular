# retriever.py
from rank_bm25 import BM25Okapi
import re

class BM25Retriever:
    def __init__(self, corpus_dict):
        self.corpus = corpus_dict
        # Guardamos las keys (IDs) en una lista para poder mapear los resultados luego
        self.doc_ids = list(corpus_dict.keys())
        # Guardamos los textos
        self.doc_texts = list(corpus_dict.values())
        
        # Tokenización del corpus
        tokenized_corpus = [self._tokenize(doc) for doc in self.doc_texts]
        
        # Crear índice
        self.bm25 = BM25Okapi(tokenized_corpus)

    def _tokenize(self, text):
        """Función auxiliar para limpiar y separar texto en palabras."""
        return re.findall(r'\w+', text.lower())

    def search(self, query, top_k=3):
        """
        Busca los documentos más relevantes para una query.
        Retorna: Un diccionario {doc_id: doc_text}
        """
        tokenized_query = self._tokenize(query)
        
        # rank_bm25 retorna los textos ordenados por relevancia
        # Pedimos top_k + un margen por si hay duplicados (aunque aquí no debería)
        top_docs_text = self.bm25.get_top_n(tokenized_query, self.doc_texts, n=top_k)
        
        results = {}
        # Mapeo inverso para recuperar el ID (doc_id) basado en el texto
        # Nota: En producción esto se optimiza, pero para 50 docs funciona perfecto.
        for text in top_docs_text:
            try:
                # Buscamos el índice del texto en nuestra lista original
                idx = self.doc_texts.index(text)
                doc_id = self.doc_ids[idx]
                results[doc_id] = text
            except ValueError:
                continue
                
        return results