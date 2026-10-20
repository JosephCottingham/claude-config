"""The numbers of this document, each with its source. Run by `doc.py build` (see doc.yaml steps).

Computed facts: read the primary artifact (a result file, a log) and format the value.
Document facts: a value that only a document holds; `found` must occur verbatim in it.
"""

from doclib.facts import Facts, num

facts = Facts.for_script(__file__)
facts.put("example.value", num(0.75), "replace with the result file that holds the value")
facts.save()
