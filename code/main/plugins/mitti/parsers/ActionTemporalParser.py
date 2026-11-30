from anyio import Path
import dateparser
import pendulum
from plugins.mitti.beans.ActionTime import ActionTime
from plugins.mitti.beans.Action import Action
import logging, json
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

# VR-3434
class ActionTemporalParser():

    def set_verbosity(self, level = 0):
        self.verbose_level = level 
        logging.info(json.dumps({"event": f"Verbosity set to level {self.verbose_level}"})) if self.verbose_level > 0 else None


    def get_action_time(self, token_verb: Action):

        temp_result = []
        self.result = ""

        ## Parse the verb's children to extract day and time information
        for child in token_verb.get_spacy_token().children:

            if child.dep_.casefold() == "npadvmod":
                logging.info(json.dumps({"event": f"Extract", "token": f"{child.text}", "type" : "action_time"})) if self.verbose_level > 0 else None
                temp_result.append("".join(tok.text_with_ws for tok in child.subtree).strip())

            if child.dep_.casefold() == "prep" and child.text.casefold() in {"at", "around", "on"}:                
                logging.info(json.dumps({"event": f"Extract", "token": f"{child.text}", "type" : "action_time"})) if self.verbose_level > 0 else None
                temp_result.append("".join(tok.text_with_ws for tok in child.subtree).strip())

        self.result = " ".join(temp_result)
        logging.info(json.dumps({"event": f"Extract", "token": f"{self.result}", "type" : "action_time"})) if self.verbose_level > 0 else None
        action_time = ActionTime()
        action_time.set_action_time(self.result)
        return action_time
    

    def print(self):
        print(self.result)
    


### Testing 

# scene = nlp("Tomorrow , I eat fruits at 12:00 AM")

# action_parser = ActionParser()
# action_eat = action_parser.get_action_by_text(scene, "eat")

# action_time_parser = ActionTemporalParser()
# action_time_parser.get_action_time(action_eat)
# action_time_parser.print()
# action_time_parser.graph(scene)
