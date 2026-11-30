## Mitti entity parser for actions, doers, and receivers
import os 
import spacy
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from plugins.mitti.parsers.ActionParser import ActionParser
from plugins.mitti.parsers.ActionDoerParser import ActionDoerParser
from plugins.mitti.parsers.ActionReceiverParser import ActionReceiverParser
from plugins.mitti.beans.Action import Action
from spacy import displacy

from tinydb import TinyDB, where
db = TinyDB('mitti_plugin_db.json')

class MittiPlugin:

    # Initialize the Mitti entity parser with a document
    def __init__(self):
        self.debug = False

    def set_debug(self, debug, level = 1):
        self.debug = debug
        self.verbose_level = level 

    def index(self, spacy_doc):
    
        self.display(spacy_doc) if self.debug and self.verbose_level > 4 else None

        for i, sentence in enumerate(spacy_doc.sents):
            action_parser = ActionParser()
            action_list = action_parser.get_action_list(sentence)
            for action in action_list:
                doer_list = ActionDoerParser().get_action_doer(action)
                receiver_list = ActionReceiverParser().get_action_receiver(action)
                

                if self.debug:
                    print("Action:", action.to_dict())
                    print("Doers:", [doer.to_dict() if doer else None for doer in doer_list])
                    print("Receivers:", [receiver.to_dict() if receiver else None for receiver in receiver_list])


                db.insert({
                    'sentence_index': i,
                    'action': action.to_dict() if action else None,
                    'doers': [doer.to_dict() if doer else None for doer in doer_list],
                    'receivers': [receiver.to_dict() if receiver else None for receiver in receiver_list]
                })

    

    def who_action(self, action):
        
        print("Searching for action with spacy_token_id:", action.i) if self.debug and self.verbose_level > 0 else None
        
        matches = db.search(where('action').spacy_token_id == action.i)
        
        print("Matches found:", matches) if self.debug and self.verbose_level > 0 else None
        return matches[0]['doers'][0]['spacy_token_id'] if matches else None

        # templates_dir = Path(__file__).resolve().parent / "templates"
        # env = Environment(
        #     loader=FileSystemLoader(templates_dir),
        #     undefined=StrictUndefined,
        # )
        # template = env.get_template("who_action/Simple.text")
        # return template.render(action=action)
    
    
    def who_actor(self, actor):
        pass

    def when_action(self, action):
        pass

    

    def display(self, spacy_doc):
        displacy.serve(spacy_doc, style="dep")