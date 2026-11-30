import logging
import json
from plugins.mitti.beans.Action import Action
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[2]
LOG_FILE = SCRIPT_DIR / "app.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    force=True,
    format="%(message)s",
    encoding="utf-8",
)

class ActionParser():

    def set_verbosity(self, level = 0):
        self.verbose_level = level 
        logging.info(json.dumps({"event": f"Verbosity set to level {self.verbose_level}"})) if self.verbose_level > 0 else None

    def get_action_list(self, scene):

        result = []
        for token in scene:
            if token.pos_.casefold() == "VERB".casefold():
                action = Action()
                logging.info(json.dumps({"event": f"Extract", "token": f"{token.text}", "type" : "verb"})) if self.verbose_level > 0 else None
                action.set_spacy_token(token)
                result.append(action)
        
        if not result:
            logging.warning(json.dumps({"event": f"Extract", "type" : "verb", "_message": "No verbs found"})) if self.verbose_level > 0 else None
        return result

    def get_main(self, scene):
        for token in scene:
            if token.dep_.casefold() == "ROOT".casefold():
                logging.info(json.dumps({"event": f"Extract", "token": f"{token.text}", "type" : "main"})) if self.verbose_level > 0 else None
                action = Action()
                action.set_spacy_token(token)
                return action
        
        
        logging.warning(json.dumps({"event": f"Extract", "type" : "main", "_message": "No main action found"})) if self.verbose_level > 0 else None
        return None

    def get_action_by_text(self, scene, token_text):
        for token in scene:
            if token.text.casefold() == token_text.casefold():
                logging.info(json.dumps({"event": f"Extract", "token": f"{token.text}", "type" : "action_by_text"})) if self.verbose_level > 0 else None
                action = Action()
                action.set_spacy_token(token)
                return action
        
        logging.warning(json.dumps({"event": f"Extract", "type" : "action_by_text", "_message": "No action found by text"})) if self.verbose_level > 0 else None
        return None
        


### Testing 
# action_parser = ActionParser()
# scene = action_parser.nlp("Sunday, I eat fruits and drink water at 12:00 midnight")
# action_list = action_parser.get_action_list(scene)

# assert len(action_list) == 2
# assert action_parser.get_main(scene).text == "eat"
# assert action_parser.get_action_by_text(scene, "eat").text == "eat"

# token_eat = action_parser.get_action_by_text(scene, "eat")
# assert action_parser.is_present(token_eat) == True