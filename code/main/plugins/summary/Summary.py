import os 
import sys

import dateparser
import pendulum 
from plugins.entry.DocumentToSpacyPlugin import DocumentToSpacyPlugin
from plugins.mitti.MittiPlugin import MittiPlugin
from jinja2 import Template
from pathlib import Path

from tinydb import TinyDB, where
db = TinyDB('summary_plugin_db.json')
db.truncate()

class SummaryPlugin():

    TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"
    
    def __init__(self):
        self.mitti = MittiPlugin()
        self.entry = DocumentToSpacyPlugin()
        

    def simple_summary(self, document):
        document = self.entry.spacy_doc(document)
        self.mitti.index(document)
        template_path = self.TEMPLATE_DIR / "simple_summary_template.jinja2"
        with open(template_path) as f:
            template = Template(f.read())

        actions = [self.entry.get_token_by_id(document, action["spacy_token_id"]) for action in self.mitti.get_all_actions()]

        ## aggregate actions by doer
        actions_by_doer = {}
        for action in actions:
            doer_spacy_token_id = self.mitti.who_action(action)

            if doer_spacy_token_id:
                doer_spacy_token = self.entry.get_token_by_id(document, doer_spacy_token_id)
                if doer_spacy_token.text not in actions_by_doer:
                    actions_by_doer[doer_spacy_token.text] = []
                actions_by_doer[doer_spacy_token.text].append(action.text)


        ## Find most active doer
        most_active_doer = None
        max_actions = 0
        for doer, actions_list in actions_by_doer.items():
            if len(actions_list) > max_actions:
                max_actions = len(actions_list)
                most_active_doer = doer

        ## Find most repetitve action by different doers
        action_counts = {}
        for doer, actions_list in actions_by_doer.items():
            for action in actions_list:
                if action not in action_counts:
                    action_counts[action] = set()
                action_counts[action].add(doer)

        most_repetitive_action = None
        max_doers = 0
        for action, doers in action_counts.items():
            if len(doers) > max_doers:
                max_doers = len(doers)
                most_repetitive_action = action

        return template.render(document=document, actions_by_doer=actions_by_doer, most_active_doer=most_active_doer, most_repetitive_action=most_repetitive_action)
        



