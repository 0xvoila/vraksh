import re
import spacy

nlp = spacy.load("en_core_web_trf")

class DocumentToSpacyPlugin:
    
    def spacy_doc(self, document):
        return nlp(document)
        
    

    def get_token_by_id(self, doc, token_id):
        for token in doc:
            if token.i == token_id:
                return token
        return None
        