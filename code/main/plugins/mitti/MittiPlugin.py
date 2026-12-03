## Mitti entity parser for actions, doers, and receivers
import os 
import spacy
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from sympy import true
from plugins.mitti.parsers.ActionParser import ActionParser
from plugins.mitti.parsers.ActionDoerParser import ActionDoerParser
from plugins.mitti.parsers.ActionReceiverParser import ActionReceiverParser
from plugins.mitti.parsers.ActionTemporalParser import ActionTemporalParser
from plugins.mitti.beans.Action import Action
from spacy import displacy
import logging
import json 
import networkx as nx
import uuid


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


    def parse_verb_hierarchy(self, sentence_graph, sentence, parentNodeString, parentToken):

        # Check if verb graph is empty
        if parentToken is None:
            for token in sentence:
                if token.dep_ == "ROOT":
                    parentNodeString = f"{token.text}_{uuid.uuid4()}"
                    sentence_graph.add_node(parentNodeString, spacy_token=token, verb=token.text)
                    parentToken = token
                    break

        ### Now check if there if there is any advcl available
        advcl_list = [child for child in parentToken.children if child.dep_ == "advcl"]


        for child in advcl_list:
            childNodeString = f"{child.text}_{uuid.uuid4()}"
            sentence_graph.add_node(childNodeString, spacy_token=child, verb=child.text)
            sentence_graph.add_edge(parentNodeString, childNodeString)
            self.parse_verb_hierarchy(sentence_graph, child.subtree, childNodeString, child)


    def extract_clause_from_sentences(self, sentence_graph):
        for uuid, data in sentence_graph.nodes(data=True):
            spacy_token = data["spacy_token"]
            
            # Get all advcl child tokens
            advcl_children = [child for child in spacy_token.children if child.dep_ == "advcl"]
            
            # Exclude advcl tokens and their subtrees
            clause = " ".join(token.text for token in spacy_token.subtree 
                             if token not in advcl_children and token.head not in advcl_children)
            sentence_graph.nodes[uuid]["clause"] = clause


    def extract_info_from_clauses(self, sentence_graph):

        for uuid, data in sentence_graph.nodes(data=True):
            spacy_token = data["spacy_token"]
            action_doer_parser = ActionDoerParser()
            action_doer_parser.set_verbosity(self.verbose_level - 1)
            doer = action_doer_parser.get_action_doer(spacy_token)
            sentence_graph.nodes[uuid]["doer"] = doer

            action_receiver_parser = ActionReceiverParser()
            action_receiver_parser.set_verbosity(self.verbose_level - 1)
            receiver = action_receiver_parser.get_action_receiver(spacy_token)
            sentence_graph.nodes[uuid]["receiver"] = receiver

            action_temporal_parser = ActionTemporalParser()
            action_temporal_parser.set_verbosity(self.verbose_level - 1)
            temporal = action_temporal_parser.get_action_time(spacy_token)
            sentence_graph.nodes[uuid]["temporal"] = temporal

        
        


    def index(self, spacy_doc):

        parsed_converstation_list = []
        for i, sentence in enumerate(spacy_doc.sents):

            sentence_graph = nx.DiGraph()
            self.parse_verb_hierarchy(sentence_graph, sentence, None, None)
            self.extract_clause_from_sentences(sentence_graph)
            self.extract_info_from_clauses(sentence_graph)
            parsed_converstation_list.append(sentence_graph)

            ## Now print all graphs 

            for graph in parsed_converstation_list:
                self.print_ascii_graph(graph)
                    


            ## Now for each clause, identify
            ## 1. Doer
            ## 2. Time 
            ## 3. action 
            ## 4. Receiver 
            ## 5. Location


            # ## First identify the main verb of this sentence 
            # action_parser = ActionParser()
            # main_clause_verb = action_parser.get_main(sentence).get_spacy_token

            # ## Now check if this main_verb has any advcl clauses
            # sub_clause_verb_list = [child for child in main_clause_verb.children if child.dep_ == "advcl"]
            # sub_clause_verb = None
            # if sub_clause_verb_list:
            #     sub_clause_verb = sub_clause_verb_list[0]

            
            # action_parser = ActionParser()
            # action_parser.set_verbosity(self.verbose_level - 1 )
            # action_list = action_parser.get_action_list(sentence)
            # for action in action_list:
            #     action_doer_parser = ActionDoerParser()
            #     action_doer_parser.set_verbosity(self.verbose_level - 1)
            #     doer = action_doer_parser.get_action_doer(action)

            #     action_receiver_parser = ActionReceiverParser()
            #     action_receiver_parser.set_verbosity(self.verbose_level - 1)
            #     receiver = action_receiver_parser.get_action_receiver(action)
                
            #     action_temporal_parser = ActionTemporalParser()
            #     action_temporal_parser.set_verbosity(self.verbose_level - 1)
            #     time = action_temporal_parser.get_action_time(action)
                

            #     if self.verbose_level > 0:
            #         logging.info(json.dumps({"event": "Index", "entity" : "action" , "data": action.to_dict()}))
            #         logging.info(json.dumps({"event": "Index", "entity" : "doer" , "data": doer.to_dict() if doer else None}))
            #         logging.info(json.dumps({"event": "Index", "entity" : "receiver" , "data": receiver.to_dict() if receiver else None}))
            #         logging.info(json.dumps({"event": "Index", "entity" : "time" , "data": time.to_dict() if time else None}))


            #     db.insert({
            #         'sentence_index': i,
            #         'action': action.to_dict() if action else None,
            #         'doer': doer.to_dict() if doer else None,
            #         'receiver': receiver.to_dict() if receiver else None,
            #         'time': time.to_dict() if time else None
            #     })

    

    def who_action(self, action):
        
        logging.info(json.dumps({"event": "Searching", "search" : "doer" ,  "action_spacy_token_id": action.i, "action": action.text})) if self.verbose_level > 0 else None
        matches = db.search(where('action').spacy_token_id == action.i)
        
        logging.info(json.dumps({"event": "Match", "search" : "doer" , "action_spacy_token_id": action.i, "action": action.text, "matches": matches})) if self.verbose_level > 0 else None
        
        for match in matches:
            doer = match['doer']
            if doer and 'spacy_token_id' in doer:
                return doer['spacy_token_id']

        return None
    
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


    def get_all_actions(self):
        matches = db.all()
        actions = []
        for match in matches:
            if 'action' in match and match['action']:
                actions.append(match['action'])
        return actions

        
    def print_ascii_graph(self, graph):
        """Print graph in ASCII format"""
        print("=== GRAPH STRUCTURE ===")
        print(f"Nodes: {list(graph.nodes())}")
        print(f"Edges: {list(graph.edges())}")
        print(f"Number of nodes: {graph.number_of_nodes()}")
        print(f"Number of edges: {graph.number_of_edges()}")
        
        print("\n=== ADJACENCY ===")
        for node, data in graph.nodes(data=True):
            successors = list(graph.successors(node))
            predecessors = list(graph.predecessors(node))
            print(f"{node}:")

            for key, value in data.items():

                if key in ["doer", "receiver", "temporal"]:
                    print(f"  {key}: {value.to_dict() if value else None}")
                else:
                    print(f"  {key}: {value}")
            
            print(f"  → {successors}")
            print(f"  ← {predecessors}")