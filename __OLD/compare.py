import json

with open ( "Storage/Storage.json", 'r' ) as f:
	data1 = json.load ( f )


with open ( "Storage/Storage copy.json", 'r' ) as f:
	data2 = json.load ( f )


## set difference

diff = []

for card in data1:
	if card in data2:
		continue
	else:
		diff.append ( card )

for card in data2:
	if card in data1:
		continue
	else:
		diff.append ( card )

for line in diff:
	print ( line )