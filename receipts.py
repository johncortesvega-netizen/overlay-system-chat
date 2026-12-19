RECEIPTS=[
{"name":"Donald Trump","type":"politician","claim":"Election was stolen","date":"2020-2021","source":"Courts rejected fraud claims","url":"https://www.reuters.com"},
{"name":"Vladimir Putin","type":"politician","claim":"No invasion of Ukraine","date":"2022","source":"ICC warrant, UN reports","url":"https://www.icc-cpi.int"},
{"name":"Angela Merkel","type":"politician","claim":"Wir schaffen das","date":"2015","source":"Bundesregierung archive","url":"https://www.bundesregierung.de"},
{"name":"Orpheus and Eurydice","type":"myth","claim":"Do not look back","date":"ancient","source":"Myth Resolver 50","url":"https://github.com/johncortesvega-netizen/ether-logic-backbone"},
]
def find(text):
 t=text.lower(); return [r for r in RECEIPTS if r['name'].lower() in t or any(w in t for w in r['claim'].lower().split() if len(w)>4)]
