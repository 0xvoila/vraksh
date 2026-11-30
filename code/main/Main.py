import plugins.mitti.MittiPlugin as MittiPlugin
import plugins.entry.DocumentToSpacyPlugin as DocumentToSpacyPlugin

entryPoint = DocumentToSpacyPlugin.DocumentToSpacyPlugin()
mitti = MittiPlugin.MittiPlugin()


# Test cases 

## Testing for Ram eats an apple 
spacy_doc = entryPoint.spacy_doc("Ram eats an apple. Amit eats an orange")
mitti.truncate()
mitti.index(spacy_doc)

mitti.set_debug(True, 1)
doer_id = mitti.who_action(spacy_doc[1])
if doer_id != None:
    print("Doer is " , entryPoint.get_token_by_id(spacy_doc, doer_id).text)
    assert entryPoint.get_token_by_id(spacy_doc, doer_id).text == "Ram", "FAILED"

receiver_id = mitti.whom_doer_action(spacy_doc[1], spacy_doc[0])
if receiver_id != None:
    print("Receiver is " , entryPoint.get_token_by_id(spacy_doc, receiver_id).text)
    assert entryPoint.get_token_by_id(spacy_doc, receiver_id).text == "apple", "FAILED"

## Testing for Amit eats and orange
mitti.set_debug(True, 1)
doer_id = mitti.who_action(spacy_doc[6])
if doer_id != None:
    print("Doer is " , entryPoint.get_token_by_id(spacy_doc, doer_id).text)
    assert entryPoint.get_token_by_id(spacy_doc, doer_id).text == "Amit", "FAILED"

receiver_id = mitti.whom_doer_action(spacy_doc[6], spacy_doc[5])
if receiver_id != None:
    print("Receiver is " , entryPoint.get_token_by_id(spacy_doc, receiver_id).text)
    assert entryPoint.get_token_by_id(spacy_doc, receiver_id).text == "orange", "FAILED"


## Testing time queries 
spacy_doc = entryPoint.spacy_doc("Ram eats an apple at 12 PM. Sunday, Amit eats an orange in Morning")
mitti.truncate()
mitti.index(spacy_doc)

time = mitti.when_action(spacy_doc[1], spacy_doc[0])
if time != None:
    print("Time is " , time)
    assert time == "at 12 PM", time

time = mitti.when_action(spacy_doc[11], spacy_doc[10])
if time != None:
    print("Time is " , time)
    assert time == "Sunday Morning", time