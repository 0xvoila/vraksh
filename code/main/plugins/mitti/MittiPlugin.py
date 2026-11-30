## Mitti entity parser for actions, doers, and receivers
import os 
import spacy
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from plugins.mitti.parsers.ActionParser import ActionParser
from plugins.mitti.parsers.ActionDoerParser import ActionDoerParser
from plugins.mitti.parsers.ActionReceiverParser import ActionReceiverParser
from plugins.mitti.parsers.ActionTemporalParser import ActionTemporalParser
from plugins.mitti.beans.Action import Action
from spacy import displacy

from tinydb import TinyDB, where
db = TinyDB('mitti_plugin_db.json')
db.truncate()

class MittiPlugin:

    # Initialize the Mitti entity parser with a document
    def __init__(self):
        self.debug = False
        self.type = "processor"

    def set_debug(self, debug, level = 1):
        self.debug = debug
        self.verbose_level = level 

    def truncate(self):
        db.truncate()
        print("Database truncated.") if self.debug and self.verbose_level > 0 else None

    def index(self, spacy_doc):
    
        self.display(spacy_doc) if self.debug and self.verbose_level > 4 else None

        for i, sentence in enumerate(spacy_doc.sents):
            action_parser = ActionParser()
            action_list = action_parser.get_action_list(sentence)
            for action in action_list:
                doer = ActionDoerParser().get_action_doer(action)
                receiver = ActionReceiverParser().get_action_receiver(action)
                time = ActionTemporalParser().get_action_time(action)
                

                if self.debug and self.verbose_level > 3:
                    print("Action:", action.to_dict())
                    print("Doers:", doer.to_dict() if doer else None)
                    print("Receivers:", receiver.to_dict() if receiver else None)
                    print("Time:", time.to_dict() if time else None)


                db.insert({
                    'sentence_index': i,
                    'action': action.to_dict() if action else None,
                    'doer': doer.to_dict() if doer else None,
                    'receiver': receiver.to_dict() if receiver else None,
                    'time': time.to_dict() if time else None
                })

    

    def who_action(self, action):
        
        print("Searching for doer of action with spacy_token_id:", action.i, " and text:", action.text) if self.debug and self.verbose_level > 0 else None
        
        matches = db.search(where('action').spacy_token_id == action.i)
        
        print("Matches found:", matches) if self.debug and self.verbose_level > 2 else None
        
        for match in matches:
            doer = match['doer']
            if doer and 'spacy_token_id' in doer:
                return doer['spacy_token_id']

        return None

        # templates_dir = Path(__file__).resolve().parent / "templates"
        # env = Environment(
        #     loader=FileSystemLoader(templates_dir),
        #     undefined=StrictUndefined,
        # )
        # template = env.get_template("who_action/Simple.text")
        # return template.render(action=action)
    
    
    def whom_doer_action(self, action, doer):
        print("Searching for receiver of action with spacy_token_id:", action.i, " and text:", action.text, " for doer with spacy_token_id:", doer.i) if self.debug and self.verbose_level > 0 else None
        
        matches = db.search((where('doer').spacy_token_id == doer.i) & (where('action').spacy_token_id == action.i))
        
        print("Matches found:", matches) if self.debug and self.verbose_level > 2 else None

        for match in matches:
            receiver = match['receiver']
            if receiver and 'spacy_token_id' in receiver:
                return receiver['spacy_token_id']

        return None

    def when_action(self, action, doer):
        print("Searching for time of action with spacy_token_id:", action.i, " and text:", action.text, " for doer with spacy_token_id:", doer.i , " and text:", doer.text) if self.debug and self.verbose_level > 0 else None
        
        matches = db.search((where('doer').spacy_token_id == doer.i) & (where('action').spacy_token_id == action.i))
        
        print("Matches found:", matches) if self.debug and self.verbose_level > 2 else None

        for match in matches:
            time = match['time']["action_time"]
            return time

        return None

    

    def display(self, spacy_doc):
        displacy.serve(spacy_doc, style="dep")