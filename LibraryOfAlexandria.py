# Landing page fo the lybrary of alexandra card collection manager
# This script offers a graphic interface for starting The Collection Manager Scripts:
# - AddCards
# - RemCards
# - ValutateCards
# - SellList
# - BuyList
# - SearchCollection
# - UpdateCardmarketPrices

import tkinter as tk
import threading 
import subprocess

Root = tk.Tk ( "Library of Alexandra" )

threads = []

def StartSubScript ( name:str ):
	thread = threading.Thread ( target = subprocess.run, args = [['python3', f'Scripts/{name}.py']] )
	thread.start()
	pass

tk.Button ( Root, text = "Mod Cards in Storages", command = lambda : StartSubScript ( 'ModCards' ) ).pack ( )
tk.Button ( Root, text = "Valutate", command = lambda : StartSubScript ( 'ValutateCards' ) ).pack ( )
tk.Button ( Root, text = "Create a Sell List", command = lambda : StartSubScript ( 'SellList' ) ).pack ( )
tk.Button ( Root, text = "Create a Buy List", command = lambda : StartSubScript ( 'BuyList' ) ).pack ( )
tk.Button ( Root, text = "Search", command = lambda : StartSubScript ( 'SearchCollection' ) ).pack ( )
tk.Button ( Root, text = "Update Prices", command = lambda : StartSubScript ( 'UpdateCardmarketPrices' ) ).pack ( )

Root.mainloop ( )

for thread in threads:
	thread.join ( )

print ( 'Bye' )