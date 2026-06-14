import tkinter as tk
from Lib.Collection import *
from Lib.FetchImageMagic import *
from PIL import Image, ImageTk

window = tk.Tk ( )
window.title ( 'AddCards' )
window.geometry ( '1140x800' )

GoonStash = Collection ( )

Adding_Instances = []
immages = [0 for i in range (0,10)]

def set_set ( ):
	global immages
	storage = opt.get ( )
	GoonStash.valutate ( storage )
	print ( 'getting Top Cards')
	Topps = GoonStash.topValueCards ( storage, 10 )

	# print the top 10 cards

	immages = [0 for i in range (0,10)]
	for i in range (0, len ( Topps ) ):
		image = ImageTk.PhotoImage ( Image.open ( FetchImageMagic ( Topps[i], GoonStash ) ).resize((220, int(220*1.4))) )
		image_labels[i].configure ( image=image )
		immages [i] = image
		counts = GoonStash.Storages[storage][Topps[i]]
		prices = GoonStash.CardInfo [Topps[i]]['prices'][Topps[i]]
		text = ''
		if counts['foil'] == 0:
			text = f'You have {counts['count']} non foil for {prices['low']:.2f}€ each'
		elif counts['foil'] == counts['count']:
			text = f'You have {counts['count']} foil for {prices['low-foil']:.2f}€ each'
		else:
			text = f'You have {counts['count']-counts['foil']} non foil for {prices['low']:.2f}€ each\nand {counts['foil']} foil for {prices['low-foil']:.2f}€ each'

		text_labels[i].configure ( text=text )


# Dropdown options
print ( GoonStash.get_storages_names ( ) )
Options = GoonStash.get_storages_names ( )

# Selected option variable  
opt = tk.StringVar ( value = '-- none --' )

# Dropdown menu  
tk.OptionMenu( window, opt, *Options ).pack ( )  
# Button to select set
tk.Button( window, text = 'Select', command = set_set ).pack()

image_labels = [ ]
text_labels = [ ]
for i in range ( 0,10 ):
	image_label = tk.Label ( window )
	image_label.place ( relx= 0.2 * ( i % 5 ), rely=0.09 + int ( i / 5 ) * 0.45, relwidth=0.2, relheight=0.4 )
	image_labels.append ( image_label )

	text_label = tk.Label ( window )
	text_label.place ( relx= 0.2 * ( i % 5 ), rely=0.03 + int ( 1 + i / 5 ) * 0.45, relwidth=0.2, relheight=0.06 )
	text_labels.append ( text_label )


window.mainloop ( )

for instance in Adding_Instances:
	instance.join ( )

GoonStash.dump ( False )