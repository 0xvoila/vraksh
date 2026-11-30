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
import logging
import json 

from tinydb import TinyDB, where
db = TinyDB('mitti_plugin_db.json')
db.truncate()

SCRIPT_DIR = Path(__file__).resolve().parent
LOG_FILE = SCRIPT_DIR / "app.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    force=True,
    format="%(message)s",
    encoding="utf-8",
)

class MittiPlugin:

    # Initialize the Mitti entity parser with a document
    def __init__(self):
        self.verbose_level = 0
        self.type = "processor"

    def set_verbosity(self, level = 0):
        self.verbose_level = level 
        logging.info(json.dumps({"event": f"Verbosity set to level {self.verbose_level}"})) if self.verbose_level > 0 else None

    def truncate(self):
        db.truncate()
        logging.info(json.dumps({"event": "Database truncated."})) if self.verbose_level > 0 else None

    def index(self, spacy_doc):

        for i, sentence in enumerate(spacy_doc.sents):
            action_parser = ActionParser()
            action_parser.set_verbosity(self.verbose_level - 1 )
            action_list = action_parser.get_action_list(sentence)
            for action in action_list:
                action_doer_parser = ActionDoerParser()
                action_doer_parser.set_verbosity(self.verbose_level - 1)
                doer = action_doer_parser.get_action_doer(action)

                action_receiver_parser = ActionReceiverParser()
                action_receiver_parser.set_verbosity(self.verbose_level - 1)
                receiver = action_receiver_parser.get_action_receiver(action)
                
                action_temporal_parser = ActionTemporalParser()
                action_temporal_parser.set_verbosity(self.verbose_level - 1)
                time = action_temporal_parser.get_action_time(action)
                

                if self.verbose_level > 0:
                    logging.info(json.dumps({"event": "Index", "entity" : "action" , "data": action.to_dict()}))
                    logging.info(json.dumps({"event": "Index", "entity" : "doer" , "data": doer.to_dict() if doer else None}))
                    logging.info(json.dumps({"event": "Index", "entity" : "receiver" , "data": receiver.to_dict() if receiver else None}))
                    logging.info(json.dumps({"event": "Index", "entity" : "time" , "data": time.to_dict() if time else None}))


                db.insert({
                    'sentence_index': i,
                    'action': action.to_dict() if action else None,
                    'doer': doer.to_dict() if doer else None,
                    'receiver': receiver.to_dict() if receiver else None,
                    'time': time.to_dict() if time else None
                })

    

    def who_action(self, action):
        
        logging.info(json.dumps({"event": "Searching", "search" : "doer" ,  "action_spacy_token_id": action.i, "action": action.text})) if self.verbose_level > 0 else None
        matches = db.search(where('action').spacy_token_id == action.i)
        
        logging.info(json.dumps({"event": "Match", "search" : "doer" , "action_spacy_token_id": action.i, "action": action.text, "matches": matches})) if self.verbose_level > 0 else None
        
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
        logging.info(json.dumps({"event": "Searching", "search" : "receiver" , "action_spacy_token_id": action.i, "action_text": action.text, "doer_spacy_token_id": doer.i, "doer_text" : doer.text})) if self.verbose_level > 0 else None
        
        matches = db.search((where('doer').spacy_token_id == doer.i) & (where('action').spacy_token_id == action.i))
        
        logging.info(json.dumps({"event": "Match", "search" : "receiver" , "action_spacy_token_id": action.i, "action_text": action.text, "doer_spacy_token_id": doer.i, "doer_text" : doer.text, "matches": matches})) if self.verbose_level > 0 else None

        for match in matches:
            receiver = match['receiver']
            if receiver and 'spacy_token_id' in receiver:
                return receiver['spacy_token_id']

        return None

    def when_action(self, action, doer):
        logging.info(json.dumps({"event": "Searching", "search" : "time" , "action_spacy_token_id": action.i, "action_text": action.text, "doer_spacy_token_id": doer.i , "doer_text": doer.text})) if self.verbose_level > 0 else None
        
        matches = db.search((where('doer').spacy_token_id == doer.i) & (where('action').spacy_token_id == action.i))
        
        logging.info(json.dumps({"event": "Match", "search" : "time" , "action_spacy_token_id": action.i, "action_text": action.text, "doer_spacy_token_id": doer.i , "doer_text": doer.text, "matches": matches})) if self.verbose_level > 0 else None

        for match in matches:
            time = match['time']["action_time"] if 'time' in match and match['time'] else None
            return time

        return None