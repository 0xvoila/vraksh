import re
import spacy

nlp = spacy.load("en_core_web_trf")

class DocumentToSpacyPlugin:
    
    def __init__(self):
        self.type = "initializer"

    def spacy_doc(self, document):
        return nlp(document)
        
    def get_token_by_id(self, spacy_doc, token_id):
        for token in spacy_doc:
            if token.i == token_id:
                return token
        return None
    
    def get_token_by_text(self, spacy_doc, text, pos=1):
        count = 1
        for token in spacy_doc:
            if token.text == text and count == pos:
                return token
            if token.text == text:
                count += 1
        return None