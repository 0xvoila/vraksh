import plugins.mitti.MittiPlugin as MittiPlugin
import plugins.entry.DocumentToSpacyPlugin as DocumentToSpacyPlugin

entryPoint = DocumentToSpacyPlugin.DocumentToSpacyPlugin()
mitti = MittiPlugin.MittiPlugin()
spacy_doc = entryPoint.spacy_doc("Ram eats an apple. Amit eats an orange")
mitti.index(spacy_doc)

mitti.set_debug(True, 1)
subject = mitti.who_action(spacy_doc[1])
print("subject is ", entryPoint.get_token_by_id(spacy_doc, subject))
